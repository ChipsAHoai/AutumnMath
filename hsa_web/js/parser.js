// Guesses the provider, amount paid, date of service and category from a receipt's text lines.
// A port of the iPhone app's ReceiptParser. Amounts are cents; dates are "YYYY-MM-DD".
(function (HSA) {
  'use strict';

  const escapeRE = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const wordCache = new Map();
  function containsWord(text, word) {
    let re = wordCache.get(word);
    if (!re) {
      re = new RegExp(`(?<![a-z0-9])${escapeRE(word)}(?![a-z0-9])`, 'i');
      wordCache.set(word, re);
    }
    return re.test(text);
  }

  // ---- Amount ----

  /** Dollar amounts with cents, e.g. "$1,234.56" or "21.48". Requiring cents skips zips, phones, quantities. */
  const MONEY = /(?<![\d.,$])\$?\s?(\d{1,3}(?:,\d{3})+|\d+)\.(\d{2})(?!\d)(?!\.\d)/g;

  function moneyValues(line) {
    const out = [];
    for (const m of line.matchAll(MONEY)) {
      if (m.index > 0 && line[m.index - 1] === '-') continue;  // a credit or discount
      out.push(parseInt(m[1].replace(/,/g, ''), 10) * 100 + parseInt(m[2], 10));
    }
    return out;
  }

  /** What the patient actually paid or owes: the number that matters for HSA. */
  const PAID = ['patient responsibility', 'your responsibility', 'patient balance', 'patient portion',
    'amount due', 'balance due', 'total due', 'you owe', 'amount paid', 'you paid',
    'patient paid', 'patient pay', 'your cost', 'payment received', 'paid today', 'copay', 'co-pay'];
  const TOTAL = ['grand total', 'total', 'amount', 'balance'];
  const TENDER = ['visa', 'mastercard', 'amex', 'american express', 'discover', 'debit', 'credit',
    'payment', 'paid', 'cash', 'hsa', 'fsa', 'charged'];
  const NOT_TOTAL = ['subtotal', 'sub total', 'sub-total', 'savings', 'you saved', 'discount', 'tax', 'change',
    'insurance paid', 'plan paid', 'insurance payment', 'adjustment', 'previous balance',
    'total items', 'points', 'rewards', 'total charges', 'billed'];

  function findAmount(lines) {
    let best = null;
    lines.forEach((line, i) => {
      const lower = line.toLowerCase();
      if (NOT_TOTAL.some(w => containsWord(lower, w))) return;
      let rank;
      if (PAID.some(w => containsWord(lower, w))) rank = 3;
      else if (TOTAL.some(w => containsWord(lower, w))) rank = 2;
      else if (TENDER.some(w => containsWord(lower, w))) rank = 1;
      else return;
      let values = moneyValues(line);
      if (!values.length && i + 1 < lines.length) values = moneyValues(lines[i + 1]);  // amount on the next line
      const value = values[values.length - 1];
      if (!(value > 0)) return;
      if (!best || rank > best.rank || (rank === best.rank && value > best.value)) best = { rank, value };
    });
    if (best) return best.value;
    const all = lines.flatMap(moneyValues).filter(v => v > 0);
    return all.length ? Math.max(...all) : null;
  }

  // ---- Date ----

  const MONTHS = ['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec'];
  const MONTH = '(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\\.?';
  // [regex, capture-group index of [year, month, day]]; the month group may be a name
  const DATE_PATTERNS = [
    [/\b(\d{1,2})[/.-](\d{1,2})[/.-](\d{4}|\d{2})\b/g, [3, 1, 2]],
    [/\b(\d{4})[/.-](\d{1,2})[/.-](\d{1,2})\b/g, [1, 2, 3]],
    [new RegExp(`\\b${MONTH}\\s+(\\d{1,2})(?:st|nd|rd|th)?,?\\s+(\\d{4})\\b`, 'gi'), [3, 1, 2]],
    [new RegExp(`\\b(\\d{1,2})\\s+${MONTH},?\\s+(\\d{4})\\b`, 'gi'), [3, 2, 1]],
  ];
  const SERVICE_DATE_LABELS = ['date of service', 'service date', 'dos', 'visit date', 'date'];

  function makeDate(year, month, day, now) {
    if (month < 1 || month > 12 || day < 1 || day > 31) return null;
    const d = new Date(year, month - 1, day, 12);
    if (d.getDate() !== day) return null;                                // rejects Feb 30 etc.
    if (d.getTime() > now.getTime() + 24 * 3600 * 1000) return null;     // a future date is a refill or due date
    const tenYearsAgo = new Date(now); tenYearsAgo.setFullYear(now.getFullYear() - 10);
    if (d < tenYearsAgo) return null;
    return HSA.model.ymd(d);
  }

  function dates(line, now = new Date()) {
    const found = [];
    for (const [re, [yi, mi, di]] of DATE_PATTERNS) {
      for (const m of line.matchAll(re)) {
        const monthText = m[mi].toLowerCase();
        const month = /^\d+$/.test(monthText) ? parseInt(monthText, 10)
          : MONTHS.findIndex(p => monthText.startsWith(p)) + 1;
        let year = parseInt(m[yi], 10);
        const day = parseInt(m[di], 10);
        if (year < 100) year += 2000;
        const date = makeDate(year, month, day, now);
        if (date) found.push({ at: m.index, date });
      }
    }
    return found.sort((a, b) => a.at - b.at).map(f => f.date);
  }

  function findDate(lines, now = new Date()) {
    // Most specific label first, so "Date of Service" beats "Statement Date".
    const labeled = SERVICE_DATE_LABELS.flatMap(label => lines.filter(l => containsWord(l.toLowerCase(), label)));
    for (const line of [...labeled, ...lines]) {
      const d = dates(line, now)[0];
      if (d) return d;
    }
    return null;
  }

  // ---- Provider ----

  const KNOWN = [
    ['cvs', 'CVS Pharmacy'], ['walgreens', 'Walgreens'], ['rite aid', 'Rite Aid'],
    ['walmart', 'Walmart'], ['costco', 'Costco'], ['kroger', 'Kroger'], ['safeway', 'Safeway'],
    ['publix', 'Publix'], ['h-e-b', 'H-E-B'], ['amazon', 'Amazon'], ["sam's club", "Sam's Club"],
    ['duane reade', 'Duane Reade'], ['1-800 contacts', '1-800 Contacts'], ['lenscrafters', 'LensCrafters'],
    ['warby parker', 'Warby Parker'], ['kaiser', 'Kaiser Permanente'], ['quest diagnostics', 'Quest Diagnostics'],
    ['labcorp', 'Labcorp'], ['minuteclinic', 'MinuteClinic'], ['one medical', 'One Medical'],
    ['target', 'Target'],
  ];
  const NOT_PROVIDER = ['receipt', 'invoice', 'statement', 'welcome', 'thank', 'customer copy', 'store #', 'tel',
    'phone', 'fax', 'www', '.com', 'http', 'page', 'date', 'patient', 'account', 'copy', 'transaction', 'order'];

  const count = (s, re) => (s.match(re) || []).length;
  const capitalized = s => s.toLowerCase().replace(/(^|\s)(\S)/g, (_, a, b) => a + b.toUpperCase());

  function findProvider(lines) {
    const text = lines.join(' ').toLowerCase();
    const known = KNOWN.find(([match]) => containsWord(text, match));
    if (known) return known[1];

    for (const line of lines.slice(0, 8)) {
      const letters = count(line, /\p{L}/gu);
      const digits = count(line, /\p{N}/gu);
      const lower = line.toLowerCase();
      if (letters < 3 || digits >= letters) continue;
      if (/^\p{N}/u.test(line)) continue;  // street address
      if (NOT_PROVIDER.some(w => lower.includes(w))) continue;
      if (moneyValues(line).length) continue;
      const cleaned = line.replace(/^[\p{P}\s]+|[\p{P}\s]+$/gu, '');
      const shouting = cleaned === cleaned.toUpperCase() && letters > 3;
      return shouting ? capitalized(cleaned) : cleaned;
    }
    return null;
  }

  // ---- Category ----

  function guessCategory(lines) {
    const text = lines.join(' ').toLowerCase();
    const has = words => words.some(w => containsWord(text, w));
    if (has(['dental', 'dentist', 'dentistry', 'dds', 'dmd', 'orthodontic', 'orthodontics', 'orthodontist'])) return 'Dental';
    if (has(['optical', 'optometry', 'optometrist', 'ophthalmology', 'vision', 'eye exam', 'eyeglasses',
      'glasses', 'contact lenses', 'lenscrafters', 'warby parker', '1-800 contacts'])) return 'Vision';
    if (has(['psychotherapy', 'counseling', 'counselor', 'psychiatry', 'psychiatrist', 'psychologist',
      'behavioral health', 'mental health', 'lcsw', 'lmft'])) return 'Mental Health';
    if (has(['pharmacy', 'rx', 'prescription', 'cvs', 'walgreens', 'rite aid', 'drug', 'drugstore'])) return 'Pharmacy';
    if (has(['clinic', 'hospital', 'medical', 'physician', 'md', 'urgent care', 'laboratory', 'copay',
      'patient', 'pediatrics', 'physical therapy'])) return 'Medical';
    return null;
  }

  function parse(rawLines, now = new Date()) {
    const lines = rawLines.map(l => l.trim()).filter(Boolean);
    return {
      provider: findProvider(lines),
      amount: findAmount(lines),
      date: findDate(lines, now),
      category: guessCategory(lines),
    };
  }

  HSA.parser = { parse, moneyValues, findAmount, findDate, findProvider, guessCategory, dates, containsWord };
})(globalThis.HSA = globalThis.HSA || {});
