(function reviewMode() {
  const dialog = $('review-mode');
  const card = $('rm-card');
  const actions = $('rm-actions');
  const message = $('rm-message');
  const drafts = new Map();
  let pool = [], index = 0, scope = '', page = 'queues', finding = null;
  let last = null, busy = false, composing = false, start = null;
  const rule = () => pool[index];
  const context = () => finding ? finding.key : rule().id;
  const control = (action, label, disabled = false) =>
    `<button type="button" data-action="${action}"${disabled ? ' disabled' : ''}>${label}</button>`;
  const undoButton = () => control('undo', 'Undo <kbd>u</kbd>', !last);
  const openInScope = () => D.rules.filter(r => needsReview(r) && (!scope || r.dimension === scope));

  function draw() {
    const left = D.rules.filter(needsReview).length;
    $('rm-score').textContent = `${left} of ${D.rules.length} left to bless`;
    $('rm-progress').max = D.rules.length || 1;
    $('rm-progress').value = D.rules.length - left;
    $('rm-back').textContent = composing ? '← Back' : { queues: '× Close', rule: '← Queues', finding: '← Rule' }[page];
    let body = '', buttons = '';
    if (page === 'queues') {
      const queue = (key, name, count) =>
        `<button class="rm-queue" data-queue="${esc(key)}" ${count ? '' : 'disabled'}><span>${esc(name)}</span><span>${count} <span aria-hidden="true">›</span></span></button>`;
      body = `<h2 id="rm-title">Review queues</h2>` + queue('', 'All rules', left) +
        D.dimensions.map(d => queue(d.code, d.name, D.rules.filter(r => r.dimension === d.code && needsReview(r)).length)).join('');
    } else if (!rule()) {
      body = `<p class="rm-context">${esc(scopeName())}</p><h2 id="rm-title">Queue complete</h2><p>${openInScope().length} left to bless in this queue.</p>`;
      buttons = control('back', 'Choose a queue') + undoButton();
    } else {
      const r = rule(), findings = findingsFor(r.id);
      body = `<p class="rm-context">${esc(scopeName())} · ${index + 1} / ${pool.length}</p>`;
      if (page === 'finding') {
        const pos = findings.indexOf(finding);
        body += `<h2 id="rm-title">Finding ${pos + 1} of ${findings.length}</h2>
          <p class="rm-statement">${esc(finding.message)}</p>
          ${finding.suggestion ? `<p><b>Suggested change</b><br>${rich(finding.suggestion)}</p>` : ''}
          <blockquote>${rich(r.statement)}</blockquote><p class="rm-context">${esc(finding.meta_rule)} · ${esc(finding.decision)}</p>`;
        if (findings.length > 1 && !composing) body += control('previous', 'Previous finding', pos === 0) + control('next', 'Next finding', pos === findings.length - 1);
        buttons = (finding.decision === 'open' ? control('dismissed', 'Dismiss') + control('accepted', 'Accept') : control('open', 'Reopen')) + control('comment', 'Comment <kbd>c</kbd>') + undoButton();
      } else {
        body += `<h2 id="rm-title">${rich(r.title)}</h2><p class="rm-statement">${rich(r.statement)}</p>
          <p class="rm-context">${esc(r.id)} · ${esc(r.severity)}${r.review.flagged ? ' · Flagged' : ''}</p>`;
        if (r.review.flag_note) body += `<p>${esc(r.review.flag_note)}</p>`;
        if (findings.length && !composing) body += control('findings', `${findings.length} ${findings.length === 1 ? 'finding' : 'findings'} · ${openCountFor(r.id)} open ↓`);
        body += `<details><summary>Rule details</summary><p>${rich(r.rationale)}</p><p><b>How to check</b><br>${rich(r.check.how)}</p></details>`;
        buttons = control('flag', '← Flag') + control('comment', 'Comment <kbd>c</kbd>') + control('bless', 'Bless →') + undoButton();
      }
      const comments = commentsFor(r.id).filter(c => (c.finding_key || null) === (finding?.key || null));
      if (comments.length) body += `<details${composing ? ' open' : ''}><summary>${comments.length} ${comments.length === 1 ? 'comment' : 'comments'}</summary>${comments.map(c => `<p class="rm-comment"><b>${esc(c.author)}</b><br>${esc(c.text)}</p>`).join('')}</details>`;
      if (composing) {
        buttons = `<form id="rm-form"><label for="rm-note">Comment on this ${page}</label>
          <textarea id="rm-note" required maxlength="4000" rows="3">${esc(drafts.get(context()) || '')}</textarea>
          <button>Save comment</button></form>`;
      }
    }
    card.innerHTML = body;
    actions.innerHTML = buttons;
    card.scrollTop = 0;
    if (composing) $('rm-note').focus();
    else card.focus({preventScroll: true});
  }

  function scopeName() {
    return D.dimensions.find(d => d.code === scope)?.name || 'All rules';
  }

  function chooseQueue(code) {
    scope = code;
    rank();
    pool = openInScope().sort((a, b) => a._rank - b._rank);
    index = 0;
    last = null;
    page = 'rule';
    finding = null;
    message.textContent = '';
    draw();
  }

  function back() {
    if (busy) return;
    if (composing) composing = false;
    else if (page === 'finding') { finding = null; page = 'rule'; }
    else if (page === 'rule') { page = 'queues'; last = null; }
    else { dialog.close(); render(); $('start-review').focus(); return; }
    message.textContent = '';
    draw();
  }

  async function write(task) {
    if (busy) return;
    busy = true;
    message.textContent = 'Saving…';
    dialog.setAttribute('aria-busy', 'true');
    try { const status = await task(); draw(); message.textContent = status; }
    catch (err) { message.textContent = err.message; }
    finally { busy = false; dialog.removeAttribute('aria-busy'); }
  }

  function act(action) {
    if (busy) return;
    if (action === 'back') return back();
    if (composing || page === 'queues') return;
    const r = rule();
    if (action === 'undo' && last) return write(async () => {
      const restored = await api('/api/undo', last.request);
      index = last.index;
      finding = last.finding;
      page = finding ? 'finding' : 'rule';
      if (finding) Object.assign(finding, restored.finding);
      else rule().review = restored.review;
      last = null;
      return 'Decision undone';
    });
    if (!r) return;
    if (page === 'rule' && ['bless', 'flag'].includes(action)) return write(async () => {
      const result = await api('/api/reviews', {rule_id: r.id, action, fingerprint: r.review.fingerprint, by: who(), undoable: true});
      last = {index, finding: null, request: {collection: 'reviews', key: r.id, token: result.undo}};
      r.review = result.review;
      index++;
      return action === 'bless' ? 'Blessed' : 'Flagged for later';
    });
    if (page === 'finding' && ['accepted', 'dismissed', 'open'].includes(action)) return write(async () => {
      const result = await api('/api/decisions', {key: finding.key, decision: action, by: who(), undoable: true});
      last = {index, finding, request: {collection: 'decisions', key: finding.key, token: result.undo}};
      Object.assign(finding, result.finding);
      finding = null;
      page = 'rule';
      return `Finding ${action === 'open' ? 'reopened' : action}`;
    });
    const findings = findingsFor(r.id);
    if (action === 'comment') composing = true;
    else if (action === 'findings' && findings.length) {
      finding = findings.find(f => f.decision === 'open') || findings[0];
      page = 'finding';
    } else if (finding && ['previous', 'next'].includes(action)) {
      finding = findings[findings.indexOf(finding) + (action === 'next' ? 1 : -1)] || finding;
    } else return;
    message.textContent = '';
    draw();
  }

  $('start-review').onclick = () => {
    page = 'queues'; finding = null; last = null; composing = false;
    message.textContent = '';
    dialog.showModal();
    draw();
  };
  $('rm-back').onclick = back;
  dialog.oncancel = e => { e.preventDefault(); back(); };
  dialog.onclick = e => {
    const button = e.target.closest('button');
    if (!button || busy || button.disabled) return;
    if (button.hasAttribute('data-queue')) chooseQueue(button.dataset.queue);
    else if (button.dataset.action) act(button.dataset.action);
  };
  dialog.oninput = e => { if (e.target.id === 'rm-note') drafts.set(context(), e.target.value); };
  dialog.onsubmit = e => {
    e.preventDefault();
    const text = $('rm-note').value.trim();
    if (!text || busy) return;
    const note = $('rm-note');
    note.readOnly = true;
    write(async () => {
      const comment = await api('/api/comments', {target: rule().id, finding_key: finding?.key, text, author: who()});
      D.comments.push(comment); drafts.delete(context()); composing = false;
      return 'Comment saved';
    }).finally(() => { note.readOnly = false; });
  };
  dialog.onkeydown = e => {
    if (e.isComposing) return;
    if (composing) {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); $('rm-form').requestSubmit(); }
      return;
    }
    if (e.metaKey || e.ctrlKey || e.altKey || page === 'queues') return;
    const keys = {c: 'comment', u: 'undo'};
    if (page === 'rule') Object.assign(keys, {ArrowRight: 'bless', ArrowLeft: 'flag', ArrowDown: 'findings', ArrowUp: 'back'});
    else keys.ArrowUp = 'back';
    if (keys[e.key]) { e.preventDefault(); if (!e.repeat) act(keys[e.key]); }
  };

  card.onpointerdown = e => {
    start = null;
    delete card.dataset.swipe;
    if (page !== 'rule' || !rule() || busy || composing || !e.isPrimary || e.button !== 0 ||
        e.target.closest('button, summary, details, a')) return;
    start = {x: e.clientX, y: e.clientY, id: e.pointerId};
    card.setPointerCapture(e.pointerId);
  };
  function swipeAction(e) {
    const dx = e.clientX - start.x, dy = e.clientY - start.y;
    if (Math.abs(dx) < 55 || Math.abs(dx) <= 1.6 * Math.abs(dy)) return '';
    return dx > 0 ? 'bless' : 'flag';
  }
  card.onpointermove = e => {
    if (start && start.id === e.pointerId) card.dataset.swipe = swipeAction(e);
  };
  card.onpointercancel = () => { start = null; delete card.dataset.swipe; };
  card.onpointerup = e => {
    if (!start || start.id !== e.pointerId) return;
    const action = swipeAction(e);
    start = null;
    delete card.dataset.swipe;
    if (action) act(action);
  };
})();
