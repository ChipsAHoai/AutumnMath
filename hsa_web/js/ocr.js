// Reads a receipt's text in the browser with Tesseract.js (nothing is sent anywhere).
// The library and English data (~15 MB) download the first time and are cached after that.
(function (HSA) {
  'use strict';

  const SRC = 'https://cdn.jsdelivr.net/npm/tesseract.js@5.1.1/dist/tesseract.min.js';
  let workerPromise;

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = src; s.async = true; s.crossOrigin = 'anonymous';
      s.onload = resolve;
      s.onerror = () => reject(new Error('Could not load the text reader.'));
      document.head.appendChild(s);
    });
  }

  function worker() {
    workerPromise = workerPromise || (async () => {
      if (!globalThis.Tesseract) await loadScript(SRC);
      return Tesseract.createWorker('eng');
    })().catch(e => { workerPromise = null; throw e; });
    return workerPromise;
  }

  /** blobs: JPEG pages -> text lines, top to bottom (first 3 pages). */
  async function readLines(blobs) {
    const w = await worker();
    const lines = [];
    for (const blob of blobs.slice(0, 3)) {
      const { data } = await w.recognize(blob);
      lines.push(...String(data.text || '').split('\n'));
    }
    return lines.map(l => l.trim()).filter(Boolean);
  }

  HSA.ocr = { readLines };
})(globalThis.HSA = globalThis.HSA || {});
