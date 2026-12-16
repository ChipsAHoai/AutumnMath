// Receipts live in this browser's IndexedDB first (so nothing is lost offline), then upload to Drive.
// Stores: "receipts" (metadata), "files" (the PDF and page images, keyed by receipt id).
(function (HSA) {
  'use strict';

  let dbPromise;
  function open() {
    dbPromise = dbPromise || new Promise((resolve, reject) => {
      const req = indexedDB.open('hsa-receipts', 1);
      req.onupgradeneeded = () => {
        const db = req.result;
        if (!db.objectStoreNames.contains('receipts')) db.createObjectStore('receipts', { keyPath: 'id' });
        if (!db.objectStoreNames.contains('files')) db.createObjectStore('files', { keyPath: 'id' });
      };
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => reject(req.error);
    });
    return dbPromise;
  }

  async function tx(stores, mode, work) {
    const db = await open();
    return new Promise((resolve, reject) => {
      const t = db.transaction(stores, mode);
      let result;
      Promise.resolve(work(t)).then(r => { result = r; });
      t.oncomplete = () => resolve(result);
      t.onerror = () => reject(t.error);
      t.onabort = () => reject(t.error || new Error('Storage write was cancelled.'));
    });
  }
  const req = r => new Promise((resolve, reject) => { r.onsuccess = () => resolve(r.result); r.onerror = () => reject(r.error); });

  const store = {
    receipts: [],

    async load() {
      const all = await tx(['receipts'], 'readonly', t => req(t.objectStore('receipts').getAll()));
      // An upload interrupted by closing the page gets retried.
      for (const r of all) if (r.status === 'uploading') r.status = 'pending';
      all.sort((a, b) => b.createdAt - a.createdAt);
      this.receipts = all;
      // Ask the browser not to clear our storage when space runs low.
      if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
      return all;
    },

    get(id) { return this.receipts.find(r => r.id === id); },

    async add(receipt, files) {
      await tx(['receipts', 'files'], 'readwrite', t => {
        t.objectStore('receipts').put(receipt);
        t.objectStore('files').put({ id: receipt.id, ...files });
      });
      this.receipts.unshift(receipt);
      HSA.emit();
    },

    async modify(id, change) {
      const r = this.get(id);
      if (!r) return;
      change(r);
      await tx(['receipts'], 'readwrite', t => { t.objectStore('receipts').put(r); });
      HSA.emit();
    },

    setReimbursed(id, value) {
      return this.modify(id, r => { r.reimbursed = value; r.sheetSynced = false; });
    },

    /** Deletes from this device only. The copy in Google Drive is kept. */
    async remove(id) {
      await tx(['receipts', 'files'], 'readwrite', t => {
        t.objectStore('receipts').delete(id);
        t.objectStore('files').delete(id);
      });
      this.receipts = this.receipts.filter(r => r.id !== id);
      HSA.emit();
    },

    /** { pdf: Blob, pages?: [Blob] } */
    files(id) { return tx(['files'], 'readonly', t => req(t.objectStore('files').get(id))); },
  };

  HSA.store = store;
})(globalThis.HSA = globalThis.HSA || {});
