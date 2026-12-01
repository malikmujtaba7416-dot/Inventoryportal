#!/usr/bin/env python3
"""
Downloads the full S&S Activewear inventory through their API and saves it as a CSV
(one row per SKU, one column per warehouse, plus a DS column) that the SS Inventory Portal can read.

Needs only Python 3 (no extra packages).

Usage:
  python ss_inventory_fetch.py                       # asks for account number and API key
  SS_ACCOUNT=12345 SS_API_KEY=xxxx python ss_inventory_fetch.py
  python ss_inventory_fetch.py --out today.csv
"""
import argparse, base64, csv, datetime, getpass, gzip, json, os, sys, time, urllib.request, urllib.error

URL = "https://api.ssactivewear.com/v2/inventory/"

def fetch(url, account, key, retries=5):
    auth = base64.b64encode(f"{account}:{key}".encode()).decode()
    req = urllib.request.Request(url, headers={"Authorization": "Basic " + auth, "Accept": "application/json", "Accept-Encoding": "gzip"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
                return json.loads(raw.decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 401:
                sys.exit("Login failed (401). Check the account number and API key.")
            if e.code == 429 and attempt < retries:
                wait = int(e.headers.get("Retry-After", "30"))
                print(f"Rate limited, waiting {wait}s ...")
                time.sleep(wait); continue
            if attempt == retries:
                sys.exit(f"S&S API error {e.code}: {e.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == retries:
                sys.exit(f"Network error: {e}")
        time.sleep(5 * attempt)

def to_rows(items):
    names = set(); has_ds = False
    for p in items:
        for w in p.get("warehouses") or []:
            if w.get("dropship") is True or str(w.get("warehouseAbbr", "")).upper() == "DS":
                has_ds = True
            else:
                names.add(w.get("warehouseAbbr"))
    cols = sorted(n for n in names if n) + (["DS"] if has_ds else [])
    rows = []
    for p in items:
        vals = {}
        for w in p.get("warehouses") or []:
            key = "DS" if (w.get("dropship") is True or str(w.get("warehouseAbbr", "")).upper() == "DS") else w.get("warehouseAbbr")
            q = w.get("qty")
            if isinstance(q, (int, float)):
                vals[key] = max(vals.get(key, q), q)
        rows.append([p.get("sku", "")] + [vals.get(c, "") for c in cols])
    return cols, rows

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=f"ss_inventory_{datetime.date.today().isoformat()}.csv")
    ap.add_argument("--url", default=URL, help="override the API address (testing)")
    ap.add_argument("--style", help="optional: only this style, e.g. 00760")
    a = ap.parse_args()
    account = os.environ.get("SS_ACCOUNT") or input("S&S account number: ").strip()
    key = os.environ.get("SS_API_KEY") or getpass.getpass("S&S API key (hidden): ").strip()
    url = a.url + (f"?style={a.style}" if a.style else "")
    print("Downloading inventory from S&S ... (can take a few minutes)")
    items = fetch(url, account, key)
    if not isinstance(items, list) or not items:
        sys.exit("S&S returned no inventory rows.")
    cols, rows = to_rows(items)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["SKU"] + cols); w.writerows(rows)
    print(f"Saved {len(rows):,} SKUs ({', '.join(cols)}) to {a.out}")
    print("Now upload this file in the SS Inventory Portal (step 2).")

if __name__ == "__main__":
    main()
