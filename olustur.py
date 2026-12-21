# veri/*.json + sablon.html -> hatim-dinle.html (tek dosya, dış bağımlılık yalnız ses dosyaları)
import json, os
K = os.path.dirname(os.path.abspath(__file__))
ch = json.load(open(f'{K}/veri/chapters.json'))['chapters']
juz = json.load(open(f'{K}/veri/juzs.json'))['juzs']
tm = json.load(open(f'{K}/veri/timings.json'))
KARILER = [  # (quran.com id, Türkçe ad, kısa not)
    (7, 'Mişari Raşid el-Afasi', 'akıcı'),
    (2, 'Abdulbasit Abdussamed', 'klasik'),
    (6, 'Mahmud Halil el-Husari', 'ağır, tane tane'),
    (9, 'Muhammed Sıddık el-Minşavi', 'klasik'),
    (3, 'Abdurrahman es-Sudeys', 'hızlı'),
    (97, 'Yasir ed-Devseri', 'akıcı'),
]
sureler = [[c['translated_name']['name'], c['name_arabic'], c['verses_count']] for c in sorted(ch, key=lambda c: c['id'])]
bas = {}
for j in juz:
    s, rng = sorted(j['verse_mapping'].items(), key=lambda kv: int(kv[0]))[0]
    bas[j['juz_number']] = [int(s), int(rng.split('-')[0])]
cuzler = [bas[i] for i in range(1, 31)]
kariler = []
for rid, ad, notu in KARILER:
    parcalar = []
    url = None
    for s in range(1, 115):
        af = tm[str(rid)][str(s)]
        vt = sorted(af['verse_timings'], key=lambda v: int(v['verse_key'].split(':')[1]))
        assert len(vt) == sureler[s - 1][2], (rid, s)
        st = [round(v['timestamp_from'] / 100) for v in vt]
        dur = round(max(af['duration'], vt[-1]['timestamp_to']) / 100)
        d = [st[0]] + [b - a for a, b in zip(st, st[1:])]
        assert min(d) >= 0, (rid, s)
        parcalar.append(f"{dur};" + ','.join(map(str, d)))
        u = af['audio_url'].replace('.com//', '.com/').replace('//', '/').replace('https:/', 'https://')
        if url is None:
            url = u.rsplit('/', 1)[0] + ('/{nnn}.mp3' if u.endswith('/001.mp3') else '/{n}.mp3')
        assert url.replace('{nnn}', f'{s:03d}').replace('{n}', str(s)) == u, (rid, s, u)
    boyut = [round(tm[str(rid)][str(s)]['file_size'] / 1024) for s in range(1, 115)]
    kariler.append({'id': rid, 'ad': ad, 'not': notu, 'u': url, 'b': boyut, 'z': '|'.join(parcalar)})
veri = ('const SURELER=' + json.dumps(sureler, ensure_ascii=False) + ';\n'
        'const CUZLER=' + json.dumps(cuzler) + ';\n'
        'const KARILER=' + json.dumps(kariler, ensure_ascii=False) + ';\n')
metin = [[] for _ in range(114)]
for v in json.load(open(f'{K}/veri/uthmani.json', encoding='utf-8'))['verses']:
    s, a_ = map(int, v['verse_key'].split(':'))
    metin[s - 1].append((a_, v['text_uthmani']))
metin = [[x for _, x in sorted(m)] for m in metin]
assert [len(m) for m in metin] == [x[2] for x in sureler]
open(f'{K}/metin.json', 'w', encoding='utf-8').write(json.dumps(metin, ensure_ascii=False, separators=(',', ':')))
html = open(f'{K}/sablon.html', encoding='utf-8').read().replace('/*VERI*/', veri)
open(f'{K}/index.html', 'w', encoding='utf-8').write(html)
print('yazıldı', len(html) // 1024, 'KB', [k['u'] for k in kariler])
