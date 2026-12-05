"""Phase 3, steps 1-3: sitting-list pages, sampling frame, stratified draw, report download.

1. Sitting-list pages: leg18 Jan 2019 - Oct 2022, leg19 Oct 2022 - Sep 2026, saved gzipped in
   data/raw/lists/leg{NN}_{YYYY}_{MM}.html.gz. Pages already there are read, never fetched again.
2. Frame: every sitting on any list page, deduplicated by (legislature, sitting number), kept if
   its list-page date lies in 1 Jan 2019 - 30 Sep 2026. Stratum = calendar quarter of that date.
   Draw (plan.md): 10 sittings per quarter, all of them if fewer; one random.Random(20595) stream,
   quarters in chronological order, sitting ids sorted before each draw.
   Writes data/derived/sittings.csv and results/03_sample_frame.csv.
3. Downloads the sampled reports to data/raw/leg{NN}/sed{NNNN}.html.gz (cached ones skipped),
   commits data/raw/ (and pushes) after the list pages and after every 50 new reports.

Reuses fetch / list_page / sittings_in from src/01_download_sample.py (2 s pause, one request
at a time, generic User-Agent). Failures are logged to data/derived/download_log.csv.

Usage:
  uv run python src/04_full_download.py            # online: fetch only what is missing
  uv run python src/04_full_download.py --pause 10 # online, longer pause (used for the retry run)
  uv run python src/04_full_download.py --offline  # no network: rebuild frame and draw from
                                                   # data/raw/lists/, check reports on disk
Prints counts, sitting numbers, dates, URLs and HTTP statuses only.
"""

import collections
import csv
import datetime as dt
import importlib
import random
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
dl = importlib.import_module("01_download_sample")

ROOT, RAW, DERIVED = dl.ROOT, dl.RAW, dl.DERIVED
RESULTS = ROOT / "results"
OFFLINE = dl.OFFLINE
if "--pause" in sys.argv:
    dl.PAUSE_S = float(sys.argv[sys.argv.index("--pause") + 1])
SEED = 20595
PER_QUARTER = 10
COMMIT_EVERY = 50
START, END = dt.date(2019, 1, 1), dt.date(2026, 9, 30)
BRANCH = "claude/zen-feynman-87pqq7"
HEADER = ("# tool: Claude Code on the web (CLI 2.1.326); model: claude-opus-5-5 "
          "(configured and last served, per get_session); script: src/04_full_download.py")
TRAILER = ("\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01KWZ5rDa2PRR3LyiGEPrh8u")
SED_ANY_RE = re.compile(r"sed(\d{4})")


def months():
    out = []
    for leg, (y0, m0), (y1, m1) in [(18, (2019, 1), (2022, 10)), (19, (2022, 10), (2026, 9))]:
        y, m = y0, m0
        while (y, m) <= (y1, m1):
            out.append((leg, y, m))
            y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def quarter(d):
    return f"{d.year}Q{(d.month - 1) // 3 + 1}"


def git_commit(msg, paths=("data/raw",)):
    if OFFLINE:
        return
    subprocess.run(["git", "add", *paths], cwd=ROOT, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT).returncode == 0:
        print(f"  git: nothing to commit ({msg})")
        return
    subprocess.run(["git", "commit", "-q", "-m", msg + TRAILER], cwd=ROOT, check=True)
    for attempt in range(4):
        r = subprocess.run(["git", "push", "-q", "-u", "origin", BRANCH], cwd=ROOT,
                           capture_output=True, text=True)
        if r.returncode == 0:
            print(f"  git: committed and pushed ({msg})")
            return
        time.sleep(2 ** (attempt + 1))
    print(f"  git: committed, PUSH FAILED after 4 tries ({msg})")


def write_log():
    if not dl.log_rows:
        return
    path = DERIVED / "download_log.csv"
    new = not path.exists()
    DERIVED.mkdir(parents=True, exist_ok=True)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["time_utc", "url", "status", "content_type", "bytes"])
        if new:
            w.writeheader()
        w.writerows(dl.log_rows)


