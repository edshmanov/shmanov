import json, re, pathlib
ROOT = pathlib.Path(__file__).parent
NAMES = {  # tidy titles: no quotes or emoji, consistent capitals
 '50-st-tulips':'50 Tulips','fresh-tulips-50-stems':'Fresh Tulips, 50 Stems','christmas-time':'Christmas Time','autumn-bouquet':'Autumn Bouquet',
 'autumn':'Autumn Basket','teddy-bear':'Teddy Bear','red-roses-in-our-exclusive-signature-design':'Red Roses, Signature Design',
 '100-red-roses-in-a-basket':'100 Red Roses in a Basket','daisies-in-a-basket':'Daisies in a Basket','hello-kitty':'Hello Kitty',
}
SMALL = {'in','a','of','and','with','en','the'}
def title(n):
    n = re.sub(r'[“”"«»]', '', n); n = re.sub(r'[^\w\s\'.,/-]', '', n).strip(); n = re.sub(r'\s+', ' ', n)
    w = n.split(' ')
    return ' '.join(x if (i and x.lower() in SMALL) else (x[:1].upper()+x[1:]) for i, x in enumerate(w))
COLL = {
 'roses': '100-sweet-pink-roses 100-pink-and-red-roses 100-white-and-red-roses 100-red-roses 100-red-roses-in-a-basket 50-garden-roses garden-roses red-roses-in-our-exclusive-signature-design white-roses red-roses',
 'tulips': '50-st-tulips 100-double-tulips 50-double-tulips fresh-tulips-50-stems',
 'baskets': 'basket-with-hydrangea-1 basket-with-hydrangea autumn daisies-in-a-basket 100-red-roses-in-a-basket xxxl-basket',
 'winter': 'winter snow the-grinch christmas-time evergreen-forest',
 'gifts': 'teddy-bear cvetteo-candle-1',
}
ROSES8 = [['12 stems',65],['24 stems',120],['25 stems',125],['30 stems',150],['35 stems',175],['50 stems',250],['70 stems',350],['100 stems',500]]
VAR = {'garden-roses':[['25 stems',150],['50 stems',250]], 'red-roses-in-our-exclusive-signature-design':[['25 stems',145],['50 stems',270]],
       'teddy-bear':[['Small',55],['Medium',90],['Large',155]], 'white-roses':ROSES8, 'red-roses':ROSES8}
P = []
for line in (ROOT/'data/products.txt').read_text().splitlines():
    slug, name, price, im = line.split('|')
    d = {'s': slug, 'n': NAMES.get(slug) or title(name), 'i': im, 'c': [k for k, v in COLL.items() if slug in v.split()]}
    if 'OOS' in price: d['o'] = 1; d['p'] = 0
    elif slug in VAR: d['v'] = VAR[slug]
    else: d['p'] = float(price.replace('$','').replace(',','')) if '.' in price else int(price.replace('$','').replace(',',''))
    P.append(d)
P.sort(key=lambda d: (1 if d.get('o') else 0, 1 if ('winter' in d['c'] or 'gifts' in d['c']) else 0))  # stable: seasonal and gifts after the bouquets, sold out last
RUN = ['la-vie-en-rose','florence','100-red-roses','passion-bloom','luxe','xxxl-basket','majesty','imperial']
t = (ROOT/'template.html').read_text()
for k, v in {'/*__DATA__*/[]': json.dumps(P, ensure_ascii=False, separators=(',',':')), '/*__RUN__*/[]': json.dumps(RUN),
             "/*__HERO__*/''": json.dumps('paris'), "/*__CUSTOM__*/''": json.dumps('almost-yours')}.items():
    assert k in t, k; t = t.replace(k, v)
out = ROOT.parent.parent/'demo'/'cvetteo'; out.mkdir(parents=True, exist_ok=True)
(out/'index.html').write_text(t)
print(len(P), 'products,', len(t)//1024, 'KB'); print([p['n'] for p in P][:81])
