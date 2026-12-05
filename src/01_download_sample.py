"""Phase 1 feasibility: download a sample of 10 stenographic reports.

- 5 sittings of the XVIII legislature dated 2019-2021, 5 of the XIX dated
  13 Oct 2022 - 29 Nov 2022. Seeded random draw (seed 20595).
- One request to test whether an XML version of the report exists.
- Optionally (env RDF_DIR set) download seduta-19.rdf.zip from dati.camera.it.
- Every sitting-list page is saved gzipped in data/raw/lists/leg{NN}_{YYYY}_{MM}.html.gz
  and read from there if present.

Usage:
  uv run python src/01_download_sample.py            # online (only missing files fetched)
  uv run python src/01_download_sample.py --offline  # no network: redraw from data/raw/lists/,
                                                     # check the draw matches data/raw/leg*/

Politeness: one request at a time, 2 s pause before each, cached files are
never downloaded again, failures are logged to data/derived/download_log.csv.

Prints counts, sitting numbers, dates, URLs and HTTP statuses only.
"""

import csv
import datetime as dt
import gzip
import hashlib
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

SEED = 20595
PAUSE_S = 2.0
USER_AGENT = "Mozilla/5.0 (compatible; academic-research-script)"
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DERIVED = ROOT / "data" / "derived"
LIST_URL = "https://www.camera.it/leg{leg}/207?annomese={y}%2C{m}"
REPORT_URL = "https://documenti.camera.it/leg{leg}/resoconti/assemblea/html/sed{sed}/stenografico.htm"
XML_URL = "https://documenti.camera.it/leg19/resoconti/assemblea/xml/sed0005/stenografico.xml"
RDF_PAGE = "https://dati.camera.it/en/dataset/5315"
LAST_ALLOWED = dt.date(2022, 11, 29)
XIX_START = dt.date(2022, 10, 13)
# Sitting number and date are read from the ePub file name on the list page,
# e.g. sed0007/leg.19.sed0007.data20221108.epub
EPUB_RE = re.compile(r"sed(\d{4})/leg\.(\d{2})\.sed\d{4}\.data(\d{8})\.epub")

log_rows = []


OFFLINE = "--offline" in sys.argv[1:]


def fetch(url):
    """One polite GET. Returns (status, content_type, body or None)."""
    if OFFLINE:
        raise RuntimeError(f"offline mode: refusing to fetch {url}")
    time.sleep(PAUSE_S)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            status, ctype = r.status, r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        status, ctype, body = e.code, e.headers.get("Content-Type", ""), None
    except Exception as e:  # network error
        status, ctype, body = f"error:{type(e).__name__}", "", None
    nbytes = len(body) if body else 0
    log_rows.append({"time_utc": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
                     "url": url, "status": status, "content_type": ctype, "bytes": nbytes})
    print(f"  GET {url} -> {status} ({nbytes} bytes)")
    return status, ctype, body


def list_page(leg, y, m):
    """Sitting list for one month: data/raw/lists/ if saved, else one request (then saved)."""
    path = RAW / "lists" / f"leg{leg}_{y}_{m:02d}.html.gz"
    if path.exists():
        print(f"  saved list page {path.relative_to(ROOT)}")
        return gzip.decompress(path.read_bytes()).decode("utf-8", errors="replace")
    status, _, body = fetch(LIST_URL.format(leg=leg, y=y, m=m))
    if status != 200 or not body:
        return None
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.GzipFile(path, "wb", mtime=0) as f:
        f.write(body)
    return body.decode("utf-8", errors="replace")


def sittings_in(html, leg):
    out = {}
    for sed, l, d in EPUB_RE.findall(html):
        if int(l) != leg:
            continue
        date = dt.datetime.strptime(d, "%Y%m%d").date()
        out.setdefault(sed, set()).add(date)
    multi = [s for s, ds in out.items() if len(ds) > 1]
    if multi:
        print(f"  WARNING: {len(multi)} sittings with more than one date on list page; earliest kept")
    return {s: min(ds) for s, ds in out.items()}


