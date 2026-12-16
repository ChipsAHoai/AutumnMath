// Receipts, Drive file names/descriptions, the Sheet row and the CSV export.
// Amounts are whole cents; dates of service are "YYYY-MM-DD" strings (no time zone surprises).
(function (HSA) {
  'use strict';

  const CATEGORIES = ['Medical', 'Dental', 'Vision', 'Pharmacy', 'Mental Health', 'Other'];

  const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });

  /** 4520 -> "$45.20" */
  function money(cents) { return usd.format((cents || 0) / 100); }

  /** 4520 -> "45.20" (no grouping), for file names and inputs */
  function plain(cents) {
    const c = Math.round(cents || 0);
    return `${Math.floor(c / 100)}.${String(c % 100).padStart(2, '0')}`;
  }

  /** "$1,234.5" -> 123450; anything that isn't a non-negative amount -> null */
  function parseAmount(text) {
    const s = String(text ?? '').replace(/[$,\s]/g, '');
    const m = /^(\d*)(?:\.(\d{0,2}))?$/.exec(s);
    if (!m || (m[1] === '' && !m[2])) return null;
    return parseInt(m[1] || '0', 10) * 100 + parseInt((m[2] || '').padEnd(2, '0') || '0', 10);
  }

  function ymd(d) {
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }
  function today() { return ymd(new Date()); }

  /** "2026-12-03" -> "Dec 3, 2026" */
  function prettyDate(s, style = 'medium') {
    const [y, m, d] = String(s).split('-').map(Number);
    if (!y || !m || !d) return s || '';
    return new Date(y, m - 1, d).toLocaleDateString('en-US', { dateStyle: style });
  }

  function yearOf(r) { return parseInt(String(r.serviceDate).slice(0, 4), 10); }

  function newID() {
    const id = (globalThis.crypto && crypto.randomUUID) ? crypto.randomUUID()
      : 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
          const r = Math.random() * 16 | 0;
          return (c === 'x' ? r : (r & 3 | 8)).toString(16);
        });
    return id.toUpperCase();  // matches the iPhone app's IDs in the Sheet
  }

  /** e.g. "2026-12-03_CVS-Pharmacy_45.20.pdf" */
  function driveFileName(r) {
    const name = String(r.provider || '').split(/[^\p{L}\p{N}]+/u).filter(Boolean).join('-');
    return `${r.serviceDate}_${name || 'Receipt'}_${plain(r.amount)}.pdf`;
  }

  /** Stored as the Drive file's description, so it's searchable in Drive. */
  function driveDescription(r) {
    const lines = [
      `Provider: ${r.provider}`,
      `Amount: ${money(r.amount)}`,
      `Service date: ${r.serviceDate}`,
      `Category: ${r.category}`,
    ];
    if (r.patient) lines.push(`Patient: ${r.patient}`);
    if (r.recordedBy) lines.push(`Recorded by: ${r.recordedBy}`);
    if (r.notes) lines.push(`Notes: ${r.notes}`);
    return lines.join('\n');
  }

  function driveURL(r) {
    return r.driveFileID ? `https://drive.google.com/file/d/${r.driveFileID}/view` : null;
  }

  /** The "Provider: …", "Amount: …" lines of an uploaded file's description. */
  function details(description) {
    return String(description || '').split('\n').map(line => {
      const i = line.indexOf(':');
      return i < 0 ? null : { label: line.slice(0, i).trim(), value: line.slice(i + 1).trim() };
    }).filter(Boolean);
  }
  function detail(description, label) {
    const d = details(description).find(x => x.label === label);
    return d ? d.value : null;
  }

  // ---- Google Sheet log (same columns as the iPhone app) ----

  const SHEET_HEADER = ['Service Date', 'Provider', 'Patient', 'Category', 'Amount',
    'Reimbursed', 'Notes', 'Receipt', 'Added', 'Receipt ID', 'Recorded By'];

  /** Stops text like "=…" or "+1…" from being read as a formula. */
  function sheetText(s) {
    s = String(s || '');
    return s && '=+-@'.includes(s[0]) ? "'" + s : s;
  }

  function sheetRow(r) {
    const url = driveURL(r);
    return [
      r.serviceDate,
      sheetText(r.provider),
      sheetText(r.patient),
      r.category,
      r.amount / 100,
      r.reimbursed ? 'Yes' : 'No',
      sheetText(r.notes),
      url ? `=HYPERLINK("${url}","Open PDF")` : '',
      ymd(new Date(r.createdAt)),
      r.id,
      r.recordedBy || '',
    ];
  }

  function csv(receipts) {
    const esc = s => `"${String(s || '').replace(/"/g, '""')}"`;
    const rows = ['Service Date,Provider,Patient,Category,Amount,Reimbursed,Notes,Drive Link,Recorded By'];
    for (const r of [...receipts].sort((a, b) => a.serviceDate.localeCompare(b.serviceDate))) {
      rows.push([r.serviceDate, esc(r.provider), esc(r.patient), r.category, plain(r.amount),
        r.reimbursed ? 'Yes' : 'No', esc(r.notes), driveURL(r) || '', esc(r.recordedBy)].join(','));
    }
    return rows.join('\n');
  }

  /** True if this email's SHA-256 is in the config's allowedAccountHashes. */
  async function isAllowed(email, hashes) {
    if (!email || !hashes || !hashes.length) return false;
    return hashes.map(h => h.toLowerCase()).includes(await sha256(email.trim().toLowerCase()));
  }
  async function sha256(text) {
    const buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return [...new Uint8Array(buf)].map(b => b.toString(16).padStart(2, '0')).join('');
  }

  HSA.model = {
    CATEGORIES, money, plain, parseAmount, ymd, today, prettyDate, yearOf, newID,
    driveFileName, driveDescription, driveURL, details, detail,
    SHEET_HEADER, sheetRow, csv, isAllowed, sha256,
  };
})(globalThis.HSA = globalThis.HSA || {});
