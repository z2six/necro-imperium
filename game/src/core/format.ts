const SUF = ['', 'k', 'm', 'b', 't', 'qa', 'qi', 'sx', 'sp', 'oc', 'no', 'dc'];
export function fmt(n: number, dec = 2): string {
  if (!isFinite(n)) return '∞';
  const neg = n < 0; n = Math.abs(n);
  if (n < 1000) { const s = n < 10 && n % 1 ? n.toFixed(1) : Math.floor(n).toString(); return (neg ? '-' : '') + s; }
  const e = Math.min(SUF.length - 1, Math.floor(Math.log10(n) / 3));
  const v = n / Math.pow(1000, e);
  const s = v >= 100 ? v.toFixed(0) : v >= 10 ? v.toFixed(Math.max(0, dec - 1)) : v.toFixed(dec);
  return (neg ? '-' : '') + s.replace(/\.0+$/, '').replace(/(\.\d*?)0+$/, '$1') + SUF[e];
}
export function fmtTime(s: number): string {
  s = Math.max(0, Math.floor(s));
  const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), x = s % 60;
  if (h) return `${h}h ${m.toString().padStart(2, '0')}m`;
  if (m) return `${m}m ${x.toString().padStart(2, '0')}s`;
  return `${x}s`;
}