def main():
    rng = random.Random(SEED)
    chosen = []  # (leg, sed, date)

    # XVIII: 5 distinct months in 2019-2021, one sitting each.
    months = [(y, m) for y in (2019, 2020, 2021) for m in range(1, 13)]
    drawn = sorted(rng.sample(months, 5))
    print(f"XVIII: drew months {drawn}")
    for y, m in drawn:
        html = list_page(18, y, m)
        if html is None:
            print(f"  FAILED list page leg18 {y}-{m}")
            continue
        s = {k: v for k, v in sittings_in(html, 18).items() if (v.year, v.month) == (y, m)}
        print(f"  leg18 {y}-{m:02d}: {len(s)} sittings with date on list page")
        if not s:
            continue
        sed = rng.choice(sorted(s))
        chosen.append((18, sed, s[sed]))

    # XIX: all sittings 13 Oct - 29 Nov 2022, draw 5.
    pool = {}
    for y, m in [(2022, 10), (2022, 11)]:
        html = list_page(19, y, m)
        if html is None:
            print(f"  FAILED list page leg19 {y}-{m}")
            continue
        pool.update(sittings_in(html, 19))
    before = len(pool)
    pool = {k: v for k, v in pool.items() if XIX_START <= v <= LAST_ALLOWED}
    print(f"XIX: {before} sittings on Oct+Nov 2022 lists; {len(pool)} kept "
          f"after dropping those dated after {LAST_ALLOWED} or before {XIX_START}")
    for sed in sorted(rng.sample(sorted(pool), 5)):
        chosen.append((19, sed, pool[sed]))

    for leg, sed, date in chosen:
        assert date <= LAST_ALLOWED, "sitting after 29 Nov 2022 selected"
        if leg == 18:
            assert 2019 <= date.year <= 2021
    print(f"Chosen sittings: {len(chosen)}")
    for leg, sed, date in chosen:
        print(f"  leg{leg} sed{sed} {date}")

    if OFFLINE:
        on_disk = sorted((int(p.parent.name[3:]), p.name[3:7]) for p in RAW.glob("leg*/sed*.html.gz"))
        drawn_ids = sorted((leg, sed) for leg, sed, _ in chosen)
        print(f"Offline check: draw equals the reports in data/raw/leg*/: {drawn_ids == on_disk} "
              f"({len(drawn_ids)} drawn, {len(on_disk)} on disk)")
        assert drawn_ids == on_disk, "offline draw does not reproduce the saved sample"

    # XML check: exactly one request (skipped offline; result of the online run is in
    # results/01_download_stdout.txt).
    xml_result = None
    if not OFFLINE:
        print("XML check:")
        status, ctype, body = fetch(XML_URL)
        xml_result = {"url": XML_URL, "status": status, "content_type": ctype,
                      "bytes": len(body) if body else 0}

    # Reports.
    rows = []
    for leg, sed, date in chosen:
        path = RAW / f"leg{leg}" / f"sed{sed}.html.gz"
        url = REPORT_URL.format(leg=leg, sed=sed)
        if path.exists():
            print(f"  cached {path.relative_to(ROOT)}")
            status = "cached"
        else:
            status, ctype, body = fetch(url)
            if status == 200 and body:
                path.parent.mkdir(parents=True, exist_ok=True)
                with gzip.GzipFile(path, "wb", mtime=0) as f:
                    f.write(body)
            else:
                print(f"  FAILED {url}")
        ok = path.exists()
        sha = hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest() if ok else ""
        rows.append({"legislature": leg, "sitting": sed, "sitting_id": f"{leg}-{sed}",
                     "sitting_date": date.isoformat(), "url": url, "status": status,
                     "saved": ok, "sha256_html": sha})

    # RDF zip (only if a destination outside the repo is given).
    rdf_dir = os.environ.get("RDF_DIR")
    if rdf_dir and not OFFLINE:
        dest = Path(rdf_dir) / "seduta-19.rdf.zip"
        if dest.exists():
            print("  cached seduta-19.rdf.zip")
        else:
            status, _, body = fetch(RDF_PAGE)
            links = sorted(set(re.findall(rb'href="([^"]*seduta-19\.rdf\.zip[^"]*)"', body or b"")))
            print(f"  links to seduta-19.rdf.zip on dataset page: {len(links)}")
            if links:
                link = links[0].decode()
                if link.startswith("/"):
                    link = "https://dati.camera.it" + link
                status, _, body = fetch(link)
                if status == 200 and body:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(body)

    DERIVED.mkdir(parents=True, exist_ok=True)
    with open(DERIVED / "sample_sittings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    log_path = DERIVED / "download_log.csv"
    if log_rows:
        new = not log_path.exists()
        with open(log_path, "a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["time_utc", "url", "status", "content_type", "bytes"])
            if new:
                w.writeheader()
            w.writerows(log_rows)

    print(f"Requests made: {len(log_rows)}; non-200: "
          f"{sum(1 for r in log_rows if r['status'] != 200)}")
    if xml_result:
        print(f"XML check: status {xml_result['status']}, content-type "
              f"'{xml_result['content_type']}', {xml_result['bytes']} bytes")
    print(f"Reports saved: {sum(r['saved'] for r in rows)} of {len(rows)}")
    return 0 if all(r["saved"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
