# The Sunday Draft — website

Live at [thesundaydraft.com](https://thesundaydraft.com), hosted free on GitHub Pages from [github.com/SagentsCTO/TheSundayDraft](https://github.com/SagentsCTO/TheSundayDraft). No build step, no framework — just `index.html`, `styles.css`, `script.js`, and an `assets/` folder.

## What's wired up

- **Latest episode** embeds a YouTube playlist video (`FULL_EPISODES_PLAYLIST_ID` in `scripts/sync_episodes.py`) — it auto-updates when a new episode is added to that playlist, no maintenance required.
- **What we cover** has one card per topic playlist, with the playlist that has the newest upload first. Each card rotates through that playlist's most-viewed videos on every page load — see `docs/EPISODE_SYNC.md`.
- **Book a conversation** (`book.html`) lets visitors book a recording slot via Cal.com, through a Cloudflare Worker proxy — see `docs/BOOKING_SYSTEM.md`.
- **Newsletter** embeds your real Substack subscribe widget.
- **Listen everywhere** links to your real YouTube, Spotify, and Apple Podcasts pages.
- **Footer** links to YouTube, BlueSky, and Substack.
- **Logo, favicon, and social-share image** use your actual logo files (`assets/logo-wordmark.png`, `assets/favicon.png`, `assets/apple-touch-icon.png`, `assets/og-image.jpg`).
- **About / topics** sections use your channel's actual description and subject pillars.

## Technical documentation

For anyone (human or Claude) picking this project back up:

- **`docs/README.md`** — start here: plain-English guide to how the site works, common tasks, troubleshooting
- **`docs/DEVELOPER_GUIDE.md`** — files, tests, and rules for changing code
- **`CLAUDE.md`** — project rules and gotchas for Claude sessions
- **`docs/EPISODE_SYNC.md`** — the episode/homepage automation in depth
- **`docs/BOOKING_SYSTEM.md`** — the Cal.com booking system in depth
- **`cal-worker/README.md`** — booking Worker setup/redeploy steps

## Fully automatic new episodes

`.github/workflows/sync-episodes.yml` runs `scripts/sync_episodes.py` every day at 14:00 UTC (and after every GitHub Pages build) on GitHub's own servers — no laptop, no push from you, no asking Claude. It:

1. Checks Apple Podcasts for any episode not already in `episodes/episodes.json`.
2. Generates a full show-notes page for it (`episodes/{slug}.html`) with the Apple show notes, cleaned up, plus SEO/structured-data tags. (Episode pages deliberately have no YouTube embed.)
3. Regenerates `episodes/index.html` and `sitemap.xml`, and refreshes older pages whose notes were edited on Apple.
4. Updates the homepage's "Latest episode" blurb, "Read the full show notes" link, and "What we cover" cards.
5. Commits and pushes automatically — only if something actually changed (safe to run every day forever).

**One-time setup required:** GitHub Actions needs permission to push. In the repo, go to Settings → Actions → General → Workflow permissions, and select "Read and write permissions," then Save. Without this, the workflow will run but fail on the push step.

**To test it right now** instead of waiting for the daily run: go to the Actions tab → "Sync new episodes" → Run workflow. Check the run log — it'll either say "No new episodes found" (if the playlist hasn't changed) or show you exactly what it generated.

**What it won't get right automatically:** the Apple show notes become the page text almost verbatim (minus obvious CTA/timestamp lines and the Substack footer it filters out), so it won't read as polished as a hand-written page. To change a page's text, edit the notes on Apple and the next run picks it up.

## Pushing future changes

The repo already has everything live. To make changes:

1. Edit files locally, or directly on github.com (pencil icon on any file).
2. Commit to `main` — GitHub Pages redeploys automatically within a minute or two.

If working locally:
```
git clone https://github.com/SagentsCTO/TheSundayDraft.git
cd TheSundayDraft
# make edits
git add .
git commit -m "Update site"
git push
```

## Domain / DNS

Custom domain is `thesundaydraft.com`, configured via the `CNAME` file in the repo root plus DNS records at the registrar (GoDaddy): four `A` records at `@` pointing to GitHub's Pages IPs, and a `CNAME` record for `www` pointing to `sagentscto.github.io`. Already set up and verified.
