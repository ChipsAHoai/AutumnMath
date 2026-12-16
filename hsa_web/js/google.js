// Google sign-in (OAuth redirect, no popups, so it works from the Home Screen) and minimal
// Drive v3 / Sheets v4 clients. The drive.file scope means the app only sees files it created.
(function (HSA) {
  'use strict';

  const SCOPES = ['https://www.googleapis.com/auth/drive.file', 'email'];
  const DRIVE_SCOPE = SCOPES[0];
  const FOLDER = 'application/vnd.google-apps.folder';
  const SHEET = 'application/vnd.google-apps.spreadsheet';
  const PDF = 'application/pdf';
  const FILES = 'https://www.googleapis.com/drive/v3/files';

  class NeedsSignIn extends Error {
    constructor(msg = 'Google sign-in expired. Tap “Reconnect Google”.') { super(msg); this.needsSignIn = true; }
  }

  // ---- Auth ----
  // Access tokens last an hour. Google can't give a browser-only app a long-lived token, so when it
  // expires the app bounces through Google again (instant and silent when you're still signed in).

  const auth = {
    get email() { return localStorage.getItem('googleEmail'); },
    get token() {
      const t = JSON.parse(sessionStorage.getItem('googleToken') || 'null');
      return t && t.expires > Date.now() + 60_000 ? t.value : null;
    },
    get isSignedIn() { return !!this.email; },
    get hasToken() { return !!this.token; },
    error: null,

    redirectURI() { return location.origin + location.pathname.replace(/[^/]*$/, ''); },

    /** Leaves the page for Google. silent: don't show Google's screens (fails if you're not signed in to Google). */
    signIn({ silent = false } = {}) {
      const state = HSA.model.newID();
      // localStorage, not sessionStorage: on iPhone the return from Google can land in a fresh tab.
      localStorage.setItem('oauthState', JSON.stringify({ state, silent }));
      const params = new URLSearchParams({
        client_id: HSA.config.googleClientId,
        redirect_uri: this.redirectURI(),
        response_type: 'token',
        scope: SCOPES.join(' '),
        include_granted_scopes: 'true',
        state,
      });
      if (this.email) params.set('login_hint', this.email);
      if (silent) params.set('prompt', 'none');
      else if (!this.email) params.set('prompt', 'select_account');
      location.assign('https://accounts.google.com/o/oauth2/v2/auth?' + params);
    },

    /** Called on page load: picks up the token Google sent back in the URL fragment. */
    async handleRedirect() {
      if (!location.hash.includes('state=')) return;
      const p = new URLSearchParams(location.hash.slice(1));
      history.replaceState(null, '', location.pathname + location.search);
      let sent = null;
      try { sent = JSON.parse(localStorage.getItem('oauthState')); } catch (e) { /* treated as missing */ }
      localStorage.removeItem('oauthState');
      if (!sent || p.get('state') !== sent.state) {
        this.error = "Google sign-in didn't finish: this page lost track of it. Tap Sign in to try again.";
        return;
      }
      const error = p.get('error');
      if (error) {
        // A silent refresh that needs you to tap through Google: just show the Sign in button.
        if (sent.silent && ['interaction_required', 'login_required', 'consent_required'].includes(error)) return;
        this.error = error === 'access_denied' ? 'Google sign-in was cancelled, or access wasn\u2019t allowed.'
          : `Google sign-in failed: ${error}${p.get('error_description') ? ` (${p.get('error_description')})` : ''}`;
        return;
      }
      const token = p.get('access_token');
      if (!token) {
        this.error = "Google sign-in failed: Google didn't send back access.";
        return;
      }
      if (!(p.get('scope') || '').split(' ').includes(DRIVE_SCOPE)) {
        this.error = "Google Drive access wasn't allowed. Sign in again and tick the Drive checkbox.";
        return;
      }
      const info = await fetch('https://www.googleapis.com/oauth2/v3/userinfo', {
        headers: { Authorization: `Bearer ${token}` },
      }).then(r => r.ok ? r.json() : null).catch(() => null);
      const email = info && info.email;
      if (!email) {
        this.error = "Couldn't read which Google account you signed in with. Check your connection and sign in again.";
        return;
      }
      if (!(await HSA.model.isAllowed(email, HSA.config.allowedAccountHashes))) {
        fetch(`https://oauth2.googleapis.com/revoke?token=${encodeURIComponent(token)}`, { method: 'POST' }).catch(() => {});
        this.signOut();
        this.error = `${email || 'That account'} isn't allowed to use this app. Sign in with the shared HSA Google account.`;
        return;
      }
      localStorage.setItem('googleEmail', email);
      const expires = Date.now() + (parseInt(p.get('expires_in'), 10) || 3600) * 1000;
      sessionStorage.setItem('googleToken', JSON.stringify({ value: token, expires }));
      this.error = null;
    },

    signOut() {
      const t = this.token;
      if (t) fetch(`https://oauth2.googleapis.com/revoke?token=${encodeURIComponent(t)}`, { method: 'POST' }).catch(() => {});
      localStorage.removeItem('googleEmail');
      sessionStorage.removeItem('googleToken');
    },

    expire() { sessionStorage.removeItem('googleToken'); },
  };

  // ---- REST ----

  async function api(url, { method = 'GET', json, body, headers = {}, raw = false } = {}) {
    const token = auth.token;
    if (!token) throw new NeedsSignIn(auth.isSignedIn ? undefined : 'Not signed in to Google.');
    const h = { Authorization: `Bearer ${token}`, ...headers };
    if (json !== undefined) { h['Content-Type'] = 'application/json'; body = JSON.stringify(json); }
    let res;
    try {
      res = await fetch(url, { method, headers: h, body });
    } catch {
      throw new Error("Couldn't reach Google. Check your connection.");
    }
    if (res.status === 401) { auth.expire(); HSA.emit(); throw new NeedsSignIn(); }
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      let msg = text;
      try { msg = JSON.parse(text).error.message || text; } catch {}
      throw new Error(`Google error ${res.status}: ${String(msg).slice(0, 300)}`);
    }
    return raw ? res : res.json();
  }

  const q = s => "'" + String(s).replace(/\\/g, '\\\\').replace(/'/g, "\\'") + "'";
  const url = (base, params) => base + '?' + new URLSearchParams(params);

  const drive = {
    FOLDER, SHEET, PDF,

    async findFile(name, mimeType, parentID) {
      const res = await api(url(FILES, {
        q: `name = ${q(name)} and mimeType = ${q(mimeType)} and ${q(parentID || 'root')} in parents and trashed = false`,
        fields: 'files(id)', spaces: 'drive', pageSize: '1',
      }));
      return res.files[0] ? res.files[0].id : null;
    },

    /** A file with no content: a folder or an empty Google Sheet. */
    async createFile(name, mimeType, parentID) {
      const meta = { name, mimeType };
      if (parentID) meta.parents = [parentID];
      return (await api(FILES + '?fields=id', { method: 'POST', json: meta })).id;
    },

    async findOrCreateFolder(name, parentID) {
      return (await this.findFile(name, FOLDER, parentID)) || this.createFile(name, FOLDER, parentID);
    },

    async uploadPDF(pdf, name, description, parentID) {
      const boundary = 'hsa-' + HSA.model.newID();
      const meta = JSON.stringify({ name, description, mimeType: PDF, parents: [parentID] });
      const body = new Blob([
        `--${boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n${meta}\r\n`,
        `--${boundary}\r\nContent-Type: application/pdf\r\n\r\n`, pdf, `\r\n--${boundary}--\r\n`,
      ]);
      const res = await api('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id', {
        method: 'POST', body, headers: { 'Content-Type': `multipart/related; boundary=${boundary}` },
      });
      return res.id;
    },

    listChildren(folderID) {
      return this.list(`${q(folderID)} in parents and trashed = false`, 'name desc');
    },

    /** Every receipt PDF the app uploaded: name, description (provider, amount, notes) and the text in the PDF. */
    searchPDFs(text) {
      return this.list(`fullText contains ${q(text)} and mimeType = ${q(PDF)} and trashed = false`);
    },

    async download(fileID) {
      const res = await api(url(`${FILES}/${encodeURIComponent(fileID)}`, { alt: 'media' }), { raw: true });
      return res.blob();
    },

    async list(query, orderBy) {
      let files = [], pageToken;
      do {
        const params = { q: query, fields: 'nextPageToken,files(id,name,mimeType,description,modifiedTime)',
          spaces: 'drive', pageSize: '200' };
        if (orderBy) params.orderBy = orderBy;
        if (pageToken) params.pageToken = pageToken;
        const page = await api(url(FILES, params));
        files = files.concat(page.files || []);
        pageToken = page.nextPageToken;
      } while (pageToken);
      return files;
    },

    webURL(file) {
      return file.mimeType === SHEET ? `https://docs.google.com/spreadsheets/d/${file.id}`
        : `https://drive.google.com/file/d/${file.id}/view`;
    },
  };

  /** One row per receipt, matched by the Receipt ID column (J), so rows update in place even after sorting. */
  const sheets = {
    url(id, range, params, suffix = '') {
      const base = `https://sheets.googleapis.com/v4/spreadsheets/${id}/values/${encodeURIComponent(range)}${suffix}`;
      return params ? url(base, params) : base;
    },
    writeHeader(id) {
      return api(this.url(id, 'A1:K1', { valueInputOption: 'RAW' }),
        { method: 'PUT', json: { values: [HSA.model.SHEET_HEADER] } });
    },
    async receiptIDColumn(id) {
      const res = await api(this.url(id, 'J:J'));
      return (res.values || []).map(row => row[0] || '');
    },
    update(id, row, receipt) {
      return api(this.url(id, `A${row}:K${row}`, { valueInputOption: 'USER_ENTERED' }),
        { method: 'PUT', json: { values: [HSA.model.sheetRow(receipt)] } });
    },
    append(id, receipts) {
      return api(this.url(id, 'A:K', { valueInputOption: 'USER_ENTERED', insertDataOption: 'INSERT_ROWS' }, ':append'),
        { method: 'POST', json: { values: receipts.map(HSA.model.sheetRow) } });
    },
  };

  // ---- Google's file chooser (Picker) ----
  // With the drive.file scope the app only sees files it made, plus files and folders picked here.
  // That's how a folder someone shared with you becomes usable.

  let pickerLoad;
  function loadPicker() {
    pickerLoad = pickerLoad || new Promise((resolve, reject) => {
      const fail = () => { pickerLoad = null; reject(new Error("Couldn't load Google's file chooser. Check your connection.")); };
      const s = document.createElement('script');
      s.src = 'https://apis.google.com/js/api.js';
      s.onload = () => gapi.load('picker', { callback: resolve, onerror: fail });
      s.onerror = fail;
      document.head.appendChild(s);
    });
    return pickerLoad;
  }

  const picker = {
    get available() { return !!HSA.config.pickerApiKey; },

    /**
     * Shows the chooser. Resolves with the picked [{id, name, mimeType}], or [] if cancelled.
     * folderOnly: pick one folder (shared with you, or your own). parentID: pick several things inside that folder.
     */
    async pick({ title, folderOnly = false, parentID = null }) {
      const token = auth.token;
      if (!token) throw new NeedsSignIn();
      await loadPicker();
      const gp = google.picker;
      const views = [];
      if (folderOnly) {
        views.push(new gp.DocsView().setIncludeFolders(true).setSelectFolderEnabled(true).setMimeTypes(FOLDER)
          .setOwnedByMe(false).setMode(gp.DocsViewMode.LIST));
        views.push(new gp.DocsView(gp.ViewId.FOLDERS).setSelectFolderEnabled(true).setMode(gp.DocsViewMode.LIST));
      } else {
        views.push(new gp.DocsView().setParent(parentID).setIncludeFolders(true).setSelectFolderEnabled(true)
          .setMimeTypes([FOLDER, SHEET].join(',')).setMode(gp.DocsViewMode.LIST));
      }
      return new Promise(resolve => {
        const builder = new gp.PickerBuilder()
          .setAppId(HSA.config.projectNumber)
          .setDeveloperKey(HSA.config.pickerApiKey)
          .setOAuthToken(token)
          .setOrigin(location.origin)
          .setTitle(title)
          .setCallback(data => {
            const action = data[gp.Response.ACTION];
            if (action === gp.Action.PICKED) {
              resolve((data[gp.Response.DOCUMENTS] || []).map(d => ({
                id: d[gp.Document.ID], name: d[gp.Document.NAME], mimeType: d[gp.Document.MIME_TYPE],
              })));
            } else if (action === gp.Action.CANCEL) {
              resolve([]);
            }
          });
        if (!folderOnly) builder.enableFeature(gp.Feature.MULTISELECT_ENABLED);
        views.forEach(v => builder.addView(v));
        builder.build().setVisible(true);
      });
    },
  };

  HSA.google = { auth, drive, sheets, picker, NeedsSignIn };
})(globalThis.HSA = globalThis.HSA || {});
