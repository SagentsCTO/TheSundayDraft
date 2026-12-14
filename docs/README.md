# The Sunday Draft website: how it works

Start here. This page explains the site in plain terms and points to the
detailed docs.

## The docs

| Doc | For | What's in it |
|---|---|---|
| **This page** | Raj | How the site works, what runs by itself, common tasks, what to do when something looks wrong |
| [`DEVELOPER_GUIDE.md`](DEVELOPER_GUIDE.md) | Anyone changing code (people or Claude) | Files and folders, how to test, rules that must not be broken |
| [`EPISODE_SYNC.md`](EPISODE_SYNC.md) | Changing the episode automation | The sync script in depth, and the auto-commit loop it must never cause |
| [`BOOKING_SYSTEM.md`](BOOKING_SYSTEM.md) | Changing the booking page | Cal.com, the Cloudflare Worker, form fields |
| [`../cal-worker/README.md`](../cal-worker/README.md) | Setting up or redeploying the booking Worker | Step-by-step commands |
| [`../CLAUDE.md`](../CLAUDE.md) | Claude sessions | Rules and hard-won lessons, read automatically by Claude Code |
| [`../spec.md`](../spec.md) | Checking what the site should do | A draft spec; claims are marked "unconfirmed" until you check them |

## The site in one minute

- It's a plain website: HTML, CSS and a little JavaScript. No build step.
- It lives on GitHub Pages. Anything pushed to the `main` branch is live
  in about 1–2 minutes.
- The address `thesundaydraft.com` comes from the `CNAME` file plus DNS
  records at GoDaddy.

## What happens by itself

A GitHub Actions job ("Sync new episodes") runs **every day at 14:00 UTC**,
and again after every site update. It:

1. Looks for new episodes on Apple Podcasts and makes a show-notes page
   for each one (in `episodes/`).
2. Refreshes older show-notes pages if you edited the notes on Apple.
3. Updates the homepage's **Latest episode** text and link.
4. Rebuilds the homepage's **What we cover** cards from your YouTube
   playlists.
5. Saves and publishes the changes, as a commit called
   "Auto-add new episode show notes". If nothing changed, it does nothing.

Because of step 5, GitHub can have newer commits than your laptop. Always
pull before you push.

### How "What we cover" works

- There's one card per YouTube playlist. A new playlist gets a card on its
  own; a deleted or private one disappears. The "Full Episodes" playlist
  and YouTube's automatic audio playlist are left out.
- **Order:** the playlist with the newest upload comes first. Shorts don't
  count.
- **What a card shows:** one of that playlist's 3 most-viewed videos (not
  Shorts), picked at random each time the page loads.
- Changes show up after the next daily run, not the moment you upload.

### The Latest episode video

The video player on the homepage plays your "Full Episodes" YouTube
playlist, so it always starts on the newest episode. YouTube handles that
itself; nothing needs updating.

## The booking page

`book.html` lets guests book a recording slot. It talks to a small
Cloudflare Worker, which talks to Cal.com, so your Cal.com key never
reaches the browser. Changing the booking page is a normal push. Changing
the Worker needs a separate `wrangler deploy` that you run yourself.
Details: [`BOOKING_SYSTEM.md`](BOOKING_SYSTEM.md).

## Common tasks

| I want to… | Do this |
|---|---|
| Publish a new episode on the site | Nothing. Publish it on Apple and YouTube; the daily run picks it up. To get it sooner: GitHub → Actions → "Sync new episodes" → Run workflow. |
| Add a new topic to "What we cover" | Make a new playlist on YouTube with full-length videos in it. It appears after the next run. |
| Remove a topic | Delete the playlist on YouTube or make it private. |
| Change homepage wording | Edit `index.html`, but not inside the `<!-- ...-START -->` / `<!-- ...-END -->` markers; the daily run rewrites those. |
| Fix an episode's show notes | Edit the notes on Apple Podcasts; the next run updates the page. |
| Change the booking form questions | Read the field section of [`BOOKING_SYSTEM.md`](BOOKING_SYSTEM.md) first; the site and Cal.com must match. |

## When something looks wrong

- **A new episode or playlist hasn't appeared:** open GitHub → Actions →
  "Sync new episodes" and look at the latest run. A red run has the error
  in its log. Yellow warnings like "Skipping playlist …" mean that playlist
  has no full-length videos yet.
- **"What we cover" stopped changing:** the YouTube key
  (`YOUTUBE_API_KEY`) may be missing or expired. The run log says
  "aborting topics-grid update" when that happens; the old cards stay up
  until it's fixed.
- **Lots of auto-commits in a row with no new episode:** stop and look.
  That's the loop described in [`EPISODE_SYNC.md`](EPISODE_SYNC.md); you
  can disable the workflow from the Actions tab while it's fixed.
- **Booking page says it can't load times:** the Worker or Cal.com is
  down, or the `CAL_API_KEY` secret changed. See
  [`../cal-worker/README.md`](../cal-worker/README.md).

## Secrets (names only)

| Name | Stored in | Used for |
|---|---|---|
| `YOUTUBE_API_KEY` | GitHub → Settings → Secrets → Actions | "What we cover" cards |
| `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET` | GitHub → Settings → Secrets → Actions | Catching same-day show-notes edits |
| `CAL_API_KEY` | Cloudflare Worker secret | The booking page |

Never put the values in this repo or in a chat.
