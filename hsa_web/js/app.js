// The screens: Receipts and Google Drive tabs, the New Receipt form, receipt details and Settings.
(function (HSA) {
  'use strict';

  const { model, store, uploader, lock } = HSA;
  const { auth, drive, picker } = HSA.google;
  const cfg = HSA.config;
  const $ = sel => document.querySelector(sel);

  // ---- helpers ----

  const h = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const svg = (d, extra = '') => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ${extra}>${d}</svg>`;
  const I = {
    gear: svg('<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/>'),
    camera: svg('<path d="M23 19a2 2 0 0 1-2 2H3a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h4l2-3h6l2 3h4a2 2 0 0 1 2 2z"/><circle cx="12" cy="13" r="4"/>'),
    photo: svg('<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><path d="M21 15l-5-5L5 21"/>'),
    doc: svg('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M8 13h8M8 17h5"/>'),
    receipts: svg('<path d="M5 2v20l2.5-1.5L10 22l2-1.5 2 1.5 2.5-1.5L19 22V2l-2.5 1.5L14 2l-2 1.5L10 2 7.5 3.5z"/><path d="M8 8h8M8 12h8M8 16h5"/>'),
    cloud: svg('<path d="M18 10h-1.3A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/>'),
    cloudOK: svg('<path d="M18 10h-1.3A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/><path d="M9 14l2 2 4-4"/>'),
    cloudX: svg('<path d="M18 10h-1.3A8 8 0 1 0 9 20h9a5 5 0 0 0 0-10z"/><path d="M12 11v3M12 17h.01"/>'),
    clock: svg('<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>'),
    folder: svg('<path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/>'),
    table: svg('<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 3v18"/>'),
    chev: svg('<path d="M9 6l6 6-6 6"/>', 'class="chev"'),
    back: svg('<path d="M15 6l-6 6 6 6"/>'),
    search: svg('<circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/>'),
    person: svg('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
    wifiOff: svg('<path d="M2 2l20 20M8.5 16.5a5 5 0 0 1 7 0M5 13a10 10 0 0 1 5.2-2.8M19 13a10 10 0 0 0-2.2-1.6M2 8.8a15 15 0 0 1 4.2-2.6M22 8.8A15 15 0 0 0 10.7 5M12 20h.01"/>'),
    lock: svg('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
    plus: svg('<path d="M12 5v14M5 12h14"/>'),
    share: svg('<path d="M4 12v8a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-8M16 6l-4-4-4 4M12 2v13"/>'),
  };

  const statusIcon = st => st === 'uploading' ? '<span class="st"><span class="spin"></span></span>'
    : `<span class="st ${h(st)}">${{ pending: I.clock, uploaded: I.cloudOK, failed: I.cloudX }[st] || ''}</span>`;
  const statusText = st => ({ pending: 'Waiting to upload', uploading: 'Uploading…', uploaded: 'Saved to Drive', failed: 'Upload failed' }[st]);

  let toastTimer;
  function toast(msg) {
    const t = $('#toast');
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove('show'), 3500);
  }

  function confirmDialog({ title, message, ok, destructive }) {
    return new Promise(resolve => {
      const d = $('#dialog');
      d.innerHTML = `<div class="scrim"></div><div class="alert"><div class="tx"><h4>${h(title)}</h4>${message ? `<p>${h(message)}</p>` : ''}</div>
        <div class="bts"><button data-r="0">Cancel</button><button data-r="1" class="${destructive ? 'destr' : ''}">${h(ok)}</button></div></div>`;
      d.classList.add('show');
      d.onclick = e => {
        const b = e.target.closest('button[data-r]');
        if (!b) return;
        d.classList.remove('show');
        d.innerHTML = '';
        resolve(b.dataset.r === '1');
      };
    });
  }

  function showError(e) { toast(e && e.message ? e.message : String(e)); }

  /** Opens a PDF blob: the share sheet on phones (Save to Files, Mail…), otherwise a new tab. */
  async function sharePDF(blob, name) {
    const file = new File([blob], name, { type: 'application/pdf' });
    if (navigator.canShare && navigator.canShare({ files: [file] })) {
      try { await navigator.share({ files: [file] }); } catch (e) { if (e.name !== 'AbortError') showError(e); }
      return;
    }
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url; a.target = '_blank'; a.rel = 'noopener';
    if (!/iPhone|iPad|Android/.test(navigator.userAgent)) a.download = name;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  }

  // ---- state ----

  const ui = {
    tab: 'receipts',
    drive: { stack: [], search: '', results: null, searching: false, timer: null, seq: 0 },
    sheet: null,      // { kind, render, cleanup }
  };

  // ---- main screen ----

  function renderHead() {
    const head = $('#head');
    if (ui.tab === 'receipts') {
      head.innerHTML = `<div class="navrow"><div class="side" id="busy"></div><div class="title"></div>
        <div class="side r"><button class="iconbtn" data-act="settings" aria-label="Settings">${I.gear}</button></div></div>
        <h1 class="large">HSA Receipts</h1>`;
    } else {
      const st = ui.drive.stack;
      const top = st[st.length - 1];
      const canBack = st.length > 1;
      head.innerHTML = `<div class="navrow"><div class="side">${canBack ? `<button class="back" data-act="drive-back">${I.back}${h(st[st.length - 2].title)}</button>` : ''}</div>
        <div class="title">${canBack ? h(top.title) : ''}</div>
        <div class="side r"><button class="iconbtn" data-act="settings" aria-label="Settings">${I.gear}</button></div></div>
        ${canBack ? '' : `<h1 class="large">Google Drive</h1>`}
        ${auth.isSignedIn ? `<label class="searchbox">${I.search}<input id="driveSearch" type="search" placeholder="${canBack ? `Search ${h(top.title)}` : 'Search all receipts'}" value="${h(ui.drive.search)}" autocomplete="off"></label>` : ''}`;
    }
  }

  function renderMain() {
    const main = $('#main');
    main.className = ui.tab === 'drive' ? 'drive' : '';
    main.innerHTML = ui.tab === 'receipts' ? receiptsHTML() : driveHTML();
    const busy = $('#busy');
    if (busy) busy.innerHTML = uploader.isRunning ? '<span class="spin"></span>' : '';
    $('#bottom').innerHTML = (ui.tab === 'receipts' ? `<div class="capbar">
        <button class="btn prom grow" data-act="camera">${I.camera}Scan Receipt</button>
        <button class="btn bord" data-act="files">${I.photo}Photos</button></div>` : '') +
      `<nav class="tabbar"><button class="tab ${ui.tab === 'receipts' ? 'on' : ''}" data-act="tab" data-tab="receipts">${I.receipts}Receipts</button>
       <button class="tab ${ui.tab === 'drive' ? 'on' : ''}" data-act="tab" data-tab="drive">${I.folder}Google Drive</button></nav>`;
  }

  function statusHTML() {
    if (cfg.googleClientId.startsWith('PASTE')) {
      return `<div class="sec-h"><span>Setup needed</span></div><div class="group"><div class="row muted">Add the Google OAuth web client ID to config.js.</div></div>`;
    }
    if (auth.error) {
      return `<div class="sec-h"></div><div class="group"><div class="row red">${h(auth.error)}</div>
        <button class="row lnk" data-act="signin">${I.person}<span class="main">Sign in with Google</span></button></div>`;
    }
    if (!auth.isSignedIn) {
      return `<div class="sec-h"></div><div class="group"><button class="row lnk" data-act="signin">${I.person}<span class="main">Sign in to Google to upload receipts</span></button></div>
        <div class="sec-f">Receipts are saved on this device and upload once you sign in.</div>`;
    }
    const waiting = uploader.waitingCount;
    if (!navigator.onLine && waiting) {
      return `<div class="sec-h"></div><div class="group"><div class="row muted">${I.wifiOff.replace('<svg', '<svg class="ic"')}<span class="main">Offline. ${waiting === 1 ? '1 receipt' : `${waiting} receipts`} will upload when you're back online.</span></div></div>`;
    }
    if (!auth.hasToken && (uploader.hasPendingWork)) {
      return `<div class="sec-h"></div><div class="group"><button class="row lnk" data-act="reconnect">${I.cloud.replace('<svg', '<svg class="ic"')}<span class="main">Reconnect Google to upload ${waiting === 1 ? '1 receipt' : waiting ? `${waiting} receipts` : 'changes'}</span></button></div>`;
    }
    return '';
  }

  function receiptsHTML() {
    const groups = {};
    for (const r of store.receipts) (groups[model.yearOf(r)] = groups[model.yearOf(r)] || []).push(r);
    const years = Object.keys(groups).sort((a, b) => b - a);
    let html = statusHTML();
    if (!store.receipts.length) {
      return html + `<div class="empty">${I.receipts}<h3>No receipts yet</h3><div>Scan a receipt to save it to Google Drive.</div></div>`;
    }
    for (const y of years) {
      const list = groups[y].sort((a, b) => b.serviceDate.localeCompare(a.serviceDate) || b.createdAt - a.createdAt);
      const total = list.reduce((s, r) => s + r.amount, 0);
      const open = list.filter(r => !r.reimbursed).reduce((s, r) => s + r.amount, 0);
      html += `<div class="sec-h"><span>${h(y)}</span><span>${model.money(total)} · ${model.money(open)} unreimbursed</span></div><div class="group">`;
      for (const r of list) {
        const sub = [model.prettyDate(r.serviceDate), r.category, r.patient].filter(Boolean).join(' · ');
        html += `<button class="row" data-act="open" data-id="${h(r.id)}"><span class="main"><div class="t">${h(r.provider)}</div>
          <div class="s">${h(sub)}</div>${r.reimbursed ? '<div class="tag-g">Reimbursed</div>' : ''}</span>
          <span class="amt">${model.money(r.amount)}</span>${statusIcon(r.status)}${I.chev}</button>`;
      }
      html += '</div>';
    }
    return html;
  }

  // ---- Google Drive tab ----

  function driveHTML() {
    if (!auth.isSignedIn) {
      return `<div class="empty">${I.person}<h3>Not signed in</h3><div>Sign in to Google to see the receipts saved in your Drive.</div>
        <button class="btn prom" data-act="signin">Sign in with Google</button></div>`;
    }
    if (!auth.hasToken) {
      return `<div class="empty">${I.cloud}<h3>Reconnect Google</h3><div>Google sign-ins from a web page last an hour.</div>
        <button class="btn prom" data-act="reconnect">Reconnect</button></div>`;
    }
    const d = ui.drive;
    const top = d.stack[d.stack.length - 1];
    if (!top) return `<div class="loading"><span class="spin"></span>Loading from Google Drive…</div>`;
    if (top.error && !top.files) {
      return `<div class="empty">${I.cloudX}<h3>Couldn't load Google Drive</h3><div>${h(top.error)}</div>
        <button class="btn bord" data-act="drive-reload">Try Again</button></div>`;
    }
    if (!top.files) return `<div class="loading"><span class="spin"></span>Loading from Google Drive…</div>`;

    const isTop = d.stack.length === 1;
    const search = d.search.trim();
    const searchingAll = isTop && search;
    const folders = top.files.filter(f => f.mimeType === drive.FOLDER);
    const sheetFiles = top.files.filter(f => f.mimeType === drive.SHEET);
    let pdfs = top.files.filter(f => f.mimeType === drive.PDF);
    if (searchingAll) pdfs = d.results || [];
    else if (search) {
      const s = search.toLowerCase();
      pdfs = pdfs.filter(f => (f.name || '').toLowerCase().includes(s) || (f.description || '').toLowerCase().includes(s));
    }
    if (!search && !top.files.length) {
      return `<div class="empty">${I.cloud}<h3>No receipts in Drive yet</h3><div>Receipts appear here after they upload.</div></div>`;
    }
    let html = '';
    if (!search) {
      if (sheetFiles.length) {
        html += `<div class="sec-h"><span>Log</span></div><div class="group">` + sheetFiles.map(f =>
          `<a class="row lnk" href="${h(drive.webURL(f))}" target="_blank" rel="noopener">${I.table.replace('<svg', '<svg class="ic"')}<span class="main">${h(f.name)}</span></a>`).join('') + '</div>';
      }
      if (folders.length) {
        html += `<div class="sec-h"><span>Years</span></div><div class="group">` + folders.map(f =>
          `<button class="row" data-act="drive-folder" data-id="${h(f.id)}" data-title="${h(f.name)}">${I.folder.replace('<svg', '<svg class="ic" style="color:var(--tint)"')}<span class="main">${h(f.name)}</span>${I.chev}</button>`).join('') + '</div>';
      }
    }
    if (searchingAll && d.searching && !d.results) {
      html += `<div class="loading" style="padding:40px 0"><span class="spin"></span>Searching…</div>`;
    } else if (search && !pdfs.length) {
      html += `<div class="sec-f" style="margin-top:20px">${d.searchError ? h(d.searchError) : `No receipts match “${h(search)}”.`}</div>`;
    }
    if (pdfs.length) {
      const total = pdfs.reduce((s, f) => s + (model.parseAmount(model.detail(f.description, 'Amount')) || 0), 0);
      html += `<div class="sec-h"><span>${pdfs.length === 1 ? '1 receipt' : `${pdfs.length} receipts`}</span><span>${model.money(total)}</span></div><div class="group">`;
      for (const f of pdfs) {
        const desc = f.description;
        const title = model.detail(desc, 'Provider') || (f.name || 'Receipt').replace(/\.pdf$/i, '');
        const sub = [model.detail(desc, 'Service date'), model.detail(desc, 'Category'), model.detail(desc, 'Patient')].filter(Boolean).join(' · ');
        driveFiles.set(f.id, f);
        html += `<button class="row" data-act="drive-file" data-id="${h(f.id)}"><span class="main"><div class="t">${h(title)}</div>
          <div class="s">${h(sub || f.name)}</div></span><span class="amt">${h(model.detail(desc, 'Amount') || '')}</span>${I.chev}</button>`;
      }
      html += '</div>';
    }
    return html;
  }
  const driveFiles = new Map();

  async function loadDriveFolder(entry) {
    entry.error = null;
    renderMain();
    try {
      if (entry.id) {
        entry.files = await drive.listChildren(entry.id);
      } else {
        const shared = uploader.sharedFolder;
        const rootID = shared ? shared.id : await drive.findFile(uploader.rootFolderName, drive.FOLDER, null);
        entry.files = rootID ? await drive.listChildren(rootID) : [];
      }
    } catch (e) {
      entry.error = e.message;
    }
    if (ui.tab === 'drive') { renderHead(); renderMain(); }
  }

  function openDriveTab() {
    if (!ui.drive.stack.length) ui.drive.stack = [{ id: null, title: uploader.rootFolderName, files: null }];
    const top = ui.drive.stack[ui.drive.stack.length - 1];
    if (!top.files && auth.hasToken) loadDriveFolder(top);
  }

  function runDriveSearch() {
    const d = ui.drive;
    clearTimeout(d.timer);
    d.results = null; d.searchError = null;
    const search = d.search.trim();
    if (d.stack.length !== 1 || !search) { d.searching = false; renderMain(); return; }
    d.searching = true;
    renderMain();
    const seq = ++d.seq;
    d.timer = setTimeout(async () => {   // wait for typing to pause
      try {
        const results = await drive.searchPDFs(search);
        if (seq !== d.seq) return;
        d.results = results.sort((a, b) => (b.name || '').localeCompare(a.name || ''));
      } catch (e) {
        if (seq !== d.seq) return;
        d.results = [];
        d.searchError = e.message;
      }
      d.searching = false;
      renderMain();
    }, 400);
  }

  // ---- sheets ----

  function openSheet(kind, render, { live = false, cleanup } = {}) {
    closeSheet();
    const el = $('#sheet');
    el.classList.add('show');
    ui.sheet = { kind, render, live, cleanup };
    render(el);
    document.body.style.overflow = 'hidden';
  }
  function closeSheet() {
    const el = $('#sheet');
    if (ui.sheet && ui.sheet.cleanup) ui.sheet.cleanup();
    ui.sheet = null;
    el.classList.remove('show');
    el.innerHTML = '';
    document.body.style.overflow = '';
  }

  // New Receipt form

  let form = null;

  async function addPagesFromFiles(fileList) {
    const files = [...fileList];
    if (!files.length) return;
    const images = files.filter(f => f.type.startsWith('image/') || /\.(heic|heif|jpe?g|png|webp)$/i.test(f.name));
    const pdfFile = files.find(f => f.type === 'application/pdf' || /\.pdf$/i.test(f.name));
    if (!images.length && pdfFile) {
      if (form && form.pages.length) { toast('A PDF can’t be mixed with photos. Save this receipt first.'); return; }
      openForm();
      form.pdfFile = pdfFile;
      renderPages();
      return;
    }
    if (!images.length) { toast('Choose a photo or a PDF.'); return; }
    if (form && form.pdfFile) { toast('Photos can’t be added to a PDF receipt.'); return; }
    openForm();
    form.preparing = (form.preparing || 0) + 1;
    renderPages();
    try {
      for (const f of images) {
        const page = await HSA.pdf.preparePage(f);
        page.url = URL.createObjectURL(page.blob);
        form.pages.push(page);
        renderPages();
      }
    } catch (e) {
      showError(e);
    } finally {
      form.preparing--;
      renderPages();
    }
    readReceipt();
  }

  function openForm() {
    if (form) return;
    const owner = localStorage.getItem('deviceOwner') || '';
    form = { pages: [], pdfFile: null, reading: false, autofilled: false, edited: {}, preparing: 0, saving: false };
    openSheet('form', el => {
      const opts = (list, sel) => `<option value="">Choose…</option>` + list.map(n => `<option ${n === sel ? 'selected' : ''}>${h(n)}</option>`).join('');
      el.innerHTML = `<div class="scrim"></div><div class="sheet">
        <div class="navrow"><div class="side"><button class="lnk" data-act="form-cancel">Cancel</button></div>
          <div class="title">New Receipt</div><div class="side r" id="saveSlot"><button class="lnk b" data-act="form-save" disabled>Save</button></div></div>
        <div class="body">
          <div class="group" style="margin-top:8px"><div class="pages" id="pages"></div></div>
          <div class="sec-f" id="pageCount"></div>
          <div class="sec-h"><span>Receipt</span></div>
          <div class="group">
            <div class="field"><input id="f-provider" placeholder="Provider or store (e.g. CVS, Dr. Lee)" autocapitalize="words" autocomplete="off"></div>
            <div class="field"><span class="pre">$</span><input id="f-amount" placeholder="Amount" inputmode="decimal" autocomplete="off"></div>
            <div class="field"><label for="f-date">Date of service</label><input id="f-date" type="date" value="${model.today()}" max="${model.today()}"></div>
            <div class="field"><label for="f-category">Category</label><select id="f-category">${model.CATEGORIES.map(c => `<option>${h(c)}</option>`).join('')}</select></div>
            <div class="field"><label for="f-patient">Patient</label><select id="f-patient">${opts(cfg.patients, '')}</select></div>
            <div class="field"><label for="f-by">Recorded by</label><select id="f-by">${opts(cfg.recorders, cfg.recorders.includes(owner) ? owner : '')}</select></div>
          </div>
          <div class="sec-f" id="readStatus"></div>
          <div class="sec-h"><span>Optional</span></div>
          <div class="group"><div class="field"><textarea id="f-notes" rows="2" placeholder="Notes"></textarea></div></div>
          <div class="sec-f" id="formError" style="color:var(--red)"></div>
        </div></div>`;
      el.querySelector('#f-date').addEventListener('input', () => { form.edited.date = true; });
      el.querySelector('#f-category').addEventListener('change', () => { form.edited.category = true; });
      el.querySelector('.sheet').addEventListener('input', updateSaveButton);
      el.querySelector('.sheet').addEventListener('change', updateSaveButton);
    }, { cleanup: () => { if (form) form.pages.forEach(p => URL.revokeObjectURL(p.url)); form = null; } });
    renderPages();
  }

  function renderPages() {
    if (!form) return;
    const pages = $('#pages');
    if (form.pdfFile) {
      pages.innerHTML = `<div class="pdf">${I.doc}${h(form.pdfFile.name)}</div>`;
      $('#pageCount').textContent = 'PDF';
    } else {
      pages.innerHTML = form.pages.map(p => `<img src="${p.url}" alt="Receipt page">`).join('') +
        (form.preparing ? `<div class="pdf"><span class="spin"></span></div>` : '') +
        `<button class="add" data-act="camera">${I.camera}Add page</button><button class="add" data-act="files">${I.photo}From photos</button>`;
      const n = form.pages.length;
      $('#pageCount').textContent = n === 1 ? '1 page' : `${n} pages`;
    }
    updateSaveButton();
  }

  function formValues() {
    const v = id => $(id).value.trim();
    return { provider: v('#f-provider'), amount: model.parseAmount(v('#f-amount')), serviceDate: v('#f-date'),
      category: v('#f-category'), patient: v('#f-patient'), recordedBy: v('#f-by'), notes: v('#f-notes') };
  }

  function updateSaveButton() {
    if (!form || !$('#saveSlot')) return;
    const f = formValues();
    const ok = f.provider && f.amount !== null && /^\d{4}-\d{2}-\d{2}$/.test(f.serviceDate) && f.patient && f.recordedBy
      && (form.pages.length || form.pdfFile) && !form.preparing && !form.saving;
    $('#saveSlot').innerHTML = form.saving ? '<span class="spin"></span>'
      : `<button class="lnk b" data-act="form-save" ${ok ? '' : 'disabled'}>Save</button>`;
  }

  /** Fills in whatever hasn't been typed yet from the receipt's text. */
  async function readReceipt() {
    if (!form || !form.pages.length || form.reading) return;
    const current = form;
    current.reading = true;
    $('#readStatus').innerHTML = '<span class="banner"><span class="spin"></span>Reading the receipt…</span>';
    let parsed = null;
    try {
      const lines = await HSA.ocr.readLines(current.pages.map(p => p.blob));
      parsed = HSA.parser.parse(lines);
    } catch (e) {
      console.warn(e);
    }
    if (form !== current) return;  // closed meanwhile
    current.reading = false;
    if (parsed) {
      const set = (id, val) => { if (val != null && !$(id).value.trim()) $(id).value = val; };
      set('#f-provider', parsed.provider);
      if (parsed.amount != null) set('#f-amount', model.plain(parsed.amount));
      if (!current.edited.date && parsed.date) $('#f-date').value = parsed.date;
      if (!current.edited.category && parsed.category) $('#f-category').value = parsed.category;
      current.autofilled = !!(parsed.provider || parsed.amount != null || parsed.date || parsed.category);
    }
    $('#readStatus').textContent = current.autofilled ? 'Filled in from the receipt. Check the amount and date.'
      : parsed ? '' : 'Couldn’t read the receipt. Fill it in by hand.';
    updateSaveButton();
  }

  async function saveForm() {
    if (!form || form.saving) return;
    const f = formValues();
    form.saving = true;
    updateSaveButton();
    try {
      const pdf = form.pdfFile ? new Blob([await form.pdfFile.arrayBuffer()], { type: 'application/pdf' })
        : await HSA.pdf.makePDF(form.pages);
      const receipt = {
        id: model.newID(), serviceDate: f.serviceDate, provider: f.provider, amount: f.amount,
        category: f.category, patient: f.patient, notes: f.notes, recordedBy: f.recordedBy,
        reimbursed: false, createdAt: Date.now(), status: 'pending', driveFileID: null, lastError: null, sheetSynced: false,
      };
      await store.add(receipt, { pdf, pages: form.pages.map(p => p.blob) });
      closeSheet();
      toast(auth.hasToken ? 'Saved. Uploading to Google Drive…' : 'Saved on this device.');
      uploader.processQueue();
    } catch (e) {
      form.saving = false;
      $('#formError').textContent = `Couldn't save: ${e.message}`;
      updateSaveButton();
    }
  }

  // Receipt details

  function openDetail(id) {
    const urls = [];
    let files = null;
    const render = el => {
      const r = store.get(id);
      if (!r) { closeSheet(); return; }
      const scroll = el.querySelector('.body') ? el.querySelector('.body').scrollTop : 0;
      const lbl = (k, v) => `<div class="row lbl"><span>${h(k)}</span><span>${h(v)}</span></div>`;
      const preview = files && files.pages && files.pages.length
        ? `<div class="group"><div class="preview">${urls.map(u => `<img src="${u}" alt="Receipt page">`).join('')}</div></div>`
        : files ? `<div class="group"><button class="row lnk" data-act="share-local" data-id="${h(r.id)}">${I.doc.replace('<svg', '<svg class="ic"')}<span class="main">Open PDF</span></button></div>`
        : `<div class="loading" style="padding:40px 0"><span class="spin"></span></div>`;
      el.innerHTML = `<div class="scrim" data-act="close"></div><div class="sheet">
        <div class="navrow"><div class="side"><button class="lnk" data-act="close">Done</button></div><div class="title">${h(r.provider)}</div>
          <div class="side r">${files ? `<button class="iconbtn" data-act="share-local" data-id="${h(r.id)}" aria-label="Share PDF">${I.share}</button>` : ''}</div></div>
        <div class="body">
          <div style="margin-top:8px">${preview}</div>
          <div class="sec-h"><span>Details</span></div><div class="group">
            ${lbl('Provider', r.provider)}${lbl('Amount', model.money(r.amount))}${lbl('Date of service', model.prettyDate(r.serviceDate, 'long'))}
            ${lbl('Category', r.category)}${r.patient ? lbl('Patient', r.patient) : ''}${r.recordedBy ? lbl('Recorded by', r.recordedBy) : ''}
            ${r.notes ? lbl('Notes', r.notes) : ''}
            <label class="row lbl"><span>Reimbursed</span><input type="checkbox" class="sw" data-act="reimbursed" data-id="${h(r.id)}" ${r.reimbursed ? 'checked' : ''}></label>
          </div>
          <div class="sec-h"><span>Google Drive</span></div><div class="group">
            <div class="row">${statusIcon(r.status)}<span class="main">${statusText(r.status)}${r.status === 'failed' && r.lastError ? `<div class="err">${h(r.lastError)}</div>` : ''}</span></div>
            ${model.driveURL(r) ? `<a class="row lnk" href="${h(model.driveURL(r))}" target="_blank" rel="noopener">Open in Google Drive</a>` : ''}
            ${r.status === 'failed' ? `<button class="row lnk" data-act="retry">Retry Upload</button>` : ''}
          </div>
          <div class="sec-h"></div><div class="group"><button class="row red" data-act="delete" data-id="${h(r.id)}">Delete from This Device</button></div>
          <div class="sec-f">${r.status === 'uploaded' ? 'The copy in Google Drive is kept.' : 'This receipt hasn’t been uploaded yet.'}</div>
        </div></div>`;
      el.querySelector('.body').scrollTop = scroll;
    };
    openSheet('detail', render, { live: true, cleanup: () => urls.forEach(u => URL.revokeObjectURL(u)) });
    store.files(id).then(f => {
      files = f || { pages: [] };
      for (const b of files.pages || []) urls.push(URL.createObjectURL(b));
      if (ui.sheet && ui.sheet.kind === 'detail') ui.sheet.render($('#sheet'));
    });
  }

  // A receipt in Google Drive

  function openDriveFile(file) {
    let blob = null, error = null;
    const desc = file.description;
    const title = model.detail(desc, 'Provider') || (file.name || 'Receipt').replace(/\.pdf$/i, '');
    const render = el => {
      const details = model.details(desc);
      el.innerHTML = `<div class="scrim" data-act="close"></div><div class="sheet">
        <div class="navrow"><div class="side"><button class="lnk" data-act="close">Done</button></div><div class="title">${h(title)}</div><div class="side r"></div></div>
        <div class="body">
          ${details.length ? `<div class="sec-h"><span>Details</span></div><div class="group">${details.map(d =>
            `<div class="row lbl"><span>${h(d.label)}</span><span>${h(d.value)}</span></div>`).join('')}</div>` : ''}
          <div class="sec-h"></div><div class="group">
            <a class="row lnk" href="${h(drive.webURL(file))}" target="_blank" rel="noopener">Open in Google Drive</a>
            ${blob ? `<button class="row lnk" data-act="share-drive">Share or Save PDF</button>`
              : `<div class="row muted"><span class="spin"></span><span class="main">${error ? '' : 'Downloading…'}</span></div>`}
          </div>
          ${error ? `<div class="sec-f" style="color:var(--red)">${h(error)}</div>` : ''}
          <div class="sec-f">${h(file.name)}</div>
        </div></div>`;
      if (error) el.querySelector('.row.muted').remove();
    };
    openSheet('drivefile', render);
    ui.sheet.share = () => blob && sharePDF(blob, file.name || 'receipt.pdf');
    drive.download(file.id).then(b => { blob = b; }, e => { error = e.message; })
      .then(() => { if (ui.sheet && ui.sheet.kind === 'drivefile') render($('#sheet')); });
  }

  // Settings

  async function openSettings() {
    const lockOK = await lock.supported();
    const render = el => {
      const owner = localStorage.getItem('deviceOwner') || '';
      el.innerHTML = `<div class="scrim" data-act="close"></div><div class="sheet">
        <div class="navrow"><div class="side"></div><div class="title">Settings</div><div class="side r"><button class="lnk b" data-act="close">Done</button></div></div>
        <div class="body">
          <div class="sec-h"></div><div class="group"><div class="field"><label for="s-owner">This device belongs to</label>
            <select id="s-owner">${owner ? '' : '<option value="">Choose…</option>'}${cfg.recorders.map(n => `<option ${n === owner ? 'selected' : ''}>${h(n)}</option>`).join('')}</select></div></div>
          <div class="sec-f">Receipts saved here are marked “Recorded by” this person.</div>

          <div class="sec-h"><span>Google account</span></div><div class="group">
            ${auth.isSignedIn ? `<div class="row lbl"><span>Signed in as</span><span>${h(auth.email)}</span></div>
              ${auth.hasToken ? '' : `<button class="row lnk" data-act="reconnect">Reconnect Google</button>`}
              <button class="row red" data-act="signout">Sign Out</button>`
              : `<button class="row lnk" data-act="signin">Sign in with Google</button>`}
          </div>
          <div class="sec-f">Only the accounts listed in config.js can sign in.</div>

          ${driveFolderSettingsHTML()}

          <div class="sec-h"><span>Spreadsheet</span></div><div class="group">
            ${uploader.spreadsheetURL ? `<a class="row lnk" href="${h(uploader.spreadsheetURL)}" target="_blank" rel="noopener">${I.table.replace('<svg', '<svg class="ic"')}<span class="main">Open Receipt Log in Google Sheets</span></a>`
              : `<div class="row muted">${uploader.sharedFolder && !uploader.sharedFolder.seesAll ? `Choose “${h(uploader.spreadsheetName)}” with Choose Files in Shared Folder.` : 'The log is created with your first upload.'}</div>`}
            ${uploader.sheetError ? `<div class="row"><span class="err">Last update failed: ${h(uploader.sheetError)}</span></div>` : ''}
          </div>
          <div class="sec-f">“${h(uploader.spreadsheetName)}” has one row per receipt and updates when you mark one reimbursed.</div>

          <div class="sec-h"></div><div class="group"><button class="row lnk" data-act="csv" ${store.receipts.length ? '' : 'disabled'}>Export All Receipts as CSV</button></div>
          <div class="sec-f">Every receipt saved on this device, with links to each file in Drive.</div>

          ${lockOK ? `<div class="sec-h"><span>Privacy</span></div><div class="group">
            <label class="row lbl"><span>Lock with Face ID</span><input type="checkbox" class="sw" data-act="lock-toggle" ${lock.enabled ? 'checked' : ''}></label></div>
            <div class="sec-f">Asks for Face ID or Touch ID when you open the app and after a minute away.</div>` : ''}
        </div></div>`;
      el.querySelector('#s-owner').addEventListener('change', e => localStorage.setItem('deviceOwner', e.target.value));
      const folderInput = el.querySelector('#s-folder');
      if (folderInput) folderInput.addEventListener('change', e => {
        const v = e.target.value.trim();
        if (v && v !== 'HSA Receipts') localStorage.setItem('driveFolderName', v); else localStorage.removeItem('driveFolderName');
        localStorage.removeItem('spreadsheetID');
        ui.drive.stack = [];
        render(el);
      });
    };
    openSheet('settings', render);
  }

  function driveFolderSettingsHTML() {
    const shared = uploader.sharedFolder;
    const canPick = auth.hasToken && picker.available;
    const why = !picker.available ? 'Add a Google API key (pickerApiKey) to config.js to use a shared folder.'
      : !auth.hasToken ? 'Sign in to Google to use a shared folder.' : '';
    if (shared) {
      return `<div class="sec-h"><span>Shared folder</span></div><div class="group">
          <div class="row lbl"><span>Uploading to</span><span>${h(shared.name)}</span></div>
          <button class="row lnk" data-act="shared-files" ${canPick ? '' : 'disabled'}>Choose Files in Shared Folder</button>
          <button class="row red" data-act="shared-stop">Stop Using Shared Folder</button></div>
        <div class="sec-f">Receipts upload to “${h(shared.name)}/&lt;year&gt;/”, which someone shared with you, and go in its log.
          ${shared.seesAll ? '' : 'Google only lets the app use the files you choose, so choose the log and each year’s folder.'} ${h(why)}</div>`;
    }
    return `<div class="sec-h"><span>Drive folder</span></div><div class="group"><div class="field"><input id="s-folder" value="${h(uploader.rootFolderName)}" placeholder="HSA Receipts" autocomplete="off"></div>
        <button class="row lnk" data-act="shared-pick" ${canPick ? '' : 'disabled'}>Use a Folder Shared with You…</button></div>
      <div class="sec-f">Receipts upload to “${h(uploader.rootFolderName)}/&lt;year&gt;/” in My Drive. The app can only see folders it created itself,
        or a shared folder you choose. ${h(why)}</div>`;
  }

  /** Lets the app use what was picked inside the shared folder: the log sheet and the year folders. */
  async function chooseSharedFiles() {
    const shared = uploader.sharedFolder;
    const picked = await picker.pick({ title: `Select the log and the year folders in “${shared.name}”`, parentID: shared.id });
    const sheet = picked.find(f => f.mimeType === drive.SHEET);
    if (sheet) uploader.useSpreadsheet(sheet.id);
    return picked.length;
  }

  async function useSharedFolder() {
    const [folder] = await picker.pick({ title: 'Choose the shared HSA Receipts folder', folderOnly: true });
    if (!folder) return;
    // If Google already lets the app see what's inside, nothing more is needed.
    const inside = await drive.listChildren(folder.id);
    const sheet = inside.find(f => f.mimeType === drive.SHEET && f.name === `${folder.name} Log`);
    const seesAll = !!sheet || inside.some(f => f.mimeType === drive.FOLDER);
    uploader.setSharedFolder({ id: folder.id, name: folder.name, seesAll });
    if (sheet) uploader.useSpreadsheet(sheet.id);
    if (!seesAll && await confirmDialog({
      title: 'One more step',
      message: `Google only lets the app use files you choose. Select “${folder.name} Log” and the year folders (like “${new Date().getFullYear()}”) inside “${folder.name}”.`,
      ok: 'Choose',
    })) await chooseSharedFiles();
  }

  function sharedFolderChanged() {
    ui.drive.stack = [];
    uploader.sheetError = null;
    if (ui.sheet && ui.sheet.kind === 'settings') ui.sheet.render($('#sheet'));
    uploader.processQueue();
  }

  // ---- actions ----

  async function act(name, el, e) {
    switch (name) {
      case 'tab':
        ui.tab = el.dataset.tab;
        if (ui.tab === 'drive') openDriveTab();
        renderHead(); renderMain(); scrollTo(0, 0);
        break;
      case 'settings': openSettings(); break;
      case 'close': closeSheet(); renderMain(); break;
      case 'camera': $('#cameraInput').click(); break;
      case 'files': $('#fileInput').click(); break;
      case 'signin': auth.error = null; auth.signIn(); break;
      case 'reconnect': auth.signIn({ silent: false }); break;
      case 'signout':
        if (await confirmDialog({ title: 'Sign out of Google?', message: 'Receipts stay on this device and upload when you sign in again.', ok: 'Sign Out', destructive: true })) {
          auth.signOut(); ui.drive.stack = []; closeSheet(); render();
        }
        break;
      case 'open': openDetail(el.dataset.id); break;
      case 'form-cancel':
        if (!form || (!form.pages.length && !form.pdfFile) || await confirmDialog({ title: 'Discard this receipt?', ok: 'Discard', destructive: true })) closeSheet();
        break;
      case 'form-save': saveForm(); break;
      case 'reimbursed':
        await store.setReimbursed(el.dataset.id, el.checked);
        uploader.processQueue();
        break;
      case 'retry': uploader.processQueue(); break;
      case 'delete': {
        const r = store.get(el.dataset.id);
        const ok = await confirmDialog({ title: 'Delete this receipt from this device?', ok: 'Delete', destructive: true,
          message: r.status === 'uploaded' ? 'The copy in Google Drive is kept.' : 'This receipt hasn’t been uploaded yet, so it will be lost.' });
        if (ok) { closeSheet(); await store.remove(r.id); }
        break;
      }
      case 'share-local': {
        const r = store.get(el.dataset.id);
        const f = await store.files(r.id);
        if (f && f.pdf) sharePDF(f.pdf, model.driveFileName(r));
        break;
      }
      case 'share-drive': if (ui.sheet && ui.sheet.share) ui.sheet.share(); break;
      case 'drive-folder': {
        const entry = { id: el.dataset.id, title: el.dataset.title, files: null };
        ui.drive.stack.push(entry); ui.drive.search = ''; ui.drive.results = null;
        renderHead(); loadDriveFolder(entry); scrollTo(0, 0);
        break;
      }
      case 'drive-back':
        ui.drive.stack.pop(); ui.drive.search = ''; ui.drive.results = null;
        renderHead(); renderMain();
        break;
      case 'drive-reload': loadDriveFolder(ui.drive.stack[ui.drive.stack.length - 1]); break;
      case 'drive-file': { const f = driveFiles.get(el.dataset.id); if (f) openDriveFile(f); break; }
      case 'csv': {
        const blob = new Blob([model.csv(store.receipts)], { type: 'text/csv' });
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob); a.download = 'HSA Receipts.csv'; a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 60_000);
        break;
      }
      case 'lock-toggle':
        try {
          if (el.checked) { await lock.enable(); toast('Face ID lock is on.'); } else lock.disable();
        } catch (err) {
          el.checked = false;
          if (err.name !== 'NotAllowedError') showError(err);
        }
        break;
      case 'unlock': await lock.unlock(); break;
      case 'shared-pick':
      case 'shared-files':
        try {
          if (name === 'shared-pick') await useSharedFolder(); else await chooseSharedFiles();
        } catch (err) {
          showError(err);
        }
        sharedFolderChanged();
        break;
      case 'shared-stop':
        if (await confirmDialog({ title: 'Stop using the shared folder?', message: 'New receipts will upload to your own Drive folder instead.', ok: 'Stop Using', destructive: true })) {
          uploader.setSharedFolder(null);
          sharedFolderChanged();
        }
        break;
    }
  }

  document.addEventListener('click', e => {
    const el = e.target.closest('[data-act]');
    if (!el || el.disabled) return;
    if (el.type === 'checkbox') return;  // handled on change
    act(el.dataset.act, el, e);
  });
  document.addEventListener('change', e => {
    const el = e.target.closest('input[type=checkbox][data-act]');
    if (el) act(el.dataset.act, el, e);
  });
  document.addEventListener('input', e => {
    if (e.target.id === 'driveSearch') { ui.drive.search = e.target.value; runDriveSearch(); }
  });
  for (const id of ['#cameraInput', '#fileInput']) {
    $(id).addEventListener('change', e => {
      const files = e.target.files;
      addPagesFromFiles(files).finally(() => { e.target.value = ''; });
    });
  }

  // ---- lock screen ----

  function renderLock() {
    const el = $('#lock');
    el.classList.toggle('show', lock.isLocked);
    if (lock.isLocked) {
      el.innerHTML = `<div class="big">${I.lock}</div><h2>HSA Receipts is locked</h2>
        <button class="btn prom" data-act="unlock" style="min-width:220px">Unlock</button>
        ${lock.error ? `<div class="msg">${h(lock.error)}</div>` : ''}`;
    }
  }

  // ---- startup ----

  function render() {
    renderHead();
    renderMain();
    renderLock();
  }

  HSA.emit = () => {
    renderMain();
    renderLock();
    if (ui.sheet && ui.sheet.live) ui.sheet.render($('#sheet'));
  };

  /** When the hour-long Google token has run out, bounce through Google (silently) for a new one. */
  function refreshTokenIfNeeded() {
    if (!auth.isSignedIn || auth.hasToken || !navigator.onLine || ui.sheet) return false;
    const last = parseInt(sessionStorage.getItem('silentAt') || '0', 10);
    if (Date.now() - last < 2 * 60_000) return false;  // don't loop if Google keeps saying no
    sessionStorage.setItem('silentAt', String(Date.now()));
    auth.signIn({ silent: true });
    return true;
  }

  async function start() {
    await auth.handleRedirect();
    if (refreshTokenIfNeeded()) return;
    lock.start();
    try { await store.load(); } catch (e) { showError(e); }
    render();
    uploader.processQueue();

    addEventListener('online', () => { render(); uploader.processQueue(); });
    addEventListener('offline', () => renderMain());
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) return;
      if (!refreshTokenIfNeeded()) { renderMain(); uploader.processQueue(); }
    });
    if ('serviceWorker' in navigator && location.protocol === 'https:') {
      navigator.serviceWorker.register('sw.js').catch(() => {});
    }
  }

  start();
})(globalThis.HSA = globalThis.HSA || {});
