"""Re-download the public nuclear-test source pages into data/raw/nuclear/ (they are not redistributed in the release).
python3 -I src/fetch_nuclear_sources.py
Wikipedia pages change: the build may differ slightly from ours. The SHA-256 of the copies we used (2026-12-13) are in
data/SHA256SUMS_ALL.txt; data/nuclear_tests_1949_1957.csv and data/raw/nuclear/_parsed_debug.csv are the outputs."""
import os, time, urllib.error, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'raw', 'nuclear')
UA = {'User-Agent': 'open-science-reanalysis/1.0 (research script)'}
DOE_URL = 'https://www.osti.gov/servlets/purl/1351809'


def get(url, tries=6):
    for k in range(tries):   # polite: pause between requests, back off on HTTP 429
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as f:
                data = f.read()
            time.sleep(2)
            return data
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == tries - 1: raise
            time.sleep(30 * (k + 1))


def main():
    os.makedirs(os.path.join(OUT, 'doe'), exist_ok=True)
    for line in list(open(os.path.join(ROOT, 'data', 'nuclear_source_pages.tsv')))[1:]:
        fn, title = line.rstrip('\n').split('\t')[:2]
        q = urllib.parse.urlencode(dict(action='parse', page=title, prop='wikitext', redirects=1, format='json'))
        data = get('https://en.wikipedia.org/w/api.php?' + q)
        open(os.path.join(OUT, fn), 'wb').write(data)
        print('ok', fn, len(data))
    open(os.path.join(OUT, 'doe', 'DOE_NV-209_Rev16.pdf'), 'wb').write(get(DOE_URL))
    print('ok DOE_NV-209_Rev16.pdf (the build extracts its text with pypdf)')


if __name__ == '__main__':
    main()
