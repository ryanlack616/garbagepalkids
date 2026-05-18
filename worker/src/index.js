/**
 * gpk-votes — Cloudflare Worker for GarbagePal Kids shared voting
 *
 * KV namespace: GPK_VOTES
 *   "tallies"       → JSON { [suggestion_id]: { up, down, score } }
 *   "votes:{fp}"    → JSON { [suggestion_id]: number }  (per-user cumulative)
 *
 * Routes:
 *   GET  /tallies          — all vote tallies
 *   GET  /my-votes?fp=...  — this browser's votes
 *   POST /vote             — { suggestion_id, fingerprint, direction: 1|-1 }
 */

const CORS_ORIGIN = 'https://garbagepalkids.lol';
const MAX_VOTES_PER_CARD = 10;
const APPROVAL_THRESHOLD = 5;

// TTL for per-user vote records: 365 days
const USER_VOTES_TTL = 60 * 60 * 24 * 365;

function corsHeaders(origin) {
  const allowed = [CORS_ORIGIN, 'http://localhost', 'http://127.0.0.1'];
  const o = allowed.some(a => origin && origin.startsWith(a)) ? origin : CORS_ORIGIN;
  return {
    'Access-Control-Allow-Origin': o,
    'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Max-Age': '86400',
  };
}

function json(data, status = 200, origin = '') {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      'Content-Type': 'application/json',
      'Cache-Control': 'no-store',
      ...corsHeaders(origin),
    },
  });
}

function validFingerprint(fp) {
  return typeof fp === 'string' && fp.length >= 16 && fp.length <= 128 && /^[0-9a-f]+$/.test(fp);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const path = url.pathname;
    const origin = request.headers.get('Origin') || '';

    // CORS preflight
    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }

    // ── GET /tallies ────────────────────────────────────────────────────────
    if (path === '/tallies' && request.method === 'GET') {
      const raw = await env.GPK_VOTES.get('tallies');
      return json(raw ? JSON.parse(raw) : {}, 200, origin);
    }

    // ── GET /my-votes?fp=<fingerprint> ──────────────────────────────────────
    if (path === '/my-votes' && request.method === 'GET') {
      const fp = url.searchParams.get('fp') || '';
      if (!validFingerprint(fp)) return json({}, 200, origin);
      const raw = await env.GPK_VOTES.get(`votes:${fp}`);
      return json(raw ? JSON.parse(raw) : {}, 200, origin);
    }

    // ── POST /vote ──────────────────────────────────────────────────────────
    if (path === '/vote' && request.method === 'POST') {
      let body;
      try { body = await request.json(); } catch { return json({ error: 'invalid JSON' }, 400, origin); }

      const { suggestion_id, fingerprint: fp, direction } = body;

      if (!suggestion_id || typeof suggestion_id !== 'string' || suggestion_id.length > 32) {
        return json({ error: 'invalid suggestion_id' }, 400, origin);
      }
      if (!validFingerprint(fp)) {
        return json({ error: 'invalid fingerprint' }, 400, origin);
      }
      if (direction !== 1 && direction !== -1) {
        return json({ error: 'direction must be 1 or -1' }, 400, origin);
      }

      // Load current state (parallel)
      const [talliesRaw, myVotesRaw] = await Promise.all([
        env.GPK_VOTES.get('tallies'),
        env.GPK_VOTES.get(`votes:${fp}`),
      ]);

      const tallies = talliesRaw ? JSON.parse(talliesRaw) : {};
      const myVotes = myVotesRaw ? JSON.parse(myVotesRaw) : {};

      const existing = myVotes[suggestion_id] || 0;
      const newVal = existing + direction;

      // Enforce per-card cap
      if (newVal > MAX_VOTES_PER_CARD || newVal < -MAX_VOTES_PER_CARD) {
        return json({ ok: false, reason: 'max votes reached' }, 200, origin);
      }

      // Update tally
      if (!tallies[suggestion_id]) tallies[suggestion_id] = { up: 0, down: 0, score: 0 };
      const t = tallies[suggestion_id];

      if (direction === 1) {
        if (existing < 0) t.down = Math.max(0, t.down - 1); // recovering from negative
        else t.up++;
      } else {
        if (existing > 0) t.up = Math.max(0, t.up - 1);    // recovering from positive
        else t.down++;
      }
      t.score += direction;

      // Update per-user record
      if (newVal === 0) delete myVotes[suggestion_id];
      else myVotes[suggestion_id] = newVal;

      // Persist (parallel)
      await Promise.all([
        env.GPK_VOTES.put('tallies', JSON.stringify(tallies)),
        env.GPK_VOTES.put(`votes:${fp}`, JSON.stringify(myVotes), { expirationTtl: USER_VOTES_TTL }),
      ]);

      return json({
        ok: true,
        tally: tallies[suggestion_id],
        flagged: tallies[suggestion_id].score >= APPROVAL_THRESHOLD,
      }, 200, origin);
    }

    return json({ error: 'not found' }, 404, origin);
  },
};
