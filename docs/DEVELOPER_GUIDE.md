# Developer guide

For anyone changing code here: people or Claude sessions. Read
[`../CLAUDE.md`](../CLAUDE.md) too; its rules win if anything here
disagrees.

## Rules that must not be broken

1. **Don't commit, push or `wrangler deploy` on Raj's behalf.** Edit files
   and hand him the commands.
2. **Pull before pushing.** The sync workflow pushes its own commits
   ("Auto-add new episode show notes") at any time.
3. **Anything `scripts/sync_episodes.py` writes must be the same on every
   run** unless real data changed. Random or unstable output starts an
   endless auto-commit loop (this happened on 2026-09-24). Put visual
   variety in `script.js`, never in the Python script. See
   [`EPISODE_SYNC.md`](EPISODE_SYNC.md).
4. **Don't hand-edit inside the marker blocks** in `index.html`
   (`LATEST-BLURB`, `LATEST-LINK`, `TOPICS-GRID`); the script rewrites them.
5. **Never live-test `POST /api/book`.** It creates a real booking.
6. **Secrets stay out of the repo and out of chat.** Names are listed in
   [`README.md`](README.md#secrets-names-only).

## Files and folders

| Path | What it is | Edited by |
|---|---|---|
| `index.html` | Homepage | Hand, except the marker blocks (script) |
| `styles.css` | Shared styles (colour/font variables at the top). Pages load it as `styles.css?v=N`; bump `N` after a change so browsers fetch the new file. It appears in `index.html`, `book.html` and both page templates in `scripts/sync_episodes.py` (episode pages pick it up on the next sync) | Hand |
| `script.js` | Footer year, and the random pick for "What we cover" cards (`pickRandomTopicVideo()`) | Hand |
| `book.html` | Booking page, with its own inline CSS and JS | Hand |
| `episodes/*.html`, `episodes/index.html` | Show-notes pages and the archive page | Script only |
| `episodes/episodes.json` | List of every synced episode (the script's memory) | Script only |
| `sitemap.xml` | Sitemap | Script only |
| `scripts/sync_episodes.py` | The daily automation | Hand |
| `.github/workflows/sync-episodes.yml` | Runs the script daily at 14:00 UTC, after every Pages build, and on demand | Hand |
| `cal-worker/` | Cloudflare Worker for bookings (`src/index.js`, `wrangler.toml`) | Hand, then `wrangler deploy` |
| `tests/` | Offline tests (see below) | Hand |
| `assets/` | Logo, favicon, social-share image | Hand |
| `CNAME`, `robots.txt` | Domain and crawler settings | Rarely |
| `spec.md` | Draft spec of what the site does, claims marked "unconfirmed" | Hand |

### Old scripts you can ignore

These root-level scripts are one-offs from earlier versions of the episode
sync. They are **not** run by anything. Don't assume they still work, and
don't fix bugs in them unless asked:

`add_apple_episodes.py`, `apple_full_notes.py`, `apply_full_notes.py`,
`backfill.py`, `cleanup.py`, `gen_episodes.py`, `update_from_youtube.py`.

Some import from `scripts/` and use relative paths, so they only work from
the repo root. `.github/workflows/sync-episodes.yml.bak_20261105_221900` is
an old backup of the workflow; GitHub ignores it.

## How the homepage gets its content

| Section | Source |
|---|---|
| Latest episode video | YouTube embed of the "Full Episodes" playlist (`FULL_EPISODES_PLAYLIST_ID`), so YouTube always shows the newest one |
| Latest episode text and link | Written by the sync script from Apple Podcasts show notes |
| What we cover | Written by the sync script from YouTube playlists: ordered by newest upload, each card holds its 3 most-viewed videos, and `script.js` picks one per page load |
| Everything else | Hand-written in `index.html` |

## Running and testing

Nothing needs installing: the sync script uses only Python's standard
library.

**Offline tests (no keys, no network):**

```bash
python3 tests/test_topics_grid.py   # "What we cover" ordering, pools, determinism
```

Write new tests the same way: load the script as a module and replace its
network functions with fake data. Patterns for each part of the project
(sync script, Worker, booking page) are in
[`../CLAUDE.md`](../CLAUDE.md#testing-conventions-used-in-this-project).

**Real run (needs the real keys, so normally done by GitHub):**
GitHub → Actions → "Sync new episodes" → Run workflow. Running it locally
also works if the keys are set as environment variables, but it writes
straight into `index.html` and `episodes/`.

**Looking at the site locally:** from the repo root, run
`python3 -m http.server` and open `http://localhost:8000`.

## Deploying

- Site files: push to `main` (after pulling). Live in about 1–2 minutes.
- Booking Worker: `cd cal-worker && wrangler deploy`, run by Raj. See
  [`../cal-worker/README.md`](../cal-worker/README.md).
