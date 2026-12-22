# FM Cybersecurity — Vulnerability Tracker

A friendly, trilingual (English / Spanish / Norwegian) dashboard that ranks dangerous
software vulnerabilities, explains each in plain words with an easy example, and shows
what's being **actively exploited right now** — refreshed **automatically every day**.

- `index.html` — the whole site (no build step, no dependencies).
- `logo.png` — the FM CyberSecurity logo.
- `kev.json` — the "being exploited right now" data. **Updated automatically every day.**
- `scripts/build_kev.py` — fetches the latest [CISA KEV](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) list and rewrites `kev.json`.
- `.github/workflows/update-kev.yml` — a GitHub Action that runs the script daily and commits the result.

---

## How the daily auto-update works

1. Every day at ~06:10 UTC, GitHub runs `scripts/build_kev.py` in the cloud (free, no AI).
2. The script downloads the official CISA "Known Exploited Vulnerabilities" feed and writes the newest entries into `kev.json`.
3. If anything changed, the Action commits the new `kev.json` back to the repo.
4. GitHub Pages serves the updated file, and the site shows the fresh list the next time anyone opens it.

No servers, no cost, nothing to maintain.

---

## One-time setup (all in the browser — no command line needed)

1. **Create the repo**
   - Go to <https://github.com/new>. Name it e.g. `fm-cybersecurity`. Set it to **Public**. Click **Create repository**.

2. **Upload these files**
   - On the new repo page, click **uploading an existing file**.
   - Drag in **all** of these, keeping the folders: `index.html`, `logo.png`, `kev.json`, `README.md`, the `scripts` folder, and the `.github` folder.
   - Click **Commit changes**.

3. **Let the daily job write to the repo**
   - Go to **Settings → Actions → General**.
   - Under **Workflow permissions**, choose **Read and write permissions** → **Save**.

4. **Turn on the website (GitHub Pages)**
   - Go to **Settings → Pages**.
   - Under **Build and deployment → Source**, pick **Deploy from a branch**.
   - Branch: **main**, folder: **/ (root)** → **Save**.
   - After a minute, your site is live at `https://YOUR-USERNAME.github.io/fm-cybersecurity/`.

5. **(Optional) Run the updater once now**
   - Go to the **Actions** tab → **Update KEV data daily** → **Run workflow**.
   - This fills `kev.json` with today's list immediately instead of waiting for tomorrow.

That's it. Share the `github.io` link — it refreshes itself every day.

---

### Notes
- The live "being exploited" descriptions come straight from CISA and are in English; the rest of the site is fully translated (EN / ES / NO).
- The 45 curated vulnerabilities and all other pages work with no internet — only the daily list needs the feed.
- Educational project. Not affiliated with any vendor listed in Tools & Resources.
