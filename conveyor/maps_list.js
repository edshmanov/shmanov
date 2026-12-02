// Run on a Google Maps search page (https://www.google.com/maps/search/<niche>+in+<Town>,+<ST>?hl=en).
// Scrolls the result list, then returns one line per business: S = has a website link, F = Facebook only, - = no site.
// Format: flag | name | rating/reviews | phone | category · street
const sleep = ms => new Promise(r => setTimeout(r, ms));
let feed = null;
for (let i = 0; i < 20 && !feed; i++) { feed = document.querySelector('div[role=feed]'); if (!feed) await sleep(500); }
for (let i = 0; i < 6; i++) { feed.scrollTop = feed.scrollHeight; await sleep(1200); }
const seen = new Set();
window.__leads = [...feed.querySelectorAll('div.Nv2PK')].map(c => {
  const name = (c.querySelector('.qBF1Pd') || {}).textContent || '';
  const ext = [...c.querySelectorAll('a[href]')].map(a => { try { return new URL(a.href).hostname } catch (e) { return '' } }).filter(h => h && !/google\./.test(h));
  const t = c.innerText;
  const rt = t.match(/(\d\.\d)\((\d[\d,]*)\)/) || [];
  const phone = (t.match(/\(\d{3}\) \d{3}-\d{4}/) || [''])[0];
  const line = (t.split('\n').find(x => /·/.test(x) && !/Open|Closes|Closed|Opens/.test(x)) || '').replace(/\s*·\s*/g, ' · ');
  const site = ext[0] || '';
  const flag = !site ? '-' : /facebook|instagram/.test(site) ? 'F' : 'S';
  return { name, site, flag, r: rt[1] || '', n: (rt[2] || '').replace(',', ''), phone, line };
}).filter(l => l.name && !seen.has(l.name) && seen.add(l.name));
const L = window.__leads, ns = L.filter(l => l.flag !== 'S');
`total ${L.length}, no site ${L.filter(l => l.flag === '-').length}, facebook only ${L.filter(l => l.flag === 'F').length}\n` +
  ns.map(l => `${l.flag} | ${l.name.slice(0, 48)} | ${l.r}/${l.n} | ${l.phone} | ${l.line.slice(0, 60)}`).join('\n');
