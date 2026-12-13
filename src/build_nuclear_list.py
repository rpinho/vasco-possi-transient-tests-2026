#!/usr/bin/env python3
"""Build a list of nuclear tests 1949-11-01 .. 1957-12-31 (USA, USSR, UK).

Source: English Wikipedia per-series pages (wikitext via the MediaWiki API),
saved under data/raw/nuclear/*.json. Those tables give the date/time in UT
(compiled from Yang/North/Romney CMR database, DOE/NV-209, RFNC-VNIIEF 1996,
Johnston's archive). Run with:  python3 -I src/build_nuclear_list.py
"""
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw" / "nuclear"
OUT = ROOT / "data" / "nuclear_tests_1949_1957.csv"

START, END = dt.date(1949, 11, 1), dt.date(1957, 12, 31)

# file stem -> (country, operation name, wikipedia title)
PAGES = [
    ("Operation_Ranger", "USA", "Ranger"),
    ("Operation_Greenhouse", "USA", "Greenhouse"),
    ("Operation_Buster%E2%80%93Jangle", "USA", "Buster-Jangle"),
    ("Operation_Tumbler%E2%80%93Snapper", "USA", "Tumbler-Snapper"),
    ("Operation_Ivy", "USA", "Ivy"),
    ("Operation_Upshot%E2%80%93Knothole", "USA", "Upshot-Knothole"),
    ("Operation_Castle", "USA", "Castle"),
    ("Operation_Teapot", "USA", "Teapot"),
    ("Operation_Wigwam", "USA", "Wigwam"),
    ("Project_56_nuclear_test", "USA", "Project 56"),
    ("Operation_Redwing", "USA", "Redwing"),
    ("Project_57", "USA", "Project 57"),
    ("Operation_Plumbbob", "USA", "Plumbbob"),
    ("Project_58", "USA", "Project 58/58A"),
    ("Operation_Hardtack_I", "USA", "Hardtack I"),  # all 1958 -> filtered out
    ("1949-51_Soviet_nuclear_tests", "USSR", "1949-51 Soviet tests"),
    ("1953_Soviet_nuclear_tests", "USSR", "1953 Soviet tests"),
    ("1954_Soviet_nuclear_tests", "USSR", "1954 Soviet tests"),
    ("1955_Soviet_nuclear_tests", "USSR", "1955 Soviet tests"),
    ("1956_Soviet_nuclear_tests", "USSR", "1956 Soviet tests"),
    ("1957_Soviet_nuclear_tests", "USSR", "1957 Soviet tests"),
    ("Operation_Hurricane", "UK", "Hurricane"),
    ("Operation_Totem", "UK", "Totem"),
    ("Operation_Mosaic", "UK", "Mosaic"),
    ("Operation_Buffalo_1956", "UK", None),  # page covers Buffalo + Antler
    ("Operation_Grapple", "UK", None),       # Grapple / Grapple X / Y / Z
]

# UK operations where one page holds several series: pick by date
def uk_operation(stem, date):
    if stem == "Operation_Buffalo_1956":
        return "Buffalo" if date.year == 1956 else "Antler"
    if stem == "Operation_Grapple":
        if date < dt.date(1957, 7, 1):
            return "Grapple"
        if date < dt.date(1958, 1, 1):
            return "Grapple X"
        return "Grapple Y/Z"
    raise KeyError(stem)


