"""Import the open Vietlott Data NDJSON snapshots (MIT licensed).
No attempt to bypass Vietlott or Minh Ngoc access controls.
"""
import datetime as dt
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'mega645': ('power645.jsonl', 45, 6),
    'power655': ('power655.jsonl', 55, 7),
}
BASE = 'https://raw.githubusercontent.com/vietvudanh/vietlott-data/main/data/'
TODAY = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date()
CUTOFF = TODAY - dt.timedelta(days=90)

def load(game, filename, maximum, length):
    request = Request(BASE + filename, headers={'User-Agent': 'VietlottAnalytics/1.1'})
    with urlopen(request, timeout=40) as response:
        raw = response.read(5_000_001)
    if len(raw) > 5_000_000:
        raise ValueError('Dataset exceeds size limit')
    draws = {}
    for line in raw.decode('utf-8-sig').splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        date = dt.date.fromisoformat(record['date'])
        if not CUTOFF <= date <= TODAY:
            continue
        numbers = record['result']
        if not isinstance(numbers, list) or len(numbers) != length or any(type(n) is not int or n < 1 or n > maximum for n in numbers) or len(set(numbers)) != length:
            raise ValueError('Invalid numbers on draw ' + str(record.get('id')))
        draw_id = str(record['id']).zfill(5)
        main = sorted(numbers[:6])
        item = {'id': draw_id, 'date': date.isoformat(), 'numbers': main}
        if length == 7:
            item['bonus'] = numbers[6]
        if draw_id in draws and draws[draw_id] != item:
            raise ValueError('Conflicting draw ID ' + draw_id)
        draws[draw_id] = item
    if not draws:
        raise ValueError('No draws in the last 90 days')
    result = sorted(draws.values(), key=lambda x: (x['date'], x['id']), reverse=True)
    # Detect stale data rather than pretending today's results are present.
    latest = dt.date.fromisoformat(result[0]['date'])
    if (TODAY - latest).days > 8:
        raise ValueError(f'Dataset too old: latest draw {latest}')
    target = ROOT / 'data' / f'{game}.json'
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {'game': game, 'updated_at': dt.datetime.now(dt.timezone.utc).isoformat(),
               'latest_draw': latest.isoformat(), 'source': BASE + filename,
               'source_name': 'vietvudanh/vietlott-data (MIT)', 'draws': result}
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(game, 'draws:', len(result), 'latest:', latest)

if __name__ == '__main__':
    errors = []
    for name, (filename, maximum, length) in SOURCES.items():
        try:
            load(name, filename, maximum, length)
        except Exception as e:
            errors.append(f'{name}: {e}')
    if errors:
        raise SystemExit('Update incomplete: ' + '; '.join(errors))

