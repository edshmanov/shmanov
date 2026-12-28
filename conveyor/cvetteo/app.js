(function(){
  var P = /*__DATA__*/[];
  var RUN = /*__RUN__*/[];
  var HERO = /*__HERO__*/'';
  var CUSTOM = /*__CUSTOM__*/'';
  var T = /*__I18N__*/{};
  var BY = {}; P.forEach(function(p){ BY[p.s] = p; });
  var BEAR = BY['teddy-bear'], CANDLE = BY['cvetteo-candle-1'];
  var BUDGETS = [100, 150, 250, 400, 600, 0];
  var LOC = {en: 'en-US', ru: 'ru-RU', uk: 'uk-UA', es: 'es-US'};

  function $(id){ return document.getElementById(id); }
  function el(tag, cls, text){ var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function each(sel, fn, root){ [].forEach.call((root || document).querySelectorAll(sel), fn); }
  function store(k, v){ try { if (v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch (e) { return null; } }

  // language: ?lang=, then the last choice, then the browser
  var lang = (function(){
    var q = (location.search.match(/[?&]lang=(en|ru|uk|es)/) || [])[1], s = store('cvetteo_lang'), n = (navigator.language || '').slice(0, 2).toLowerCase();
    return q || (T[s] ? s : null) || (n === 'ru' || n === 'uk' || n === 'es' ? n : 'en');
  })();
  function t(k, v){
    var s = T[lang] && T[lang][k]; if (s == null) s = T.en[k]; if (s == null) return k;
    return v ? s.replace(/\{(\w+)\}/g, function(m, a){ return v[a] != null ? v[a] : m; }) : s;
  }

  function img(p, w, h){ var d = p.i.lastIndexOf('.'); return 'https://static.wixstatic.com/media/f8f9be_' + p.i.slice(0, d) + '~mv2' + p.i.slice(d) + '/v1/fill/w_' + w + ',h_' + h + ',al_c,q_85,enc_auto/cvetteo.jpg'; }
  function money(n){ return '$' + Number(n).toLocaleString('en-US', {maximumFractionDigits: 2}); }
  function minPrice(p){ return p.v ? p.v[0][1] : p.p; }
  function priceText(p){ return p.o ? t('soldout') : (p.v ? t('from', {x: money(p.v[0][1])}) : money(p.p)); }
  function sizeLabel(raw){ var m = String(raw).match(/^(\d+) stems$/); return m ? t('stems', {n: m[1]}) : t('sz_' + String(raw).toLowerCase()); }
  function ymd(d){ return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function today(){ return ymd(new Date()); }
  function plusDays(n){ var d = new Date(); d.setDate(d.getDate() + n); return ymd(d); }
  function niceDate(s){ var m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})$/); if (!m) return s; return new Date(+m[1], +m[2] - 1, +m[3]).toLocaleDateString(LOC[lang], {weekday: 'short', month: 'short', day: 'numeric'}); }
  function digits(v){ var d = String(v || '').replace(/\D/g, ''); return d.length === 11 && d.charAt(0) === '1' ? d.slice(1) : d; }
  function photo(p, w, h, lazy){ var im = el('img'); im.src = img(p, w, h); im.alt = t('alt', {n: p.n}); im.width = w; im.height = h; if (lazy) im.loading = 'lazy'; return im; }

  function paintStatic(){
    document.documentElement.lang = lang;
    each('[data-t]', function(e){ e.textContent = t(e.getAttribute('data-t')); });
    each('[data-t-ph]', function(e){ e.placeholder = t(e.getAttribute('data-t-ph')); });
    each('[data-t-aria]', function(e){ e.setAttribute('aria-label', t(e.getAttribute('data-t-aria'))); });
    $('langSel').value = lang;
  }

  // hero photo (dark design) and the custom-order photo
  function paintHero(){
    var hp = BY[HERO];
    if ($('heroImg')){
      $('heroImg').src = img(hp, 1100, 1375); $('heroImg').alt = t('alt', {n: hp.n});
      var pl = $('heroPlaque'); pl.href = '#b=' + hp.s; pl.textContent = ''; pl.appendChild(el('b', '', hp.n)); pl.appendChild(document.createTextNode(priceText(hp)));
    }
    if ($('customImg')){ $('customImg').src = img(BY[CUSTOM], 800, 1000); $('customImg').alt = t('alt', {n: BY[CUSTOM].n}); }
  }

  function renderRun(){
    var r = $('runway'); r.textContent = '';
    RUN.forEach(function(s){
      var p = BY[s]; if (!p) return;
      var a = el('a', 'piece'); a.href = '#b=' + p.s;
      var f = el('figure'); f.appendChild(photo(p, 680, 907, true)); a.appendChild(f);
      a.appendChild(el('div', 'plinth')); a.appendChild(el('div', 'plinth'));
      a.appendChild(el('h3', '', p.n)); a.appendChild(el('p', '', priceText(p)));
      r.appendChild(a);
    });
  }
  if ($('runPrev')){
    $('runPrev').addEventListener('click', function(){ $('runway').scrollBy({left: -320, behavior: 'smooth'}); });
    $('runNext').addEventListener('click', function(){ $('runway').scrollBy({left: 320, behavior: 'smooth'}); });
  }

  // finder: the day and the budget, then a few bouquets that fit
  var fWhen = 'today', fBudget = 250, dateTouched = false;
  function wantDate(){ return fWhen === 'tomorrow' ? plusDays(1) : (fWhen === 'pick' && $('fDate').value >= today() ? $('fDate').value : today()); }
  function finderList(){
    return P.filter(function(p){ return !p.o && p.c.indexOf('gifts') < 0 && (!fBudget || minPrice(p) <= fBudget); })
            .sort(function(a, b){ return minPrice(b) - minPrice(a); });
  }
  function renderFinder(){
    each('#fWhen button', function(b){ b.setAttribute('aria-pressed', b.dataset.w === fWhen ? 'true' : 'false'); });
    $('fDate').hidden = fWhen !== 'pick'; $('fDate').min = today();
    var fb = $('fBudget'); fb.textContent = '';
    BUDGETS.forEach(function(x){
      var b = el('button', 'chip', x ? t('upto', {x: money(x)}) : t('nolimit')); b.type = 'button'; b.dataset.b = x;
      b.setAttribute('aria-pressed', x === fBudget ? 'true' : 'false'); fb.appendChild(b);
    });
    var list = finderList(), out = $('fOut'), n = +(out.dataset.n || 4); out.textContent = '';
    list.slice(0, n).forEach(function(p){
      var a = el('a', 'pick'); a.href = '#b=' + p.s; a.appendChild(photo(p, 560, 747, false));
      a.appendChild(el('h3', '', p.n)); a.appendChild(el('p', '', priceText(p))); out.appendChild(a);
    });
    $('fNone').hidden = list.length > 0;
    $('fAll').hidden = !list.length;
    $('fAll').textContent = fBudget ? t('find_all', {n: list.length, x: money(fBudget)}) : t('find_all_nl');
  }
  $('fWhen').addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return; fWhen = b.dataset.w; dateTouched = false; renderFinder();
    if (fWhen === 'pick'){ if (!$('fDate').value) $('fDate').value = plusDays(2); $('fDate').focus(); }
  });
  $('fDate').addEventListener('change', function(){ dateTouched = false; });
  $('fBudget').addEventListener('click', function(e){ var b = e.target.closest('button'); if (!b) return; fBudget = +b.dataset.b; renderFinder(); });
  $('fAll').addEventListener('click', function(){
    cap = fBudget; filter = 'all'; shown = STEP; $('sort').value = 'hi'; renderChips(); renderGrid();
    $('shop').scrollIntoView();
  });

  // shop
  var FILTERS = [
    ['all', function(){ return true; }],
    ['u150', function(p){ return minPrice(p) < 150; }],
    ['150', function(p){ return minPrice(p) >= 150 && minPrice(p) < 300; }],
    ['300', function(p){ return minPrice(p) >= 300 && minPrice(p) < 500; }],
    ['500', function(p){ return minPrice(p) >= 500; }],
    ['roses', function(p){ return p.c.indexOf('roses') > -1; }],
    ['tulips', function(p){ return p.c.indexOf('tulips') > -1; }],
    ['baskets', function(p){ return p.c.indexOf('baskets') > -1; }],
    ['winter', function(p){ return p.c.indexOf('winter') > -1; }],
    ['gifts', function(p){ return p.c.indexOf('gifts') > -1; }]
  ];
  var filter = 'all', cap = 0, shown = 12, STEP = 12;
  function renderChips(){
    var c = $('chips'); c.textContent = '';
    if (cap){ var x = el('button', 'chip cap', t('cap_x', {x: money(cap)})); x.type = 'button'; x.dataset.cap = '1'; x.setAttribute('aria-pressed', 'true'); c.appendChild(x); }
    FILTERS.forEach(function(f){
      var b = el('button', 'chip', t('f_' + f[0])); b.type = 'button'; b.dataset.f = f[0];
      b.setAttribute('aria-pressed', f[0] === filter ? 'true' : 'false'); c.appendChild(b);
    });
  }
  $('chips').addEventListener('click', function(e){
    var b = e.target.closest('.chip'); if (!b) return;
    if (b.dataset.cap) cap = 0; else filter = b.dataset.f;
    shown = STEP; renderChips(); renderGrid();
  });
  $('sort').addEventListener('change', renderGrid);
  $('moreBtn').addEventListener('click', function(){ shown += STEP; renderGrid(); });
  function renderGrid(){
    var fn = FILTERS.filter(function(f){ return f[0] === filter; })[0][1];
    var list = P.filter(fn), s = $('sort').value;
    if (cap) list = list.filter(function(p){ return !p.o && p.c.indexOf('gifts') < 0 && minPrice(p) <= cap; });
    if (s === 'lo') list = list.slice().sort(function(a, b){ return minPrice(a) - minPrice(b); });
    if (s === 'hi') list = list.slice().sort(function(a, b){ return minPrice(b) - minPrice(a); });
    if (s !== 'f') list = list.filter(function(p){ return !p.o; }).concat(list.filter(function(p){ return p.o; }));
    var g = $('grid'); g.textContent = '';
    list.slice(0, shown).forEach(function(p){
      var a = el('a', 'card' + (p.o ? ' out' : '')); a.href = '#b=' + p.s;
      var im = photo(p, 480, 640, true);
      im.srcset = img(p, 480, 640) + ' 480w, ' + img(p, 720, 960) + ' 720w'; im.sizes = '(min-width:1000px) 280px, (min-width:720px) 31vw, 46vw';
      a.appendChild(im); if (p.o) a.appendChild(el('span', 'tag', t('soldout')));
      a.appendChild(el('h3', '', p.n)); a.appendChild(el('p', '', priceText(p)));
      g.appendChild(a);
    });
    $('shopCount').textContent = t('count', {n: list.length});
    $('moreBtn').parentNode.hidden = shown >= list.length;
  }

  // bag (kept in this browser only)
  var bag = [];
  try { bag = JSON.parse(store('cvetteo_bag2') || '[]') || []; } catch (e) { bag = []; }
  bag = bag.filter(function(b){ return b && BY[b.s]; });
  function saveBag(){ store('cvetteo_bag2', JSON.stringify(bag)); }
  function addLabel(a){ return a.k === 'bear' ? t('bear') + ', ' + sizeLabel(BEAR.v[a.i][0]).toLowerCase() : t('candle'); }
  function renderBag(){
    each('.bag-n', function(e){ e.textContent = bag.length; });
    var l = $('bagList'); l.textContent = '';
    if (!bag.length){ l.appendChild(el('p', 'empty', t('bag_empty'))); $('bagFoot').hidden = true; return; }
    $('bagFoot').hidden = false;
    var sum = 0;
    bag.forEach(function(b, i){
      var p = BY[b.s]; sum += b.price;
      var row = el('div', 'bag-item'); var im = el('img'); im.src = img(p, 160, 213); im.alt = '';
      var mid = el('div'); mid.appendChild(el('h3', '', p.n + (b.size ? ', ' + sizeLabel(b.size).toLowerCase() : '')));
      (b.adds || []).forEach(function(a){ mid.appendChild(el('p', '', '+ ' + addLabel(a))); });
      mid.appendChild(el('p', '', t(b.m === 'pickup' ? 'b_pick' : 'b_deliv', {d: niceDate(b.date)}) + (b.rec ? t('b_for', {n: b.rec}) : '')));
      if (b.card) mid.appendChild(el('p', '', '“' + b.card + '”'));
      var rm = el('button', '', t('remove')); rm.type = 'button'; rm.dataset.i = i; mid.appendChild(rm);
      row.appendChild(im); row.appendChild(mid); row.appendChild(el('div', '', money(b.price)));
      l.appendChild(row);
    });
    $('bagSum').textContent = money(Math.round(sum * 100) / 100);
  }
  $('bagList').addEventListener('click', function(e){
    var b = e.target.closest('button[data-i]'); if (!b) return;
    bag.splice(+b.dataset.i, 1); saveBag(); renderBag(); $('payNote').hidden = true;
  });
  var lastFocus = null;
  function openBag(){ lastFocus = document.activeElement; $('payNote').hidden = true; renderBag(); $('scrim').hidden = false; $('bag').hidden = false; $('bagTitle').focus(); }
  function closeBag(){ $('scrim').hidden = true; $('bag').hidden = true; if (lastFocus && lastFocus.focus) lastFocus.focus(); }
  $('bagBtn').addEventListener('click', openBag); $('bagBtn2').addEventListener('click', openBag);
  $('bagClose').addEventListener('click', closeBag); $('scrim').addEventListener('click', closeBag);
  $('payBtn').addEventListener('click', function(){ $('payNote').hidden = false; });

  // product view, driven by the address (#b=slug) so links and the back button work
  var cur = null, method = 'delivery', size = null, adds = {bear: -1, bearPick: 0, candle: false}, scrollY0 = 0;
  function canAdd(p){ return p.c.indexOf('gifts') < 0; }
  function addsTotal(){ return (adds.bear > -1 ? BEAR.v[adds.bear][1] : 0) + (adds.candle ? CANDLE.p : 0); }
  function curPrice(){ return Math.round(((cur.v ? cur.v[size][1] : cur.p) + (canAdd(cur) ? addsTotal() : 0)) * 100) / 100; }
  function setMethod(m){
    method = m;
    each('#pMethod button', function(b){ b.setAttribute('aria-pressed', b.dataset.m === m ? 'true' : 'false'); });
    $('pDateLabel').textContent = t(m === 'pickup' ? 'p_pdate' : 'p_ddate');
    $('pRecSec').hidden = m === 'pickup';
  }
  function setAdd(){
    $('pAdd').textContent = cur.o ? t('soldout') : t('p_addbag', {x: money(curPrice())}); $('pAdd').disabled = !!cur.o;
    $('pPrice').textContent = cur.o ? t('soldout') : money(cur.v ? cur.v[size][1] : cur.p);
  }
  function paintAdds(){
    var box = $('pAdds'); box.textContent = '';
    $('pAddSec').hidden = !canAdd(cur) || !!cur.o; if ($('pAddSec').hidden) return;
    // teddy bear, with a size
    var r1 = el('div', 'addrow' + (adds.bear > -1 ? ' on' : '')); var i1 = el('img'); i1.src = img(BEAR, 200, 267); i1.alt = ''; i1.loading = 'lazy';
    var m1 = el('div', 'addinfo'); m1.appendChild(el('b', '', t('bear')));
    var sel = el('select'); sel.id = 'bearSize'; sel.setAttribute('aria-label', t('bear_size'));
    BEAR.v.forEach(function(v, i){ var o = el('option', '', sizeLabel(v[0]) + ' · ' + money(v[1])); o.value = i; sel.appendChild(o); });
    sel.value = adds.bearPick; m1.appendChild(sel);
    var b1 = el('button', 'addbtn', t(adds.bear > -1 ? 'added' : 'add')); b1.type = 'button'; b1.dataset.k = 'bear'; b1.setAttribute('aria-pressed', adds.bear > -1 ? 'true' : 'false');
    r1.appendChild(i1); r1.appendChild(m1); r1.appendChild(b1); box.appendChild(r1);
    // candle
    var r2 = el('div', 'addrow' + (adds.candle ? ' on' : '')); var i2 = el('img'); i2.src = img(CANDLE, 200, 267); i2.alt = ''; i2.loading = 'lazy';
    var m2 = el('div', 'addinfo'); m2.appendChild(el('b', '', t('candle'))); m2.appendChild(el('span', '', money(CANDLE.p)));
    var b2 = el('button', 'addbtn', t(adds.candle ? 'added' : 'add')); b2.type = 'button'; b2.dataset.k = 'candle'; b2.setAttribute('aria-pressed', adds.candle ? 'true' : 'false');
    r2.appendChild(i2); r2.appendChild(m2); r2.appendChild(b2); box.appendChild(r2);
  }
  $('pAdds').addEventListener('click', function(e){
    var b = e.target.closest('.addbtn'); if (!b) return;
    if (b.dataset.k === 'bear') adds.bear = adds.bear > -1 ? -1 : adds.bearPick; else adds.candle = !adds.candle;
    paintAdds(); setAdd();
    var again = $('pAdds').querySelector('.addbtn[data-k="' + b.dataset.k + '"]'); if (again) again.focus();
  });
  $('pAdds').addEventListener('change', function(e){
    if (e.target.id !== 'bearSize') return; adds.bearPick = +e.target.value; if (adds.bear > -1) adds.bear = adds.bearPick; setAdd();
  });
  function paintProduct(){
    $('pImg').src = img(cur, 1100, 1467); $('pImg').alt = t('alt', {n: cur.n});
    $('pName').textContent = cur.n;
    $('pSizeSec').hidden = !cur.v; $('pSizes').textContent = '';
    if (cur.v) cur.v.forEach(function(v, i){
      var b = el('button', '', sizeLabel(v[0])); b.type = 'button'; b.dataset.i = i; b.setAttribute('aria-pressed', i === size ? 'true' : 'false');
      b.appendChild(el('small', '', money(v[1]))); $('pSizes').appendChild(b);
    });
    paintAdds(); setMethod(method); setAdd();
  }
  function openProduct(p){
    var wasOpen = !$('sheet').hidden;
    cur = p; size = p.v ? 0 : null; adds = {bear: -1, bearPick: 0, candle: false};
    $('pDate').min = today(); if (!dateTouched || !$('pDate').value || $('pDate').value < today()) $('pDate').value = wantDate();
    $('pErr').hidden = true; paintProduct();
    if (!wasOpen){ scrollY0 = window.scrollY; $('sheet').hidden = false; document.body.style.overflow = 'hidden'; }
    $('sheet').scrollTop = 0; $('pName').focus({preventScroll: true});
    document.title = p.n + ' | Cvetteo';
  }
  function closeProduct(){
    if ($('sheet').hidden) return;
    $('sheet').hidden = true; document.body.style.overflow = ''; if (scrollY0 > 0) window.scrollTo({top: scrollY0, behavior: 'instant'}); cur = null;
    document.title = 'Cvetteo | Luxury flowers, Naperville';
  }
  function route(){
    var m = location.hash.match(/^#b=([\w-]+)/);
    if (m && BY[m[1]]) openProduct(BY[m[1]]); else closeProduct();
  }
  window.addEventListener('hashchange', route);
  $('pBack').addEventListener('click', function(){ location.hash = '#shop'; });
  $('pDate').addEventListener('change', function(){ dateTouched = true; });
  $('pMethod').addEventListener('click', function(e){ var b = e.target.closest('button'); if (b) setMethod(b.dataset.m); });
  $('pSizes').addEventListener('click', function(e){
    var b = e.target.closest('button'); if (!b) return; size = +b.dataset.i;
    each('#pSizes button', function(x){ x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); }); setAdd();
  });
  $('pCard').addEventListener('input', function(){ $('pCardN').textContent = this.value.length; });
  $('pForm').addEventListener('submit', function(e){
    e.preventDefault(); if (!cur || cur.o) return;
    var err = $('pErr'); err.hidden = true;
    function fail(k, f){ err.textContent = t(k); err.hidden = false; f.focus(); }
    if (!$('pDate').value || $('pDate').value < today()) return fail('e_date', $('pDate'));
    if (method === 'delivery'){
      if (!$('pRec').value.trim()) return fail('e_rec', $('pRec'));
      if (digits($('pRecPhone').value).length !== 10) return fail('e_recph', $('pRecPhone'));
      if ($('pAddr').value.trim().length < 8) return fail('e_addr', $('pAddr'));
    }
    var list = []; if (canAdd(cur)){ if (adds.bear > -1) list.push({k: 'bear', i: adds.bear}); if (adds.candle) list.push({k: 'candle'}); }
    bag.push({s: cur.s, size: cur.v ? cur.v[size][0] : '', price: curPrice(), adds: list, m: method, date: $('pDate').value,
              rec: method === 'delivery' ? $('pRec').value.trim() : '', card: $('pCard').value.trim()});
    saveBag(); renderBag(); openBag();
  });
  document.addEventListener('keydown', function(e){
    if (e.key !== 'Escape') return;
    if (!$('bag').hidden) closeBag(); else if (!$('sheet').hidden) location.hash = '#shop';
  });

  // flower dates (preview only: nothing leaves the page)
  $('dateForm').addEventListener('submit', function(e){
    e.preventDefault();
    var err = $('dErr'), ok = $('dOk'); err.hidden = true; ok.hidden = true;
    function fail(k, f){ err.textContent = t(k); err.hidden = false; f.focus(); }
    if (!$('dName').value.trim()) return fail('d_e_name', $('dName'));
    if (digits($('dPhone').value).length !== 10) return fail('d_e_phone', $('dPhone'));
    if (!$('dDate').value) return fail('d_e_date', $('dDate'));
    ok.textContent = t('d_ok', {name: $('dName').value.trim().split(' ')[0],
      when: $('dOcc').value === 'monthly' ? t('d_monthly', {d: +$('dDate').value.slice(8)}) : niceDate($('dDate').value)});
    ok.hidden = false;
  });

  // subscription (preview only: nothing leaves the page)
  var SUBS = [100, 150, 250], SUB_OFF = 10, subSize = 150, subFreq = 'month';
  function subPrice(){ return money(subSize * (100 - SUB_OFF) / 100); }
  function renderSub(){
    var s = $('subSize'), f = $('subFreq'); s.textContent = ''; f.textContent = '';
    SUBS.forEach(function(x){ var b = el('button', 'chip', money(x)); b.type = 'button'; b.dataset.s = x; b.setAttribute('aria-pressed', x === subSize ? 'true' : 'false'); s.appendChild(b); });
    [['month', 'sub_month'], ['2w', 'sub_2w']].forEach(function(o){ var b = el('button', 'chip', t(o[1])); b.type = 'button'; b.dataset.f = o[0]; b.setAttribute('aria-pressed', o[0] === subFreq ? 'true' : 'false'); f.appendChild(b); });
    $('subPrice').textContent = t('sub_price', {x: subPrice(), y: money(subSize)});
    $('subOk').hidden = true;
  }
  $('subSize').addEventListener('click', function(e){ var b = e.target.closest('button'); if (!b) return; subSize = +b.dataset.s; renderSub(); });
  $('subFreq').addEventListener('click', function(e){ var b = e.target.closest('button'); if (!b) return; subFreq = b.dataset.f; renderSub(); });
  $('subBtn').addEventListener('click', function(){
    var ok = $('subOk'); ok.textContent = t('sub_ok', {x: subPrice(), f: t(subFreq === 'month' ? 'sub_month' : 'sub_2w').toLowerCase()}); ok.hidden = false;
  });

  function paintAll(){
    paintStatic(); paintHero(); renderRun(); renderFinder(); renderChips(); renderGrid(); renderSub(); renderBag();
    if (cur) paintProduct();
    $('dOk').hidden = true; $('dErr').hidden = true; $('pErr').hidden = true;
  }
  $('langSel').addEventListener('change', function(){ lang = this.value; store('cvetteo_lang', lang); paintAll(); });

  paintAll();
  route();
})();