def strip_markup(s):
    s = re.sub(r"<ref[^>]*/>", "", s)
    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\{\{sort\|[^|}]*\|([^}]*)\}\}", r"\1", s, flags=re.I)
    s = re.sub(r"\{\{anchor\|[^}]*\}\}", "", s)
    s = re.sub(r"\{\{visible anchor\|([^}|]*)[^}]*\}\}", r"\1", s)
    s = re.sub(r"\{\{convert\|([^|}]*)\|([^|}]*)[^}]*\}\}", r"\1 \2", s, flags=re.I)
    s = re.sub(r"\[\[[^\]|]*\|([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\[\[([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\{\{coord\|[^}]*\}\}", "", s, flags=re.I)
    s = re.sub(r"\{\{[^}]*\}\}", "", s)
    s = s.replace("&nbsp;", " ").replace("&ndash;", "-").replace("&minus;", "-")
    s = re.sub(r"<br\s*/?>", " ", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("''", "")
    return re.sub(r"\s+", " ", s).strip()


def cell_value(c):
    """Drop a leading 'attr=... |' prefix from a table cell."""
    c = c.strip()
    m = re.match(r'^((?:style|scope|class|align|rowspan|colspan)\s*=[^|\[{]*)\|(?!\|)(.*)$', c, re.S)
    if m:
        c = m.group(2)
    return c.strip()


def split_cells(row_text):
    head, cells = None, []
    for line in row_text.split("\n"):
        ls = line.strip()
        if not ls:
            continue
        if ls.startswith("!"):
            head = cell_value(ls[1:])
            continue
        if ls.startswith("|"):
            for part in ls[1:].split("||"):
                cells.append(cell_value(part))
        elif cells:
            cells[-1] += "\n" + ls
    return head, cells


def parse_coord(c):
    m = re.search(r"\{\{coord\|([^}]*)\}\}", c, flags=re.I)
    if not m:
        return "", ""
    parts = [p.strip() for p in m.group(1).split("|")]
    parts = [p for p in parts if "=" not in p and not p.startswith("type:")]
    try:
        if len(parts) >= 2 and all(re.match(r"^-?[\d.]+$", p) for p in parts[:2]) and (
            len(parts) == 2 or parts[2] not in "NS"
        ) and not (len(parts) > 2 and re.match(r"^[\d.]+$", parts[2])):
            return float(parts[0]), float(parts[1])
        # DMS: d|m|s|N|d|m|s|E  or d|m|N|d|m|E
        idx = next(i for i, p in enumerate(parts) if p in ("N", "S"))
        lat_p = [float(x) for x in parts[:idx]]
        rest = parts[idx + 1:]
        jdx = next(i for i, p in enumerate(rest) if p in ("E", "W"))
        lon_p = [float(x) for x in rest[:jdx]]
        def dms(v):
            return v[0] + (v[1] / 60 if len(v) > 1 else 0) + (v[2] / 3600 if len(v) > 2 else 0)
        lat = dms(lat_p) * (-1 if parts[idx] == "S" else 1)
        lon = dms(lon_p) * (-1 if rest[jdx] == "W" else 1)
        return round(lat, 5), round(lon, 5)
    except (StopIteration, ValueError):
        return "", ""


def parse_yield(c):
    t = strip_markup(c).replace(",", "")
    m = re.search(r"([<>~≈]?)\s*([\d.]+)\s*(?:-|to|–)?\s*([\d.]*)\s*(kg|t|kt|Mt)(?:TNT)?\b", t)
    if not m:
        if re.search(r"no yield|zero", t, re.I):
            return "0", t
        return "", t
    lo = float(m.group(2))
    hi = float(m.group(3)) if m.group(3) else None
    unit = {"kg": 1e-6, "t": 1e-3, "kt": 1.0, "Mt": 1e3}[m.group(4)]
    val = (lo + hi) / 2 if hi else lo
    v = val * unit
    return (("%.6f" % float("%.4g" % v)).rstrip("0").rstrip("."), t)


def parse_offset(c):
    """Return local offset in hours from a 'PST (–8 hrs)' style cell."""
    t = strip_markup(c).replace("–", "-").replace("−", "-")
    m = re.search(r"\(\s*([+-]?\d+(?:\.\d+)?)\s*hrs?\)", t)
    if m:
        return float(m.group(1)), t
    return None, t


TZ_ABBR = {"PST": -8, "PDT": -7, "AWST": 8, "ACST": 9.5, "ALMT": 6, "MHT": 12, "GILT": 12,
           "MSK": 3, "SVET": 5, "KIZT": 5, "URAT": 5}

# Standard offsets used for the local date (see data/nuclear_tests_SOURCES.md).
# Wikipedia lists Enewetak/Bikini as MHT (+11) for 1951-56; the test-era
# convention (e.g. Bravo 06:45 local 1 Mar = 18:45 UT 28 Feb) is +12, so +12 is used.
def region_offset(country, lat, lon, site):
    if lat == "" or lon == "":
        return None
    if 160 < lon < 170 and 5 < lat < 15:
        return 12.0                       # Marshall Islands (Enewetak, Bikini)
    if -160 < lon < -150 and -10 < lat < 5:
        return -10.0                      # Malden / Christmas Island (Grapple)
    if -120 < lon < -114 and 35 < lat < 38:
        return -8.0                       # Nevada Test Site (PST)
    if lon < -120 and 25 < lat < 35:
        return -8.0                       # Wigwam, Pacific off California
    if 113 < lon < 117 and -22 < lat < -19:
        return 8.0                        # Monte Bello Islands, WA (AWST)
    if 130 < lon < 134 and -31 < lat < -27:
        return 9.5                        # Emu Field / Maralinga, SA (ACST)
    return None

# Approximate coordinates when the Wikipedia row gives none ("~" pro-forma)
FALLBACK_COORDS = [
    ("Kapustin Yar", (48.57, 45.90)),
    ("Semipalatinsk", (50.4, 77.8)),
    ("Chyornaya Guba", (70.70, 54.60)),
    ("Sukhoy Nos", (73.75, 54.50)),
]


def classify_type(delivery, notes=""):
    d = strip_markup(delivery).lower()
    for key, lab in [
        ("air drop", "airdrop"), ("airdrop", "airdrop"), ("free air", "airdrop"),
        ("parachute", "airdrop"), ("balloon", "balloon"), ("rocket", "rocket"),
        ("missile", "rocket"), ("gun", "artillery"), ("barge", "barge"),
        ("tower", "tower"), ("underwater", "underwater"), ("ship", "underwater"),
        ("shaft", "underground"), ("tunnel", "underground"), ("crater", "underground"),
        ("underground", "underground"), ("surface", "surface"), ("dry surface", "surface"),
        ("atmospheric", "atmospheric"),
    ]:
        if key in d:
            return lab
    return d.split(",")[0].strip()


def wikitables(text):
    i = 0
    while True:
        s = text.find("{|", i)
        if s < 0:
            return
        e = text.find("\n|}", s)
        e2 = text.find("\n |}", s)
        cands = [x for x in (e, e2) if x >= 0]
        e = min(cands) if cands else len(text)
        yield text[s:e]
        i = e + 2


def header_roles(table):
    rows = re.split(r"\n\s*\|-", table)
    heads = []
    for r in rows:
        lines = [l.strip() for l in r.split("\n") if l.strip().startswith("!")]
        if len(lines) >= 4:
            heads = [strip_markup(cell_value(l[1:])).lower() for l in lines]
            break
    return heads


def find_col(heads, *keys, exclude=()):
    for i, h in enumerate(heads):
        if any(k in h for k in keys) and not any(x in h for x in exclude):
            return i
    return None


def parse_page(stem, country, op):
    data = json.load(open(RAW / f"{stem}.json"))
    title = data["parse"]["title"]
    url = "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")
    text = data["parse"]["wikitext"]["*"]
    out = []
    for table in wikitables(text):
        heads = header_roles(table)
        if not heads or not any("date" in h for h in heads):
            continue
        ic_date = find_col(heads, "date")
        ic_local = find_col(heads, "local", exclude=("date",))
        ic_loc = find_col(heads, "location")
        ic_del = find_col(heads, "delivery")
        ic_yield = find_col(heads, "yield")
        ic_notes = find_col(heads, "notes")
        # header index 0 is the name ('!' cell); data cells start at index 1
        rows = re.split(r"\n\s*\|-", table)
        for r in rows:
            name, cells = split_cells(r)
            if name is None or not cells:
                continue
            if len(cells) < 4:
                continue
            get = lambda ic: cells[ic - 1] if ic is not None and 0 < ic <= len(cells) else ""
            shot = strip_markup(name)
            date_cell = get(ic_date)
            notes = strip_markup(get(ic_notes))
            rec = parse_date_cell(date_cell)
            if rec is None:
                print(f"WARN no date: {stem} {shot!r} {date_cell[:60]!r}", file=sys.stderr)
                continue
            udate, utime, local_text = rec
            if "cancel" in shot.lower() or "not executed" in notes.lower() or "(canceled)" in name:
                print(f"skip cancelled: {stem} {shot}", file=sys.stderr)
                continue
            if not (START <= udate <= END):
                continue
            loc_cell = get(ic_loc)
            lat, lon = parse_coord(loc_cell)
            site = strip_markup(loc_cell)
            delivery = get(ic_del)
            ytxt_num, ytxt = parse_yield(get(ic_yield))
            local_cell = get(ic_local) if ic_local is not None else ""
            wiki_off, otxt = parse_offset(local_cell)
            if wiki_off is None:
                for ab, v in TZ_ABBR.items():
                    if ab in otxt:
                        wiki_off = v
                        break
            if lat == "":
                for key, (la, lo) in FALLBACK_COORDS:
                    if key in site:
                        lat, lon = la, lo
                        break
            operation = op if op else uk_operation(stem, udate)
            if re.fullmatch(r"\d+", shot) and operation.startswith("Project"):
                shot = f"{operation.split('/')[0]} No. {shot}"
            out.append(dict(
                date_utc=udate.isoformat(), time_utc=utime, local_date=local_text,
                _wiki_off=wiki_off, _wiki_date=udate.isoformat(), _wiki_time=utime,
                country=country, operation=operation, shot_name=shot, site=site,
                lat=lat, lon=lon, type=classify_type(delivery, notes),
                yield_kt=ytxt_num, source_url=url,
                _delivery=strip_markup(delivery), _yield_text=ytxt, _local=strip_markup(local_cell),
            ))
    return out


