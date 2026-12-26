// The same model as in src/wetwall/model.py. A test checks that both give equal results.
export const RULES = ['clock', 'ready', 'fast', 'dryer']
class Luck { constructor(s) { this.s = Math.imul(s, 2654435761) >>> 0 } u() { this.s = (this.s + 0x6D2B79F5) >>> 0; let t = this.s; t = Math.imul(t ^ t >>> 15, t | 1) >>> 0; t = (t ^ t + (Math.imul(t ^ t >>> 7, t | 61) >>> 0)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 } }
const place = (a, x) => { x = Math.min(Math.max(x, a[0]), a[a.length - 1]); let i = 0; while (i < a.length - 2 && x > a[i + 1]) i++; return [i, (x - a[i]) / (a[i + 1] - a[i])] }
export function hours(c, temp, damp) { const d = c.drying, [i, a] = place(d.humidity, damp), [j, b] = place(d.temp_f, temp), f = (p, q) => Math.log(d.hours[p][q]); return Math.exp((1 - a) * ((1 - b) * f(i, j) + b * f(i, j + 1)) + a * ((1 - b) * f(i + 1, j) + b * f(i + 1, j + 1))) }
const round = x => { const f = Math.floor(x), d = x - f; return d > .5 || d === .5 && f % 2 ? f + 1 : f }
export function floor(c, seed, n = c.rooms) { const r = new Luck(seed), p = ([lo, hi]) => round(lo + (hi - lo) * r.u()); return Array.from({ length: n }, () => ({ area: p(c.area), temp: p(c.temp), damp: p(c.damp) })) }
export const air = (c, q, dryer) => dryer ? Math.max(Math.min(q.damp, c.least), q.damp - c.dryer) : q.damp
export const dryHours = (c, q, dryer) => hours(c, q.temp, air(c, q, dryer))
const low = (L, key) => L.reduce((a, b) => { const p = key(a), q = key(b); for (let k = 0; k < p.length; k++) if (p[k] !== q[k]) return p[k] < q[k] ? a : b; return a })
export function run(c, rooms, rule, order, dryer, faster = 1) {
  const n = rooms.length, K = c.coats.length, passes = K + 2, all = [...Array(n).keys()], [start, end] = c.shift; if (rule === 'fast') faster = 2
  if (rule === 'dryer' && dryer == null) dryer = all.reduce((a, b) => dryHours(c, rooms[b]) > dryHours(c, rooms[a]) ? b : a)
  const need = rooms.map((q, i) => dryHours(c, q, i === dryer)); order ??= rule === 'dryer' ? [...all].sort((a, b) => need[b] - need[a] || a - b) : all
  const rank = []; order.forEach((i, k) => rank[i] = k); const step = Array(n).fill(0), free = Array(n).fill(0), since = Array(n).fill(0), dries = Array(n).fill(0), known = Array(n).fill(false), log = []; let t = start, wait = 0, spoiled = 0, at = -1
  for (;;) {
    const left = all.filter(i => step[i] < passes); if (!left.length) break; let i
    if (rule === 'clock') i = low(left, i => [step[i], rank[i]]); else { const ok = left.filter(i => free[i] <= t + 1e-9); i = ok.length ? low(ok, i => [rank[i]]) : low(left, i => [free[i], rank[i]]) }
    const work = rooms[i].area / c.speed / faster + (i !== at ? c.move : 0); let go = Math.max(t, free[i]); const day = Math.floor(go / 24); if (go < day * 24 + start) go = day * 24 + start; else if (go + work > day * 24 + end) go = (day + 1) * 24 + start
    for (let d = Math.floor(t / 24); d <= Math.floor(go / 24); d++) wait += Math.max(0, Math.min(go, d * 24 + end) - Math.max(t, d * 24 + start))
    let s = step[i]; const bad = s > 0 && s <= K && go - since[i] < c.spoil * dries[i] - 1e-9; if (bad) { spoiled++; known[i] = true; s-- }
    t = go + work; log.push([i, s, go, t, bad]); since[i] = t; dries[i] = s < K ? need[i] * c.coats[s] : 0; free[i] = t + (rule === 'clock' && s < K && !known[i] ? c.fixed : dries[i]); step[i] = s + 1; at = i
  }
  return { end: t, days: Math.floor(t / 24) + 1, wait, spoiled, work: log.reduce((a, q) => a + q[3] - q[2], 0), log, need, dryer }
}
