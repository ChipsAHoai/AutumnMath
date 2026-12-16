// Uploads every receipt that isn't in Drive yet and keeps the Google Sheet log up to date.
// Runs on load, after each save, when the page comes back to the front, and when the device gets back online.
(function (HSA) {
  'use strict';

  const { drive, sheets, auth } = HSA.google;
  const store = HSA.store;

  const uploader = {
    isRunning: false,
    sheetError: null,
    current: null,
    folderCache: {},

    get rootFolderName() {
      if (this.sharedFolder) return this.sharedFolder.name;
      const n = (localStorage.getItem('driveFolderName') || '').trim();
      return n || 'HSA Receipts';
    },

    /**
     * A folder someone shared with you, picked in Google's file chooser: {id, name, seesAll}.
     * seesAll: the app could see what was already inside it, so a missing year folder or log really is missing
     * and may be created. Otherwise it is only hidden from the app, and has to be picked rather than duplicated.
     */
    get sharedFolder() {
      try { return JSON.parse(localStorage.getItem('sharedFolder')); } catch { return null; }
    },
    setSharedFolder(folder) {
      if (folder) localStorage.setItem('sharedFolder', JSON.stringify(folder));
      else localStorage.removeItem('sharedFolder');
      localStorage.removeItem('spreadsheetID');
    },
    useSpreadsheet(id) { localStorage.setItem('spreadsheetID', id); },
    get spreadsheetName() { return `${this.rootFolderName} Log`; },
    get spreadsheetID() { return localStorage.getItem('spreadsheetID'); },
    get spreadsheetURL() {
      return this.spreadsheetID ? `https://docs.google.com/spreadsheets/d/${this.spreadsheetID}` : null;
    },
    get hasPendingWork() { return store.receipts.some(r => r.status !== 'uploaded' || !r.sheetSynced); },
    get waitingCount() { return store.receipts.filter(r => r.status !== 'uploaded').length; },

    /** Safe to call any time; if a run is going, this waits for it. */
    async processQueue() {
      if (this.current) return this.current;
      if (!auth.hasToken || !navigator.onLine || !this.hasPendingWork) return;
      this.isRunning = true;
      HSA.emit();
      this.current = this.drain().finally(() => {
        this.current = null;
        this.isRunning = false;
        HSA.emit();
      });
      return this.current;
    },

    async drain() {
      this.folderCache = {};
      let retryFailed = true;
      for (;;) {
        const uploads = store.receipts.filter(r =>
          r.status === 'pending' || r.status === 'uploading' || (retryFailed && r.status === 'failed'));
        retryFailed = false;
        const sheetNeeded = () => store.receipts.some(r => r.status === 'uploaded' && !r.sheetSynced);
        if (!uploads.length && !sheetNeeded()) return;
        for (const r of uploads) {
          if (!(await this.upload(r))) return;  // signed out or offline: stop and try later
        }
        if (sheetNeeded() && !(await this.syncSheet())) return;
      }
    },

    async rootID() {
      const shared = this.sharedFolder;
      return shared ? shared.id : this.folderID(this.rootFolderName, null);
    },

    async yearFolderID(year) {
      const rootID = await this.rootID();
      const shared = this.sharedFolder;
      if (!shared || shared.seesAll) return this.folderID(year, rootID);
      const key = `${rootID}/${year}`;
      this.folderCache[key] = this.folderCache[key] || await drive.findFile(year, drive.FOLDER, rootID);
      if (!this.folderCache[key]) {
        throw new Error(`The app can't see a “${year}” folder in “${shared.name}”. In Settings, tap “Choose Files in Shared Folder” `
          + `and select it. If there isn't one yet, create it in Google Drive first.`);
      }
      return this.folderCache[key];
    },

    async folderID(name, parent) {
      const key = `${parent || 'root'}/${name}`;
      if (!this.folderCache[key]) this.folderCache[key] = await drive.findOrCreateFolder(name, parent);
      return this.folderCache[key];
    },

    /** Returns false if the queue should stop (sign-in needed). */
    async upload(original) {
      await store.modify(original.id, r => { r.status = 'uploading'; });
      try {
        const yearID = await this.yearFolderID(String(HSA.model.yearOf(original)));
        const files = await store.files(original.id);
        if (!files || !files.pdf) throw new Error('The PDF for this receipt is missing on this device.');
        const r = store.get(original.id) || original;  // picks up edits made while waiting
        const fileID = await drive.uploadPDF(files.pdf, HSA.model.driveFileName(r), HSA.model.driveDescription(r), yearID);
        await store.modify(r.id, x => {
          x.status = 'uploaded'; x.driveFileID = fileID; x.lastError = null; x.sheetSynced = false;
        });
        return true;
      } catch (e) {
        const stop = e.needsSignIn || !navigator.onLine;
        await store.modify(original.id, x => {
          x.status = stop ? 'pending' : 'failed';
          x.lastError = stop ? null : e.message;
        });
        return !stop;
      }
    },

    async sheetID() {
      const shared = this.sharedFolder;
      if (shared && this.spreadsheetID) return this.spreadsheetID;  // picked in the file chooser
      const rootID = await this.rootID();
      const found = await drive.findFile(this.spreadsheetName, drive.SHEET, rootID);
      if (found) return found;
      if (shared && !shared.seesAll) {
        throw new Error(`The app can't see “${this.spreadsheetName}”. In Settings, tap “Choose Files in Shared Folder” and select it.`);
      }
      return drive.createFile(this.spreadsheetName, drive.SHEET, rootID);
    },

    async syncSheet() {
      try {
        const sheetID = await this.sheetID();
        await sheets.writeHeader(sheetID);  // every time, so older sheets get new column titles
        localStorage.setItem('spreadsheetID', sheetID);

        const todo = store.receipts.filter(r => r.status === 'uploaded' && !r.sheetSynced)
          .sort((a, b) => a.serviceDate.localeCompare(b.serviceDate));
        const snapshot = new Map(todo.map(r => [r.id, JSON.stringify(r)]));
        const ids = await sheets.receiptIDColumn(sheetID);
        const rowForID = {};
        ids.forEach((id, i) => { if (id && !rowForID[id]) rowForID[id] = i + 1; });

        const newRows = [];
        for (const r of todo) {
          if (rowForID[r.id]) await sheets.update(sheetID, rowForID[r.id], r);
          else newRows.push(r);
        }
        if (newRows.length) await sheets.append(sheetID, newRows);

        for (const r of todo) {
          // If it was edited meanwhile, leave it for the next pass.
          await store.modify(r.id, x => { if (JSON.stringify(x) === snapshot.get(r.id)) x.sheetSynced = true; });
        }
        this.sheetError = null;
        return true;
      } catch (e) {
        this.sheetError = e.needsSignIn ? null : e.message;
        HSA.emit();
        return false;
      }
    },
  };

  HSA.uploader = uploader;
})(globalThis.HSA = globalThis.HSA || {});
