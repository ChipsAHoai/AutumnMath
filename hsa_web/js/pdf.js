// Turns photos into small JPEG pages, and JPEG pages into a PDF (one page per image, US Letter width).
(function (HSA) {
  'use strict';

  const MAX_SIDE = 2000;
  const QUALITY = 0.6;

  /** A File/Blob image -> { blob: JPEG, width, height }, upright and at most 2000 px on its longest side. */
  async function preparePage(file) {
    let bitmap;
    try {
      bitmap = await createImageBitmap(file, { imageOrientation: 'from-image' });
    } catch {
      bitmap = await new Promise((resolve, reject) => {
        const img = new Image();
        img.onload = () => resolve(img);
        img.onerror = () => reject(new Error("Couldn't read that picture."));
        img.src = URL.createObjectURL(file);
      });
    }
    const w0 = bitmap.width, h0 = bitmap.height;
    const scale = Math.min(1, MAX_SIDE / Math.max(w0, h0, 1));
    const width = Math.max(1, Math.round(w0 * scale)), height = Math.max(1, Math.round(h0 * scale));
    const canvas = document.createElement('canvas');
    canvas.width = width; canvas.height = height;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, width, height);
    ctx.drawImage(bitmap, 0, 0, width, height);
    if (bitmap.close) bitmap.close();
    const blob = await new Promise(r => canvas.toBlob(r, 'image/jpeg', QUALITY));
    if (!blob) throw new Error("Couldn't read that picture.");
    return { blob, width, height };
  }

  /** pages: [{ bytes: Uint8Array (JPEG), width, height }] -> Uint8Array PDF */
  function buildPDF(pages) {
    const enc = new TextEncoder();
    const chunks = [];
    const offsets = [];
    let length = 0;
    const push = part => {
      const bytes = typeof part === 'string' ? enc.encode(part) : part;
      chunks.push(bytes);
      length += bytes.length;
    };
    // Objects: 1 catalog, 2 pages, then per page: page, contents, image.
    const pageIDs = pages.map((_, i) => 3 + i * 3);
    const total = 2 + pages.length * 3;
    const obj = (id, body) => { offsets[id] = length; push(`${id} 0 obj\n`); body(); push('\nendobj\n'); };

    push('%PDF-1.4\n');
    obj(1, () => push('<< /Type /Catalog /Pages 2 0 R >>'));
    obj(2, () => push(`<< /Type /Pages /Kids [${pageIDs.map(id => `${id} 0 R`).join(' ')}] /Count ${pages.length} >>`));
    pages.forEach((p, i) => {
      const pageID = pageIDs[i], contentID = pageID + 1, imageID = pageID + 2;
      const w = 612, h = Math.round(612 * (p.height / Math.max(p.width, 1)) * 100) / 100;
      obj(pageID, () => push(`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 ${w} ${h}] ` +
        `/Resources << /XObject << /Im0 ${imageID} 0 R >> >> /Contents ${contentID} 0 R >>`));
      const draw = `q ${w} 0 0 ${h} 0 0 cm /Im0 Do Q`;
      obj(contentID, () => push(`<< /Length ${draw.length} >>\nstream\n${draw}\nendstream`));
      obj(imageID, () => {
        push(`<< /Type /XObject /Subtype /Image /Width ${p.width} /Height ${p.height} ` +
          `/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${p.bytes.length} >>\nstream\n`);
        push(p.bytes);
        push('\nendstream');
      });
    });
    const xref = length;
    let table = `xref\n0 ${total + 1}\n0000000000 65535 f \n`;
    for (let id = 1; id <= total; id++) table += `${String(offsets[id]).padStart(10, '0')} 00000 n \n`;
    push(table + `trailer\n<< /Size ${total + 1} /Root 1 0 R >>\nstartxref\n${xref}\n%%EOF\n`);

    const out = new Uint8Array(length);
    let at = 0;
    for (const c of chunks) { out.set(c, at); at += c.length; }
    return out;
  }

  /** pages: [{ blob, width, height }] -> PDF Blob */
  async function makePDF(pages) {
    const withBytes = await Promise.all(pages.map(async p => ({
      bytes: new Uint8Array(await p.blob.arrayBuffer()), width: p.width, height: p.height,
    })));
    return new Blob([buildPDF(withBytes)], { type: 'application/pdf' });
  }

  HSA.pdf = { preparePage, buildPDF, makePDF };
})(globalThis.HSA = globalThis.HSA || {});
