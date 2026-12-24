"""Fetch official Vietlott draw pages. Fail closed if the layout changes."""
import datetime as dt
import json
import os
import re
from pathlib import Path
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://vietlott.vn'
GAMES = {
    'mega645': {'listing': '/vi/trung-thuong/ket-qua-trung-thuong/thong-bao-ket-qua-645', 'detail': '/en/trung-thuong/ket-qua-trung-thuong/645', 'max': 45},
    'power655': {'listing': '/vi/trung-thuong/ket-qua-trung-thuong/thong-bao-ket-qua-655', 'detail': '/en/trung-thuong/ket-qua-trung-thuong/655', 'max': 55},
}
S = requests.Session()
S.headers.update({'User-Agent': 'VietlottAnalytics/1.0 (personal statistical viewer; contact repository owner)'})

def get(url):
    r = S.get(url, timeout=25)
    r.raise_for_status()
    return BeautifulSoup(r.text, 'html.parser')

def draw_ids(soup, kind):
    # Extract IDs only from links explicitly pointing to this game's detail endpoint.
    pattern = re.compile(r'(?:\?|&)id=(\d{3,7})(?:&|$)', re.I)
    found = set()
    for a in soup.select('a[href]'):
        href = a.get('href', '')
        if kind == 'mega645' and ('645' not in href and 'mega' not in href.lower()):
            continue
        if kind == 'power655' and ('655' not in href and 'power' not in href.lower()):
            continue
        m = pattern.search(href)
        if m:
            found.add(int(m.group(1)))
    return sorted(found, reverse=True)

def parse_detail(soup, game, draw_id):
    # Vietlott's English draw page has labelled date and six adjacent two-digit result numbers.
    text = soup.get_text(' ', strip=True)
    date_match = re.search(r'(?:Date|Ngày quay(?: thưởng)?)\s*[:#]?\s*(\d{2}/\d{2}/\d{4})', text, re.I)
    if not date_match:
        raise ValueError('Cannot identify draw date')
    date = dt.datetime.strptime(date_match.group(1), '%d/%m/%Y').date()
    if date > dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date():
        raise ValueError('Future date')
    # The result is represented as six 2-digit values without separators on some official pages.
    # Only accept a candidate immediately before the official result explanation.
    patterns = [r'(\d{12})\s*\|\s*\d{2}\s*["“]?(?:Entry numbers|Các con số)',
                r'(\d{12})\s*["“]?(?:Entry numbers|Các con số)']
    numbers = None
    for pattern in patterns:
        m = re.search(pattern, text, re.I)
        if m:
            candidate = [int(m.group(1)[i:i+2]) for i in range(0, 12, 2)]
            if len(set(candidate)) == 6 and all(1 <= n <= game['max'] for n in candidate):
                numbers = sorted(candidate)
                break
    if numbers is None:
        raise ValueError('Cannot confidently extract six winning numbers')
    return {'id': str(draw_id).zfill(5), 'date': date.isoformat(), 'numbers': numbers}

def update(kind, game):
    path = ROOT / 'data' / (kind + '.json')
    existing = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {'game': kind, 'draws': []}
    by_id = {x['id']: x for x in existing.get('draws', [])}
    listing = get(urljoin(BASE, game['listing']))
    ids = draw_ids(listing, kind)
    if not ids:
        raise RuntimeError(f'{kind}: official listing did not expose usable detail links; no data overwritten')
    errors = []
    for draw_id in ids[:120]:
        key = str(draw_id).zfill(5)
        if key in by_id:
            continue
        try:
            soup = get(urljoin(BASE, game['detail']) + '?id=' + str(draw_id).zfill(5))
            by_id[key] = parse_detail(soup, game, draw_id)
        except (requests.RequestException, ValueError) as exc:
            errors.append(f'{draw_id}: {exc}')
    if not by_id:
        raise RuntimeError(f'{kind}: no verified draws. Examples: {errors[:3]}')
    cutoff = dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).date() - dt.timedelta(days=90)
    draws = sorted((x for x in by_id.values() if dt.date.fromisoformat(x['date']) >= cutoff), key=lambda x: (x['date'], x['id']), reverse=True)
    if not draws:
        raise RuntimeError(f'{kind}: no verified draws within 90 days')
    path.write_text(json.dumps({'game': kind, 'updated_at': dt.datetime.now(dt.timezone.utc).isoformat(), 'draws': draws}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(kind, 'verified:', len(draws), 'new parse errors:', len(errors))

if __name__ == '__main__':
    failed = []
    for kind, game in GAMES.items():
        try:
            update(kind, game)
        except Exception as exc:
            print('ERROR', kind, str(exc))
            failed.append(kind)
    if failed:
        raise SystemExit('Failed games: ' + ', '.join(failed))
