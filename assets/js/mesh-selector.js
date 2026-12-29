/* Mesh selector: ranks precomputed scenarios. No network except the
   same-origin JSON file written by the site build. */
(function () {
  'use strict';
  const root = document.getElementById('mesh-selector');
  if (!root) return;

  const state = {
    connectivity: root.dataset.defaultConnectivity,
    threat: root.dataset.defaultThreat,
    range: root.dataset.defaultRange,
    budget: root.dataset.defaultBudget,
  };

  const live = document.getElementById('mesh-live');
  const notesBox = document.getElementById('mesh-notes');
  const cardsBox = document.getElementById('mesh-cards');
  const mdBox = document.getElementById('mesh-md');
  const copyBtn = document.getElementById('mesh-copy');
  const copyStatus = document.getElementById('mesh-copy-status');
  const rankLabel = document.getElementById('mesh-rank-label');

  function key() {
    return [state.connectivity, state.threat, state.range, state.budget].join('|');
  }

  function setPressed() {
    root.querySelectorAll('.mesh-chip').forEach(btn => {
      const on = state[btn.dataset.dim] === btn.dataset.value;
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  function renderNotes(notes) {
    if (!notesBox) return;
    notesBox.replaceChildren();
    if (!notes || !notes.length) {
      notesBox.hidden = true;
      return;
    }
    notes.forEach(text => {
      const p = document.createElement('p');
      p.textContent = text;
      notesBox.appendChild(p);
    });
    notesBox.hidden = false;
  }

  function apply(payload) {
    const result = payload.results[key()];
    if (!result) return;
    const labels = {
      connectivity: payload.connectivity[state.connectivity].label,
      threat: payload.threats[state.threat].label,
      range: payload.ranges[state.range].label,
      budget: payload.budgets[state.budget].label,
    };
    if (live) {
      live.textContent = 'Showing ' + labels.connectivity + ', ' +
        labels.threat + ', ' + labels.range + ', ' + labels.budget + '.';
    }
    if (rankLabel) rankLabel.textContent = labels.connectivity;
    renderNotes(result.notes);
    result.ranked.forEach((row, i) => {
      const card = document.getElementById('stack-' + row.id);
      if (!card) return;
      card.dataset.fit = row.fit;
      const rankEl = card.querySelector('[data-rank]');
      const fitEl = card.querySelector('[data-fit-label]');
      const scoreEl = card.querySelector('[data-score]');
      const whyEl = card.querySelector('[data-why]');
      if (rankEl) rankEl.textContent = String(i + 1).padStart(2, '0');
      if (fitEl) {
        fitEl.textContent = row.fit;
        fitEl.className = 'mesh-fit mesh-fit-' + row.fit;
      }
      if (scoreEl) scoreEl.textContent = String(row.score);
      if (whyEl) {
        const summary = (card.querySelector('.mesh-sum') || {}).textContent || '';
        whyEl.textContent = row.why;
        whyEl.hidden = row.why === summary;
      }
      cardsBox.appendChild(card);
    });
    if (mdBox) mdBox.textContent = result.checklist;
  }

  root.querySelectorAll('.mesh-chip').forEach(btn => {
    btn.addEventListener('click', () => {
      state[btn.dataset.dim] = btn.dataset.value;
      setPressed();
      if (window.__MESH_SELECTOR__) apply(window.__MESH_SELECTOR__);
    });
  });

  if (copyBtn && mdBox) {
    copyBtn.addEventListener('click', () => {
      const text = mdBox.textContent || '';
      const done = ok => {
        if (!copyStatus) return;
        copyStatus.hidden = false;
        copyStatus.textContent = ok
          ? 'Checklist copied as Markdown.'
          : 'Copy failed. Select the checklist text and copy it yourself.';
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(() => done(true)).catch(() => done(false));
      } else {
        done(false);
      }
    });
  }

  fetch('/assets/mesh-selector.json')
    .then(r => r.json())
    .then(payload => {
      window.__MESH_SELECTOR__ = payload;
      apply(payload);
    })
    .catch(() => {
      if (live) live.textContent = 'Live ranking is unavailable. The default scenario below is still readable.';
    });
})();