MONTHS = {m: i for i, m in enumerate(
    "january february march april may june july august september october november december".split(), 1)}


def parse_date_cell(c):
    m = re.search(r"\{\{[dD]ts\|(?:format=\w+\|)?(\d{4})\|(\d{1,2})\|(\d{1,2})\}\}\s*([\d?]{1,2}:[\d?]{2})?", c)
    if m:
        d = dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        t = m.group(4) or ""
        if "?" in t[:5]:
            hh = t.split(":")[0]
            t = "" if "?" in t else t
        return d, t[:5], ""
    # Hurricane style: "23:59:24 2 October ([[UTC]])<br />07:59:24 3 October (AWST)"
    m = re.search(r"(\d{1,2}):(\d{2})(?::\d{2})?\s+(\d{1,2})\s+(\w+)\s*\(\[\[UTC\]\]\)", c)
    if m:
        year = 1952  # Hurricane only
        d = dt.date(year, MONTHS[m.group(4).lower()], int(m.group(3)))
        m2 = re.search(r"<br\s*/?>\s*\d{1,2}:\d{2}(?::\d{2})?\s+(\d{1,2})\s+(\w+)", c)
        ld = dt.date(year, MONTHS[m2.group(2).lower()], int(m2.group(1))).isoformat() if m2 else ""
        return d, f"{int(m.group(1)):02d}:{m.group(2)}", ld
    return None