def main():
    print(HEADER + " (stdout)")
    print(f"Mode: {'offline' if OFFLINE else 'online'}; pause before each request: {dl.PAUSE_S} s")

    # ---- 1. list pages ----
    pages = months()
    cached_before = sum((RAW / "lists" / f"leg{l}_{y}_{m:02d}.html.gz").exists() for l, y, m in pages)
    print(f"Step 1. List pages needed: {len(pages)}; already in data/raw/lists/: {cached_before}; "
          f"to fetch: {len(pages) - cached_before}")
    html_by_page, failed_pages = {}, []
    for leg, y, m in pages:
        html = dl.list_page(leg, y, m)
        if html is None:
            failed_pages.append((leg, y, m))
            print(f"  FAILED list page leg{leg} {y}-{m:02d}")
        else:
            html_by_page[(leg, y, m)] = html
    print(f"List pages available: {len(html_by_page)} of {len(pages)}; failed: {len(failed_pages)} {failed_pages}")
    git_commit("Phase 3: add sitting-list pages Jan 2019 - Sep 2026", ("data/raw/lists",))

    # ---- 2. frame ----
    listed = collections.defaultdict(set)    # (leg, sed) -> dates seen
    pages_of = collections.defaultdict(list)
    unmatched_refs = 0
    for (leg, y, m), html in html_by_page.items():
        s = dl.sittings_in(html, leg)
        for sed, d in s.items():
            listed[(leg, sed)].add(d)
            pages_of[(leg, sed)].append(f"{y}-{m:02d}")
        unmatched_refs += len(set(SED_ANY_RE.findall(html)) - set(s))
    print("Step 2. Sampling frame")
    print(f"  distinct sittings on all list pages (by legislature and number): {len(listed)}")
    print(f"  sittings listed on more than one month's page: {sum(len(v) > 1 for v in pages_of.values())}")
    conflicts = [k for k, ds in listed.items() if len(ds) > 1]
    print(f"  sittings with more than one date across pages: {len(conflicts)} (earliest kept)")
    print(f"  cross-check: 'sedNNNN' references on list pages with no ePub date (summed over pages): "
          f"{unmatched_refs}")
    frame = {k: min(ds) for k, ds in listed.items()}
    n0 = len(frame)
    frame = {k: d for k, d in frame.items() if START <= d <= END}
    print(f"  keep sittings dated {START} - {END}: {n0} -> {len(frame)} "
          f"(dropped {n0 - len(frame)} outside the study window)")
    leg_bad = [k for k, d in frame.items()
               if (k[0] == 18 and d > dt.date(2022, 10, 12)) or (k[0] == 19 and d < dt.date(2022, 10, 13))]
    print(f"  sittings dated outside their legislature: {len(leg_bad)} {sorted(leg_bad)}")

    by_q = collections.defaultdict(list)
    for k, d in frame.items():
        by_q[quarter(d)].append(k)
    rng = random.Random(SEED)
    sampled = set()
    qrows = []
    for q in sorted(by_q):
        ids = sorted(by_q[q])
        pick = ids if len(ids) <= PER_QUARTER else rng.sample(ids, PER_QUARTER)
        sampled.update(pick)
        qrows.append({"quarter": q, "sittings_available": len(ids), "sittings_sampled": len(pick)})
    expected_q = [f"{y}Q{i}" for y in range(2019, 2027) for i in range(1, 5)][:31]
    missing_q = [q for q in expected_q if q not in by_q]
    print(f"  quarters with sittings: {len(by_q)}; expected 2019Q1-2026Q3: {len(expected_q)}; "
          f"missing: {missing_q}")
    print(f"  sampled: {len(sampled)} sittings; quarters with fewer than {PER_QUARTER} available: "
          f"{[r['quarter'] for r in qrows if r['sittings_available'] < PER_QUARTER]}")
    for r in qrows:
        print(f"    {r['quarter']}: available {r['sittings_available']}, sampled {r['sittings_sampled']}")

    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / "03_sample_frame.csv", "w", newline="") as f:
        f.write(HEADER + "\n")
        w = csv.DictWriter(f, fieldnames=["quarter", "sittings_available", "sittings_sampled"])
        w.writeheader()
        w.writerows(qrows)

    # ---- 3. reports ----
    print("Step 3. Reports")
    todo = sorted(sampled)
    cached = [k for k in todo if (RAW / f"leg{k[0]}" / f"sed{k[1]}.html.gz").exists()]
    print(f"  sampled reports: {len(todo)}; already in data/raw: {len(cached)}; to fetch: {len(todo) - len(cached)}")
    status_of, new_files, failed = {}, 0, []
    for leg, sed in todo:
        path = RAW / f"leg{leg}" / f"sed{sed}.html.gz"
        if path.exists():
            status_of[(leg, sed)] = "cached"
            continue
        if OFFLINE:
            status_of[(leg, sed)] = "missing"
            failed.append((leg, sed))
            continue
        url = dl.REPORT_URL.format(leg=leg, sed=sed)
        status, _, body = dl.fetch(url)
        if status == 200 and body:
            path.parent.mkdir(parents=True, exist_ok=True)
            import gzip
            with gzip.GzipFile(path, "wb", mtime=0) as fh:
                fh.write(body)
            status_of[(leg, sed)] = "downloaded"
            new_files += 1
            if new_files % COMMIT_EVERY == 0:
                write_log()
                dl.log_rows.clear()
                git_commit(f"Phase 3: add stenographic reports (batch ending at {new_files} new files)")
        else:
            status_of[(leg, sed)] = f"failed:{status}"
            failed.append((leg, sed))
            print(f"  FAILED {url}")
    if new_files % COMMIT_EVERY:
        git_commit(f"Phase 3: add stenographic reports (last batch, {new_files} new files in total)")
    write_log()

    with open(DERIVED / "sittings.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sitting_id", "legislature", "sitting", "sitting_date_list",
                                          "quarter", "list_pages", "sampled", "report_status"])
        w.writeheader()
        for k in sorted(frame):
            w.writerow({"sitting_id": f"{k[0]}-{k[1]}", "legislature": k[0], "sitting": k[1],
                        "sitting_date_list": frame[k].isoformat(), "quarter": quarter(frame[k]),
                        "list_pages": ";".join(sorted(pages_of[k])), "sampled": k in sampled,
                        "report_status": status_of.get(k, "")})
    c = collections.Counter(status_of.values())
    print(f"  report status: {dict(c)}; failed or missing: {failed}")
    print(f"  requests made this run: {sum(1 for _ in open(DERIVED / 'download_log.csv')) - 1 if (DERIVED / 'download_log.csv').exists() else 0} "
          f"(cumulative rows in data/derived/download_log.csv)")
    print(f"  wrote data/derived/sittings.csv ({len(frame)} rows) and results/03_sample_frame.csv ({len(qrows)} rows)")
    return 0 if not failed and not failed_pages else 1


if __name__ == "__main__":
    sys.exit(main())
