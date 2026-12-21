# Kâri zaman verisini (ayet başlangıçları) ve sure bilgisini quran.com API'sinden çeker.
import json, urllib.request, concurrent.futures, os, time
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'veri')
KARILER = [7, 2, 6, 3, 9, 97]
def get(url):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'hatim-dinle/1.0'})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(1 + i * 2)
    raise RuntimeError(url)
json.dump(get('https://api.qurancdn.com/api/qdc/chapters?language=tr'), open(f'{OUT}/chapters.json', 'w'))
json.dump(get('https://api.qurancdn.com/api/qdc/juzs'), open(f'{OUT}/juzs.json', 'w'))
json.dump(get('https://api.quran.com/api/v4/quran/verses/uthmani'), open(f'{OUT}/uthmani.json', 'w'), ensure_ascii=False)
def one(rc):
    rid, ch = rc
    return rc, get(f'https://api.qurancdn.com/api/qdc/audio/reciters/{rid}/audio_files?chapter={ch}&segments=true')['audio_files'][0]
jobs = [(r, c) for r in KARILER for c in range(1, 115)]
res = {}
with concurrent.futures.ThreadPoolExecutor(6) as ex:
    for (r, c), af in ex.map(one, jobs):
        af.pop('segments', None)
        for v in af.get('verse_timings') or []:
            v.pop('segments', None)
        res.setdefault(str(r), {})[str(c)] = af
json.dump(res, open(f'{OUT}/timings.json', 'w'))
print('tamam', {k: len(v) for k, v in res.items()})