DOE_TXT = RAW / "doe" / "DOE_NV-209_Rev16.txt"
DOE_URL = "https://www.osti.gov/servlets/purl/1351809"


def parse_doe():
    """DOE/NV-209 Rev.16 (2015), text extracted with pypdf. Returns
    {test_no: dict(name, date, time, lat, lon)} with GMT date/time."""
    dates, times, pending = {}, {}, None
    for line in DOE_TXT.read_text().split("\n"):
        s = line.strip()
        m = re.match(r"^(\d+)\s+(.+?)\s+(\d\d/\d\d/\d{4})\s", s)
        if m:
            dates.setdefault(int(m.group(1)), (m.group(2), m.group(3)))
            pending = None
            continue
        m = re.match(r"^(\d+)$", s)
        if m:
            pending = [int(m.group(1)), None]
            continue
        if pending:
            m = re.match(r"^(\d\d/\d\d/\d{4})\s", s)
            if m:
                dates.setdefault(pending[0], (pending[1], m.group(1)))
                pending = None
                continue
            if pending[1] is None:
                pending[1] = s
        m = re.match(r"^(\d{1,2}:\d\d:\d\d\.\d\d)\s+(-?[\d.]+)\s+-*(-?[\d.]+)\s.*\s(\d+)$", s)
        if m:
            lon = float(m.group(3))
            if "--" in s or s.split()[2].startswith("-"):
                lon = -abs(lon)
            times.setdefault(int(m.group(4)), (m.group(1), float(m.group(2)), lon))
    out = {}
    for n, (name, d) in dates.items():
        mm, dd, yy = map(int, d.split("/"))
        t = times.get(n)
        out[n] = dict(name=name, date=dt.date(yy, mm, dd), time=t[0] if t else "",
                      lat=t[1] if t else "", lon=t[2] if t else "")
    return out


def _norm(x):
    return re.sub(r"[^a-z0-9]", "", x.lower().replace("no.", ""))


