# SS Inventory Portal

Static site (no build step). Turns S&S Activewear stock into quantities for your own SKUs.

## Deploy
1. Create a GitHub repo and upload these files (`index.html`, `netlify.toml`, `.gitignore`, `tools/`, `README.md`).
2. Netlify > Add new site > Import from Git > pick the repo. Build command: empty. Publish directory: `.`
3. Open the Netlify link.

## Daily use
1. Step 1: upload the mapping Excel (Sheet1, Pack, Set) once. It is saved in that browser only.
2. Step 2: upload the S&S inventory file (.xlsx / .csv / .json).
3. Calculate, then download the CSV or Excel.

## Rules (editable on the page)
- Normal SKU (e.g. `DM-SS-B00760004-A1`): highest single warehouse, DS excluded.
- DS SKU (starts like `*-SS-DS-`, e.g. `DM-SS-DS-B00760004-A1`): DS column.
- Not in S&S file = 0. At most 15 = 0. Maximum 500.
- Pack = base qty / pack size, rounded down. Set = average of parts (or lowest part).

## Get the S&S file from the API
`python tools/ss_inventory_fetch.py` asks for the S&S account number and API key and saves a CSV to upload in step 2.
Credentials stay on your computer. Never put them in the site or in GitHub.

## Privacy
The site is public if you share the link. Your mapping file and S&S files are processed in the browser and are not uploaded anywhere.
Do not commit the mapping Excel to GitHub (`.gitignore` blocks Excel/CSV/JSON).
