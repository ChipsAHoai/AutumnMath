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
      const n = (localStorage.getItem('driveFolderName') || '').trim();
      return n || 'HSA Receipts';
    },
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

    async folderID(name, parent) {
      const key = `${parent || 'root'}/${name}`;
      if (!this.folderCache[key]) this.folderCache[key] = await drive.findOrCreateFolder(name, parent);
      return this.folderCache[key];
    },

    /** Returns false if the queue should stop (sign-in needed). */
    async upload(original) {
      await store.modify(original.id, r => { r.status = 'uploading'; });
      try {
        const rootID = await this.folderID(this.rootFolderName, null);
        const yearID = await this.folderID(String(HSA.model.yearOf(original)), rootID);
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

    async syncSheet() {
      try {
        const rootID = await this.folderID(this.rootFolderName, null);
        const sheetID = (await drive.findFile(this.spreadsheetName, drive.SHEET, rootID))
          || (await drive.createFile(this.spreadsheetName, drive.SHEET, rootID));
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