def apply_doe(rows):
    """Use DOE/NV-209 GMT date/time/coords for US rows (matched in sequence)."""
    pdf = DOE_TXT.with_suffix(".pdf")
    if not DOE_TXT.exists() and pdf.exists():   # release: the PDF is re-downloaded by src/fetch_nuclear_sources.py
        import pypdf
        DOE_TXT.write_text("\n".join(pg.extract_text() or "" for pg in pypdf.PdfReader(str(pdf)).pages))
    if not DOE_TXT.exists():
        print("DOE text not found; US rows keep Wikipedia values", file=sys.stderr)
        return
    doe = parse_doe()
    seq = [doe[n] for n in sorted(doe) if START <= doe[n]["date"] <= END]
    us = [r for r in rows if r["country"] == "USA"]
    print(f"DOE tests in window: {len(seq)}; Wikipedia US rows: {len(us)}", file=sys.stderr)
    # match on date first, then by name similarity within same date
    used = set()
    for r in us:
        cands = [i for i, d in enumerate(seq) if i not in used and
                 abs((d["date"] - dt.date.fromisoformat(r["date_utc"])).days) <= 1]
        best = None
        for i in cands:
            dn, rn = _norm(seq[i]["name"]), _norm(r["operation"] + r["shot_name"]) 
            sn = _norm(r["shot_name"])
            if sn and (dn.startswith(sn) or sn in dn) or (r["operation"].startswith("Project") and rn[-1:] in dn[-2:]):
                best = i
                break
        if best is None and len(cands) == 1:
            best = cands[0]
        if best is None:
            print(f"DOE: no match for {r['date_utc']} {r['shot_name']}", file=sys.stderr)
            r["_doe"] = "NO MATCH"
            continue
        used.add(best)
        d = seq[best]
        note = []
        if d["date"].isoformat() != r["date_utc"]:
            note.append(f"date wiki {r['date_utc']} vs DOE {d['date']}")
        dtime = d["time"][:5] if d["time"] else ""
        if dtime == "24:00":  # not expected before 1958
            dtime = "00:00"
        if dtime and r["time_utc"] and dtime != r["time_utc"]:
            note.append(f"time wiki {r['time_utc']} vs DOE {dtime}")
        r["date_utc"] = d["date"].isoformat()
        if dtime:
            r["time_utc"] = dtime
        if d["lat"] != "":
            r["lat"], r["lon"] = d["lat"], d["lon"]
        r["_doe"] = d["name"] + (" | " + "; ".join(note) if note else "")
        r["source_url"] = r["source_url"] + " ; " + DOE_URL
    missing = [seq[i]["name"] for i in range(len(seq)) if i not in used]
    if missing:
        print(f"DOE tests not matched to a Wikipedia row: {missing}", file=sys.stderr)


def set_local_date(r):
    if r["local_date"]:          # explicit local date published (Hurricane)
        return
    off = region_offset(r["country"], r["lat"], r["lon"], r["site"])
    if off is None:
        off = r["_wiki_off"]
    udate = dt.date.fromisoformat(r["date_utc"])
    if not r["time_utc"] or off is None:
        # time unknown: the published date is the only date we have
        r["local_date"] = udate.isoformat()
        return
    hh, mm = map(int, r["time_utc"].split(":"))
    loc = dt.datetime.combine(udate, dt.time(hh % 24, mm)) + dt.timedelta(hours=off)
    r["local_date"] = loc.date().isoformat()


def main():
    rows = []
    for stem, country, op in PAGES:
        got = parse_page(stem, country, op)
        print(f"{stem}: {len(got)} rows in window", file=sys.stderr)
        rows.extend(got)
    rows.sort(key=lambda r: (r["date_utc"], r["time_utc"] or "99", r["country"]))
    apply_doe(rows)
    rows.sort(key=lambda r: (r["date_utc"], r["time_utc"] or "99", r["country"]))
    for r in rows:
        set_local_date(r)
    cols = ["date_utc", "time_utc", "local_date", "country", "operation", "shot_name",
            "site", "lat", "lon", "type", "yield_kt", "source_url"]
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    # debug dump with raw delivery/yield text
    with open(RAW / "_parsed_debug.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols + ["_delivery", "_yield_text", "_local", "_wiki_off", "_wiki_date", "_wiki_time", "_doe"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
