/**
 * GarbagePal Kids — Approval Queue
 * Shows suggestions flagged with 5+ upvotes.
 * Lets Ryan approve / reject them.
 */
(function () {
  'use strict';

  // ── Storage keys (shared with suggest.js) ──
  const TALLIES_STORAGE_KEY = 'gpk_tallies';
  const FLAGGED_STORAGE_KEY = 'gpk_flagged';
  const APPROVAL_STORAGE_KEY = 'gpk_approval_decisions'; // { id: 'approved' | 'rejected' }
  const APPROVAL_THRESHOLD = 5;

  // ── Series metadata (mirror of suggest.js) ──
  const SERIES_META = {
    'Suburban Apocalypse': { emoji: '🏚️', color: '#2dce89' },
    'Influencer Wasteland': { emoji: '📱', color: '#f5365c' },
    'TikTok Terrors':       { emoji: '🎵', color: '#fb6340' },
    'Reality Ruination':    { emoji: '📺', color: '#ffd832' },
    'Hollywood Has-Beens':  { emoji: '🎬', color: '#11cdef' },
    'Horror Classics Parodies': { emoji: '🔪', color: '#8b5cf6' },
    'Sci-Fi Future Misfits':    { emoji: '🚀', color: '#06b6d4' },
    'Election Trash Talk':  { emoji: '🗳️', color: '#ef4444' },
    'Mythical Mayhem':      { emoji: '⚡', color: '#eab308' },
    'Cabbage Patch Rejects':{ emoji: '🧸', color: '#ec4899' },
    'Monster Mash-Up':      { emoji: '👹', color: '#a855f7' },
  };

  // ── State ──
  let allSuggestions = [];
  let voteTallies = {};
  let flaggedIds = new Set();
  let decisions = {};  // { id: 'approved' | 'rejected' }
  let currentFilter = 'pending';
  let currentSort = 'score';

  // ── Elements ──
  const grid = document.getElementById('approval-grid');
  const loading = document.getElementById('loading');
  const emptyState = document.getElementById('empty-state');
  const resultCount = document.getElementById('result-count');
  const sortSelect = document.getElementById('sort-select');
  const heroFlagged = document.getElementById('hero-flagged');
  const heroApproved = document.getElementById('hero-approved');
  const heroRejected = document.getElementById('hero-rejected');

  // ── Load data ──
  function loadLocalData() {
    try {
      voteTallies = JSON.parse(localStorage.getItem(TALLIES_STORAGE_KEY) || '{}');
      flaggedIds = new Set(JSON.parse(localStorage.getItem(FLAGGED_STORAGE_KEY) || '[]'));
      decisions = JSON.parse(localStorage.getItem(APPROVAL_STORAGE_KEY) || '{}');
    } catch (e) {
      voteTallies = {};
      flaggedIds = new Set();
      decisions = {};
    }
  }

  function saveDecisions() {
    localStorage.setItem(APPROVAL_STORAGE_KEY, JSON.stringify(decisions));
  }

  async function loadSuggestions() {
    try {
      const resp = await fetch('suggestions.json');
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      const data = await resp.json();
      allSuggestions = data.suggestions || [];
    } catch (e) {
      console.error('Failed to load suggestions:', e);
      allSuggestions = [];
    }
  }

  function getScore(id) {
    return (voteTallies[id] && voteTallies[id].score) || 0;
  }

  // ── Also flag anything at threshold that wasn't flagged yet ──
  function syncFlags() {
    let changed = false;
    allSuggestions.forEach(s => {
      if (getScore(s.id) >= APPROVAL_THRESHOLD && !flaggedIds.has(s.id)) {
        flaggedIds.add(s.id);
        changed = true;
      }
    });
    if (changed) {
      localStorage.setItem(FLAGGED_STORAGE_KEY, JSON.stringify([...flaggedIds]));
    }
  }

  // ── Filter + Sort ──
  function getFlaggedSuggestions() {
    let list = allSuggestions.filter(s => flaggedIds.has(s.id));

    if (currentFilter === 'pending') {
      list = list.filter(s => !decisions[s.id]);
    } else if (currentFilter === 'approved') {
      list = list.filter(s => decisions[s.id] === 'approved');
    } else if (currentFilter === 'rejected') {
      list = list.filter(s => decisions[s.id] === 'rejected');
    }

    if (currentSort === 'score') {
      list.sort((a, b) => getScore(b.id) - getScore(a.id) || a.title.localeCompare(b.title));
    } else if (currentSort === 'title') {
      list.sort((a, b) => a.title.localeCompare(b.title));
    } else {
      const seriesOrder = [...new Set(allSuggestions.map(s => s.series))];
      list.sort((a, b) => seriesOrder.indexOf(a.series) - seriesOrder.indexOf(b.series) || a.title.localeCompare(b.title));
    }

    return list;
  }

  // ── Render ──
  function updateStats() {
    const flagged = allSuggestions.filter(s => flaggedIds.has(s.id));
    const approved = flagged.filter(s => decisions[s.id] === 'approved').length;
    const rejected = flagged.filter(s => decisions[s.id] === 'rejected').length;
    if (heroFlagged) heroFlagged.textContent = flagged.length;
    if (heroApproved) heroApproved.textContent = approved;
    if (heroRejected) heroRejected.textContent = rejected;
  }

  function render() {
    const list = getFlaggedSuggestions();
    grid.innerHTML = '';

    if (list.length === 0) {
      emptyState.hidden = false;
      if (currentFilter === 'pending') {
        emptyState.querySelector('h3').textContent = 'No pending suggestions';
        emptyState.querySelector('p').innerHTML = flaggedIds.size > 0
          ? "All flagged suggestions have been reviewed!"
          : 'Cards need 5+ upvotes on the <a href="suggest.html">suggestions page</a> to appear here.';
      } else if (currentFilter === 'approved') {
        emptyState.querySelector('h3').textContent = 'No approved suggestions yet';
        emptyState.querySelector('p').textContent = 'Approve some flagged suggestions to see them here.';
      } else if (currentFilter === 'rejected') {
        emptyState.querySelector('h3').textContent = 'No rejected suggestions';
        emptyState.querySelector('p').textContent = 'Nothing has been rejected yet.';
      } else {
        emptyState.querySelector('h3').textContent = 'No flagged suggestions yet';
        emptyState.querySelector('p').innerHTML = 'Cards need 5+ upvotes on the <a href="suggest.html">suggestions page</a> to appear here.';
      }
    } else {
      emptyState.hidden = true;
      list.forEach(s => {
        grid.appendChild(createApprovalCard(s));
      });
    }

    resultCount.textContent = `${list.length} suggestion${list.length !== 1 ? 's' : ''}`;
    updateStats();
  }

  function createApprovalCard(s) {
    const div = document.createElement('div');
    const meta = SERIES_META[s.series] || { emoji: '🃏', color: '#e85d3a' };
    const score = getScore(s.id);
    const decision = decisions[s.id]; // 'approved', 'rejected', or undefined
    const tally = voteTallies[s.id] || { up: 0, down: 0, score: 0 };

    let decisionClass = '';
    if (decision === 'approved') decisionClass = ' approved';
    else if (decision === 'rejected') decisionClass = ' rejected';

    div.className = 'suggestion-card approval-card' + decisionClass;
    div.style.setProperty('--card-accent', meta.color);

    const nameA = s.name_a || s.title;
    const nameB = s.name_b || '';

    div.innerHTML = `
      <div class="sug-header">
        <span class="sug-series-badge" style="background: ${meta.color}20; color: ${meta.color}; border-color: ${meta.color}40">${meta.emoji} ${s.series}</span>
        <span class="approval-score-badge">${score >= 0 ? '+' : ''}${score}</span>
        ${decision ? `<span class="decision-badge ${decision}">${decision === 'approved' ? '✅ Approved' : '❌ Rejected'}</span>` : ''}
      </div>
      <div class="sug-names">
        <span class="sug-name-a">${nameA}</span>
        ${nameB ? `<span class="sug-name-divider">/</span><span class="sug-name-b">${nameB}</span>` : ''}
      </div>
      <p class="sug-concept">${s.title}</p>
      <p class="sug-pitch">${s.pitch}</p>
      <div class="sug-tags">${(s.tone_tags || []).slice(0, 4).map(t => `<span class="sug-tag">${t}</span>`).join('')}</div>
      <div class="vote-breakdown">
        <span class="vote-up-count">▲ ${tally.up}</span>
        <span class="vote-down-count">▼ ${tally.down}</span>
        <span class="vote-net">Net: ${score}</span>
      </div>
      <div class="approval-actions">
        <button class="approve-btn btn ${decision === 'approved' ? 'active' : ''}" data-id="${s.id}" data-action="approved">
          ✅ ${decision === 'approved' ? 'Approved' : 'Approve'}
        </button>
        <button class="reject-btn btn ${decision === 'rejected' ? 'active' : ''}" data-id="${s.id}" data-action="rejected">
          ❌ ${decision === 'rejected' ? 'Rejected' : 'Reject'}
        </button>
        ${decision ? '<button class="undo-btn btn btn-outline" data-id="' + s.id + '" data-action="undo">↩ Undo</button>' : ''}
      </div>
    `;

    // Bind actions
    div.querySelectorAll('[data-action]').forEach(btn => {
      btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const action = btn.dataset.action;
        const id = btn.dataset.id;
        if (action === 'undo') {
          delete decisions[id];
        } else {
          decisions[id] = action;
        }
        saveDecisions();
        render();
      });
    });

    return div;
  }

  // ── Events ──
  document.querySelectorAll('.pill').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.pill').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      currentFilter = btn.dataset.filter;
      render();
    });
  });

  sortSelect.addEventListener('change', () => {
    currentSort = sortSelect.value;
    render();
  });

  // ── Init ──
  async function init() {
    loadLocalData();
    await loadSuggestions();
    if (loading) loading.remove();
    syncFlags();
    render();
  }

  init();
})();
