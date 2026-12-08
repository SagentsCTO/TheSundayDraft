# The Sunday Draft website: Specification (DRAFT)

> Draft written by Claude on 2026-12-07 from the code at 7b8e99f (working tree: `.DS_Store` modified, one untracked
> workflow backup) and the project's docs. Every claim is marked (unconfirmed) until Raj has checked it. Delete this note
> and the markers as claims are confirmed or corrected.

## 1. Purpose

- Static website for The Sunday Draft podcast, served at thesundaydraft.com from GitHub Pages, with no build step or framework. (from docs, unconfirmed) (src: README.md)
- Visitors use it to watch the latest episode, read per-episode show notes, browse topic videos, find the show on listening platforms, subscribe to the newsletter and book a recording slot. (unconfirmed) (src: `index.html:43-162`, `book.html:354-420`)
- Raj maintains it; a scheduled GitHub Actions job keeps the episode pages and two homepage sections current without manual edits. (from docs, unconfirmed) (src: CLAUDE.md, `.github/workflows/sync-episodes.yml:3-13`)

## 2. How to run

- The site is plain HTML/CSS/JS; pushing to `main` redeploys GitHub Pages within about 1-2 minutes; there is no separate deploy for the site. (from docs, unconfirmed) (src: CLAUDE.md, README.md)
- Custom domain `thesundaydraft.com` comes from the `CNAME` file plus DNS records at the registrar. (from docs, unconfirmed) (src: `CNAME:1`, README.md)
- `scripts/sync_episodes.py` is stdlib-only Python (no `pip install`); manual run: `python3 scripts/sync_episodes.py` with the environment variables below. (unconfirmed) (src: `scripts/sync_episodes.py:37-39,47-57`, docs/EPISODE_SYNC.md)
- Environment variables read by `sync_episodes.py`: `YOUTUBE_API_KEY`, `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`; all optional (the parts that need them are skipped). (unconfirmed) (src: `scripts/sync_episodes.py:193-196,343,577-580`)
- In CI those three come from GitHub Actions secrets of the same names. (unconfirmed) (src: `.github/workflows/sync-episodes.yml:32-35`)
- The legacy root scripts (`add_apple_episodes.py`, `apply_full_notes.py`, `backfill.py`, `cleanup.py`, `update_from_youtube.py`) use relative paths (`scripts`, `episodes/...`, `sitemap.xml`) and so only work when run from the repo root. (unconfirmed) (src: `cleanup.py:2,7`, `backfill.py:2,60`)
- The booking Worker is deployed separately with `wrangler deploy` from `cal-worker/`, using the owner's `wrangler login` session. (from docs, unconfirmed) (src: cal-worker/README.md, docs/BOOKING_SYSTEM.md)
- Worker config: `CAL_USERNAME = "the-sunday-draft"`, `CAL_EVENT_SLUG = "record"` as plain vars; secret `CAL_API_KEY` set with `wrangler secret put`, not in any file. (unconfirmed) (src: `cal-worker/wrangler.toml:1-20`)
- Worker name `sundaydraft-cal-proxy`, entry `src/index.js`, compatibility date `2024-09-23`. (unconfirmed) (src: `cal-worker/wrangler.toml:1-3`)

## 3. Structure

- `index.html`, `styles.css`, `script.js`: the homepage, shared stylesheet and shared script. (unconfirmed) (src: `index.html:22,177`)
- `styles.css` holds the colour and font tokens (`--ink`, `--paper`, `--paper-alt`, `--accent`, `--accent-ink`, `--muted`, `--border`, `--serif` Fraunces, `--sans` Inter); pages load it as `styles.css?v=11`. (unconfirmed) (src: `styles.css:1-10`, `index.html:22`)
- `book.html`: the booking page, with its own inline `<style>` and `<script>`. (unconfirmed) (src: `book.html:17-336,434-694`)
- `episodes/`: one generated show-notes page per episode (`episodes/{slug}.html`), the archive page `episodes/index.html`, and the manifest `episodes/episodes.json`. (unconfirmed) (src: `scripts/sync_episodes.py:59-63,1304-1319`)
- At this commit the manifest holds 35 episodes (2026-03-22 to 2026-10-31) and `episodes/` holds 35 episode pages plus `index.html`, with no page missing and no orphan page. (unconfirmed) (src: `episodes/episodes.json`)
- `scripts/sync_episodes.py`: the live automation. (unconfirmed) (src: `.github/workflows/sync-episodes.yml:30-31`)
- `.github/workflows/sync-episodes.yml`: runs the sync and commits its output. (unconfirmed) (src: `.github/workflows/sync-episodes.yml:1-47`)
- `cal-worker/`: the Cloudflare Worker proxying Cal.com (`src/index.js`, `wrangler.toml`, `README.md`). (unconfirmed) (src: `cal-worker/src/index.js:1-36`)
- `assets/`: `logo-wordmark.png`, `favicon.png`, `apple-touch-icon.png`, `og-image.jpg`. (unconfirmed) (src: `index.html:13,17-18,28`)
- `sitemap.xml`, `robots.txt` (allows all, points at the sitemap), `CNAME`. (unconfirmed) (src: `robots.txt:1-4`)
- `docs/EPISODE_SYNC.md`, `docs/BOOKING_SYSTEM.md`, `CLAUDE.md`, `README.md`: project docs. (unconfirmed) (src: README.md)
- Root-level `add_apple_episodes.py`, `apple_full_notes.py`, `apply_full_notes.py`, `backfill.py`, `cleanup.py`, `gen_episodes.py`, `update_from_youtube.py` are described as one-off/legacy scripts, not part of the live automation. (from docs, unconfirmed) (src: CLAUDE.md)
- `.gitignore` excludes `__pycache__/`, compiled Python files, `.wrangler/` and any `cache/` folder. (unconfirmed) (src: `.gitignore:1-10`)

## 4. Features and behaviour

### 4.1 Homepage (`index.html`)

- Sections in order: hero, `#episodes` (Latest episode), `#topics` (What we cover), `#listen`, `#about`, `#newsletter`. (unconfirmed) (src: `index.html:43,56,74,133,145,153`)
- Nav links: Latest, Episodes (`episodes/index.html`), Topics, Listen, About, Newsletter, Book a chat (`book.html`). (unconfirmed) (src: `index.html:29-37`)
- Hero buttons: Subscribe on YouTube (`?sub_confirmation=1`), Watch the latest episode (`#episodes`), Book a conversation (`book.html`). (unconfirmed) (src: `index.html:48-52`)
- "Latest episode" embeds the YouTube playlist `PLCxPsA1wKBkk` as `videoseries`; this iframe is static and not rewritten by the sync script. (unconfirmed) (src: `index.html:61-67`, `scripts/sync_episodes.py:86-89`)
- The blurb above it sits between `<!-- LATEST-BLURB-START -->` and `<!-- LATEST-BLURB-END -->`, and the "Read the full show notes" link follows `<!-- LATEST-LINK-START -->`; both are rewritten by the sync script. (unconfirmed) (src: `index.html:59,69`, `scripts/sync_episodes.py:1057-1067`)
- "What we cover" cards sit between `<!-- TOPICS-GRID-START -->` and `<!-- TOPICS-GRID-END -->`; each card is an `<a class="topic-card">` with a static video link, thumbnail, playlist label, title and a `data-pool` JSON attribute. (unconfirmed) (src: `index.html:78-129`, `scripts/sync_episodes.py:480-484`)
- "Listen everywhere" links to YouTube, Spotify show `2EoiIdSHex4INCZVOmkU1F` and Apple Podcasts id `1887351307`. (unconfirmed) (src: `index.html:137-141`)
- The newsletter section embeds `https://thesundaydraft.substack.com/embed` plus a direct subscribe link. (unconfirmed) (src: `index.html:157-160`)
- Footer links: YouTube, BlueSky, Substack; the year is filled in by `script.js`. (unconfirmed) (src: `index.html:166-175`, `script.js:31`)

### 4.2 `script.js` (all pages)

- Sets `#year` to the current year on every page that loads it. (unconfirmed) (src: `script.js:30-31`)
- On load, for each `.topic-card[data-pool]`, `pickRandomTopicVideo()` picks one pool entry at random and swaps the card's `href`, thumbnail `src` and `h3` text. (unconfirmed) (src: `script.js:38-47`)
- `pickRandomTopicVideo()` returns `null` (card left as rendered) when the JSON is invalid, not an array, or has fewer than 2 entries whose `id` matches `^[A-Za-z0-9_-]{6,20}$` and whose `title` is a string. (unconfirmed) (src: `script.js:8-28`)
- It also exports `pickRandomTopicVideo` via `module.exports` when run under Node, for tests. (unconfirmed) (src: `script.js:50-52`)

### 4.3 Episode pages (`episodes/{slug}.html`) and archive (`episodes/index.html`)

- Episode pages are rendered from `PAGE_TMPL` by `render_episode_page(ep)`: title, meta description, canonical and Open Graph URLs `https://thesundaydraft.com/episodes/{slug}.html`, and a schema.org `PodcastEpisode` JSON-LD block. (unconfirmed) (src: `scripts/sync_episodes.py:767-807,919-1007`)
- The player is chosen in order: Spotify compact embed (height 80) if `spotify_id` is set, else Apple embed (`embed.podcasts.apple.com`, height 175, keeping only the `i=` query) if `apple_url`, else a "Listen on Substack" button if `substack_url`, else no player. (unconfirmed) (src: `scripts/sync_episodes.py:927-972`)
- JSON-LD `associatedMedia.contentUrl` is the chosen player's public URL, or `https://thesundaydraft.com` when there is none. (unconfirmed) (src: `scripts/sync_episodes.py:963-972,802-805`)
- Every page shows "Follow on Spotify" and "Follow on Apple Podcasts" links under the player, whichever player is used. (unconfirmed) (src: `scripts/sync_episodes.py:978-984`)
- Episode pages never embed YouTube video. (unconfirmed) (src: `scripts/sync_episodes.py:919-925`, `episodes/are-we-enabling-ai-to-replace-us.html:67`)
- The eyebrow is `date_display`, plus ` · duration` when a duration exists. (unconfirmed) (src: `scripts/sync_episodes.py:986-988`)
- The body is `content_html` when present, otherwise `<p>` paragraphs from `body_paragraphs`, otherwise `meta_desc`. (unconfirmed) (src: `scripts/sync_episodes.py:990-993`)
- Episode pages and the archive have nav links Latest, Episodes, Listen, About, Newsletter (no Topics, no Book a chat). (unconfirmed) (src: `scripts/sync_episodes.py:814-820,880-886`)
- The archive (`render_index`) lists every manifest entry, newest first, as a link with date, duration, title and `meta_desc`. (unconfirmed) (src: `scripts/sync_episodes.py:1010-1019,1318-1319`)

### 4.4 Booking page (`book.html`)

- Marked `noindex`; canonical `https://thesundaydraft.com/book.html`. (unconfirmed) (src: `book.html:8-9`)
- Talks only to the Worker at `WORKER_BASE_URL = "https://sundaydraft-cal-proxy.raj-a61.workers.dev"`, never to Cal.com directly. (unconfirmed) (src: `book.html:439,500,516,640`)
- Uses the browser's own time zone (`Intl...resolvedOptions().timeZone`, fallback `UTC`) for all requests. (unconfirmed) (src: `book.html:441`)
- Step 1, calendar: starts at the current month; Previous is disabled on the current month; Next is disabled once the view reaches 3 months ahead (`MAX_MONTHS_AHEAD = 3`). (unconfirmed) (src: `book.html:443,447,535-538`)
- Each month load calls `GET /api/availability` from today (or the 1st of the month if later) to the last day of the month; only days with at least one slot are clickable; past days are never clickable. (unconfirmed) (src: `book.html:484-512,547-570`)
- Status line shows "No open times this month." when nothing is free, and a retry message when the request fails. (unconfirmed) (src: `book.html:504-510`)
- Booked markers: one `GET /api/upcoming-bookings` call on load (and after a successful booking) puts a dot and a hover/focus tooltip "Booked: <times>" on each future day with a booking; a failure just shows no markers. (unconfirmed) (src: `book.html:514-531,553-569,661`)
- Step 2: clicking a day lists its slot times as buttons; Step 3: choosing a slot shows a summary and the form. (unconfirmed) (src: `book.html:578-624`)
- Form fields, all `required`: Name, Email (`type=email`), "What is your area of expertise?" (`expertise`), "List any topics you would like to cover." (`notes`). (unconfirmed) (src: `book.html:389-408`)
- Submit sends `POST /api/book` with `{ start, name, email, expertise, notes, timeZone }`; on success it hides the calendar, slot and form panels and shows "You're booked." with the booked date and time. (unconfirmed) (src: `book.html:626-661`)
- On failure it shows the error plus " — pick another time and try again." and reloads the month's availability. (unconfirmed) (src: `book.html:662-666`)
- book.html nav has no Newsletter link. (unconfirmed) (src: `book.html:343-350`)

### 4.5 Cal.com proxy Worker (`cal-worker/src/index.js`)

- `OPTIONS` on any path returns 204 with CORS headers. (unconfirmed) (src: `cal-worker/src/index.js:81-83`)
- Any route other than the three below returns 404 `{ ok: false, error: "Not found" }`. (unconfirmed) (src: `cal-worker/src/index.js:97`)
- `GET /api/availability?start&end&timeZone`: `start` and `end` must match `YYYY-MM-DD` (else 400); `timeZone` defaults to `UTC`; calls Cal.com `GET /v2/slots` with `eventTypeSlug`, `username`, `format=time` and `cal-api-version: 2024-09-04`. (unconfirmed) (src: `cal-worker/src/index.js:101-129,39`)
- It returns `{ ok: true, slots: { "YYYY-MM-DD": [ISO start, ...] } }`, flattened from Cal.com's per-day objects. (unconfirmed) (src: `cal-worker/src/index.js:143-149`)
- `POST /api/book`: rejects with 400 an invalid JSON body, missing `start`, blank `name`, `email` not matching `^[^\s@]+@[^\s@]+\.[^\s@]+$`, blank `expertise`, blank `notes`, or missing `timeZone`. (unconfirmed) (src: `cal-worker/src/index.js:152-186,51`)
- It sends Cal.com `POST /v2/bookings` (`cal-api-version: 2026-02-25`) with `attendee {name, email, timeZone}` (trimmed) and `bookingFieldsResponses { title: expertise, notes: notes }`. (unconfirmed) (src: `cal-worker/src/index.js:188-219,40`)
- On success it returns 201 `{ ok: true, booking: { start, end, uid } }`. (unconfirmed) (src: `cal-worker/src/index.js:236-248`)
- `GET /api/upcoming-bookings`: calls Cal.com `GET /v2/bookings?status=upcoming&sortStart=asc&limit=100` (`cal-api-version: 2026-05-01`), keeps only `accepted` bookings of the `CAL_EVENT_SLUG` event type, and returns at most 20 (`MAX_UPCOMING`) as `{ start, end }` only, sorted by start. (unconfirmed) (src: `cal-worker/src/index.js:251-296,41,52`)
- Field mapping `expertise -> bookingFieldsResponses.title` and `notes -> bookingFieldsResponses.notes` relies on Cal.com's built-in fields being relabelled, not on custom fields. (from docs, unconfirmed) (src: docs/BOOKING_SYSTEM.md)

### 4.6 Episode sync (`scripts/sync_episodes.py`)

Trigger and commit:

- The workflow runs daily at 14:00 UTC, after every GitHub Pages `page_build`, and on manual `workflow_dispatch`. (unconfirmed) (src: `.github/workflows/sync-episodes.yml:3-13`)
- After the script, it runs `git add -A` and, only if something is staged, commits as `github-actions[bot]` with message "Auto-add new episode show notes" and pushes. (unconfirmed) (src: `.github/workflows/sync-episodes.yml:37-47`)

Each run of `main()`, in order:

- Loads `episodes/episodes.json`. (unconfirmed) (src: `scripts/sync_episodes.py:1183-1184`)
- Fetches Apple's iTunes Lookup (`id=1887351307&entity=podcastEpisode&limit=200`) and keeps the `podcastEpisode` results; on any error it logs and continues with an empty list instead of exiting. (unconfirmed) (src: `scripts/sync_episodes.py:81-84,165-174,1206-1210`)
- An Apple episode counts as new only if both its release date and its normalized title (lowercased, quotes/parens removed, whitespace collapsed) are absent from the manifest. (unconfirmed) (src: `scripts/sync_episodes.py:733-742,1195-1216`)
- New episodes are processed oldest first by `sync_new_episodes()`. (unconfirmed) (src: `scripts/sync_episodes.py:1217-1224`)
- Refreshes existing episodes' show notes (`refresh_existing_episodes`, 4.6 below) and rewrites the page of each one that changed. (unconfirmed) (src: `scripts/sync_episodes.py:1234-1239`)
- Writes the manifest when an episode changed or any stored hash moved; rewrites `episodes/index.html` when an episode changed. (unconfirmed) (src: `scripts/sync_episodes.py:1243-1249`)
- Always rewrites the homepage blurb and link from the manifest entry with the latest `iso_date`. (unconfirmed) (src: `scripts/sync_episodes.py:1262-1264`)
- Always attempts the topics-grid update. (unconfirmed) (src: `scripts/sync_episodes.py:1269`)
- Prints "Added N new episode(s). Refreshed M existing episode(s) with changed show notes." (unconfirmed) (src: `scripts/sync_episodes.py:1271`)

New episodes (`sync_new_episodes`):

- Slug: `slugify(trackName)` (lowercase, quotes/parens removed, non-alphanumerics to `-`, max 80 chars); `-2`, `-3`, ... appended on collision with a known slug. (unconfirmed) (src: `scripts/sync_episodes.py:725-730,1276-1283`)
- Fields stored: `slug`, `title` (Apple `trackName`), `meta_desc` (Apple `shortDescription`, else `description`, else title, cut to 250 chars), `date_display` ("Month D, YYYY"), `iso_date`, `duration` ("N min" / "H hr M min" from `trackTimeMillis`), `source: null`, `spotify_id: null`, `apple_url` (`trackViewUrl`), `content_html`. (unconfirmed) (src: `scripts/sync_episodes.py:1285-1300,715-722,759-764`)
- Because `spotify_id` is null, new pages use the Apple embed. (unconfirmed) (src: `scripts/sync_episodes.py:1297,963-966`)
- If `releaseDate` cannot be parsed, `format_date` uses the current UTC date. (unconfirmed) (src: `scripts/sync_episodes.py:759-764`)
- After adding, the manifest is sorted oldest to newest by `iso_date` and the manifest, `episodes/index.html` and `sitemap.xml` are rewritten. (unconfirmed) (src: `scripts/sync_episodes.py:1312-1322`)
- No `apple_desc_hash` is stored at creation, so the same run's refresh step records it. (unconfirmed) (src: `scripts/sync_episodes.py:1289-1300,1137-1161`)

Show-notes HTML (`description_to_html`):

- Removes the Substack footer starting "This is a public episode. If you would like to discuss this with other subscribers". (unconfirmed) (src: `scripts/sync_episodes.py:660-663,671`)
- Line by line, checked in this order: `* ` lines become list items; lines starting with a timestamp followed by a dash (`H:MM -`, `MM:SS –`) become list items; all-caps lines (4-69 chars) or lines ending in `:` (under 70 chars, not starting lowercase) become bold paragraphs; lines matching the CTA pattern (subscribe, follow, watch on, listen on, find us, to hear more, referenced, timestamp(s), a bare time, or certain emoji) are dropped; everything else becomes a `<p>`. (unconfirmed) (src: `scripts/sync_episodes.py:158-162,659,674-694`)
- Consecutive list items are grouped in one `<ul>`. (unconfirmed) (src: `scripts/sync_episodes.py:696-711`)

Refresh of existing episodes (`refresh_existing_episodes`):

- Each manifest entry is matched to an Apple episode by normalized title, else by `iso_date`; unmatched entries are skipped. (unconfirmed) (src: `scripts/sync_episodes.py:1116-1135`)
- The SHA-256 of Apple's raw `description` is compared with the stored `apple_desc_hash`; a change stores the new hash. (unconfirmed) (src: `scripts/sync_episodes.py:262-263,1136-1161`)
- For the entry with the latest `iso_date` only, Spotify's newest episode (by `release_date`, from `/v1/shows/{id}/episodes?market=US&limit=5`) is used when its release date equals the entry's `iso_date`; its raw HTML hash is kept in `spotify_desc_hash`. (unconfirmed) (src: `scripts/sync_episodes.py:212-236,1126-1164`)
- If Apple's hash changed, `content_html` is rebuilt from Apple's text; else if Spotify's hash changed, from Spotify's HTML turned into plain text; else nothing changes. (unconfirmed) (src: `scripts/sync_episodes.py:1166-1171,239-259`)
- The episode is updated only if the new HTML is non-empty and differs; then `meta_desc` is reset from Apple (shortDescription/description/title, 250 chars) and `body_paragraphs` is removed. (unconfirmed) (src: `scripts/sync_episodes.py:1173-1178`)
- The stored `title`, `slug` and `iso_date` are never changed by a refresh. (unconfirmed) (src: `scripts/sync_episodes.py:1173-1178`)

Homepage blurb (`update_homepage`):

- Blurb text is the first `<p>` of `content_html` with tags stripped, else the first `body_paragraphs` entry, else `meta_desc`; the link becomes `episodes/{slug}.html`. (unconfirmed) (src: `scripts/sync_episodes.py:1033-1067`)

Topics grid (`build_topics_grid_html` / `update_topics_grid`):

- Needs `YOUTUBE_API_KEY`; resolves the channel from handle `@TheSundayDraft`, lists all its playlists (paginated), drops `PLCxPsA1wKBkk` (Full Episodes) and `PLVmSsoYIlm7fbnYQh4ZGK8M-l3KNtk1iX` (audio RSS), and orders them newest-created first. (unconfirmed) (src: `scripts/sync_episodes.py:89-103,126,487-551,577-588`)
- Reads the newest Full Episodes video (playlist RSS first, Data API `playlistItems` fallback) as the "latest" video to avoid. (unconfirmed) (src: `scripts/sync_episodes.py:329-355,590-594`)
- Per playlist: lists up to 200 videos, fetches views and durations 50 IDs per call, drops videos of 180 s or less as Shorts (unknown duration is kept), sorts by views, and takes the top 15. (unconfirmed) (src: `scripts/sync_episodes.py:121,358-393,414-471,607`)
- The pool is those candidates not already used by the latest video or an earlier card, cut to `TOPIC_POOL_SIZE = 3`; if none are left, the first 3 candidates are used anyway. (unconfirmed) (src: `scripts/sync_episodes.py:110,601-618`)
- Card label is the playlist title; the static link, thumbnail (`hqdefault.jpg`) and `h3` are the pool's most-viewed video; `data-pool` is HTML-escaped JSON of `{id, title}`. (unconfirmed) (src: `scripts/sync_episodes.py:619-631`)
- Returns `None` and leaves the grid unchanged if the key is missing, the channel or playlist list fails, there are no topic playlists, Full Episodes is unreachable, or any single playlist yields no candidates. (unconfirmed) (src: `scripts/sync_episodes.py:577-610,639-642`)
- If the grid markers are missing in `index.html`, it logs and skips. (unconfirmed) (src: `scripts/sync_episodes.py:644-652`)
- Nothing the script writes to `index.html` may vary between runs unless the underlying data changed; any page-load variety belongs in `script.js`. (from docs, unconfirmed) (src: docs/EPISODE_SYNC.md, CLAUDE.md)

Sitemap (`render_sitemap`):

- Lists `https://thesundaydraft.com/` (priority 1.0), `/episodes/index.html` (0.9) and every episode page (0.8), newest first; `book.html` is not listed. (unconfirmed) (src: `scripts/sync_episodes.py:1022-1030`, `sitemap.xml`)

### 4.7 Legacy scripts (root `*.py`)

- All except `gen_episodes.py` import `scripts/sync_episodes.py` and reuse its `render_episode_page`, `render_index`, `render_sitemap` and `update_homepage`; each rewrites `episodes/episodes.json`, `episodes/index.html`, `sitemap.xml` and the homepage blurb when run. (unconfirmed) (src: `cleanup.py:1-38`, `backfill.py:1-90`, `update_from_youtube.py:1-112`, `add_apple_episodes.py:1-127`, `apply_full_notes.py:1-78`)
- `add_apple_episodes.py`: adds 5 hard-coded early episodes (2026-03-22 to 2026-04-26) if their slugs are absent, then re-renders every episode page. (unconfirmed) (src: `add_apple_episodes.py:5-114`)
- `backfill.py`: adds 3 hard-coded Substack-sourced episodes if absent, turning their HTML into `body_paragraphs` (max 6, footer dropped); writes only the new pages and does not re-sort the manifest. (unconfirmed) (src: `backfill.py:5-90`)
- `update_from_youtube.py`: sets `video_id`, dates and `source` for 12 hard-coded slugs from YouTube timestamps, adds 2 YouTube-only episodes, and re-renders every page. (unconfirmed) (src: `update_from_youtube.py:12-95`)
- `cleanup.py`: removes the slugs `the-collapse-of-diplomacy-is-it-dead` and `surviving-hardest-days-everest-base-camp-part-2` from the manifest and deletes (or blanks) their pages. (unconfirmed) (src: `cleanup.py:5-23`)
- `apply_full_notes.py`: replaces `content_html` from the `RAW` dict in `apple_full_notes.py` (20 slugs) and re-renders every page; it has its own copy of the HTML rules without the CTA filter. (unconfirmed) (src: `apply_full_notes.py:9-65`, `apple_full_notes.py:9`)
- `gen_episodes.py`: standalone (no import); writes 12 hard-coded episode pages with an older template (Spotify embed height 152, `styles.css?v=7`) and overwrites `episodes/index.html` with only those 12. (unconfirmed) (src: `gen_episodes.py:4,35-127,128-250,256-260,332-333`)

## 5. Data and storage

- `episodes/episodes.json`: a JSON array sorted oldest to newest by `iso_date`, written with `indent=2`, `ensure_ascii=False` and a trailing newline. (unconfirmed) (src: `scripts/sync_episodes.py:1312-1316`)
- Manifest fields: `slug`, `title`, `meta_desc`, `date_display`, `iso_date` (`YYYY-MM-DD`), `duration`, `source` (`null`/`spotify`/`youtube` today), `spotify_id`, `content_html`, `apple_desc_hash`; optional `apple_url`, `substack_url`, `spotify_desc_hash`, `body_paragraphs`. (unconfirmed) (src: `episodes/episodes.json`, `scripts/sync_episodes.py:1289-1300,1160-1164`)
- At this commit all 35 entries have `apple_desc_hash`, 1 has `spotify_desc_hash`, 12 have `spotify_id`, 21 `apple_url`, 4 `substack_url`. (unconfirmed) (src: `episodes/episodes.json`)
- `source` is stored but not read by `render_episode_page`. (unconfirmed) (src: `scripts/sync_episodes.py:919-1007`)
- Generated files written by the sync: `episodes/{slug}.html`, `episodes/index.html`, `episodes/episodes.json`, `sitemap.xml`, and the three marker regions of `index.html`. (unconfirmed) (src: `scripts/sync_episodes.py:654-655,1069-1070,1237-1249,1304-1322`)
- The Worker stores nothing; bookings live in Cal.com. (unconfirmed) (src: `cal-worker/src/index.js:101-296`)
- No browser storage (cookies, localStorage) is used by `script.js` or `book.html`. (unconfirmed) (src: `script.js:1-52`, `book.html:434-694`)

## 6. External services

- Apple iTunes Lookup API: episode list, text, dates, durations and Apple URLs; no credentials; a failure means no new episodes and no refresh that run. (unconfirmed) (src: `scripts/sync_episodes.py:81-84,165-174,1206-1210`)
- Spotify Web API (client-credentials token from `accounts.spotify.com/api/token`, then show episodes): newest episode's text only; needs `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET`; any failure returns `None` and the Spotify check is skipped. (unconfirmed) (src: `scripts/sync_episodes.py:137-144,186-236`)
- YouTube playlist RSS (`/feeds/videos.xml?playlist_id=`): no key; used for the Full Episodes newest video; failure returns `[]`. (unconfirmed) (src: `scripts/sync_episodes.py:266-288`)
- YouTube Data API v3 (`channels`, `playlists`, `playlistItems`, `videos`): needs `YOUTUBE_API_KEY` (sent as the `key` query parameter); failures skip the topics-grid update for that run. (unconfirmed) (src: `scripts/sync_episodes.py:291-326,358-551`)
- All sync HTTP requests send a desktop Chrome User-Agent and a 30 s timeout. (unconfirmed) (src: `scripts/sync_episodes.py:152-156,171-172`)
- The show's Substack RSS feed is no longer fetched, because Substack blocks GitHub Actions runner IPs. (from docs, unconfirmed) (src: `scripts/sync_episodes.py:72-80`, docs/EPISODE_SYNC.md)
- Cal.com API v2 (`https://api.cal.com`): slots, bookings, booking list, with `Authorization: Bearer CAL_API_KEY`; a network error returns 502 "Could not reach Cal.com"; a Cal.com error returns Cal.com's status (or 502) with its message. (unconfirmed) (src: `cal-worker/src/index.js:38,122-141,209-234,257-276,299-305`)
- Page embeds loaded by visitors' browsers: YouTube (playlist iframe, thumbnails from `i.ytimg.com`), Spotify and Apple Podcasts players, the Substack subscribe iframe, Google Fonts (Fraunces, Inter). (unconfirmed) (src: `index.html:21,61-67,158`, `scripts/sync_episodes.py:932,957`)
- GitHub Pages hosts the site; GitHub Actions runs the sync with `contents: write`. (unconfirmed) (src: `.github/workflows/sync-episodes.yml:15-16`)

## 7. Rules and constraints

- Secrets (`YOUTUBE_API_KEY`, `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`, `CAL_API_KEY`) live only in GitHub Actions secrets or Cloudflare secrets, never in the repo or chat. (from docs, unconfirmed) (src: CLAUDE.md)
- `CAL_API_KEY` is only used inside the Worker and never sent to the browser. (unconfirmed) (src: `cal-worker/src/index.js:5-11,126,214,261`)
- `/api/upcoming-bookings` must return only `start` and `end`, never attendee data. (unconfirmed) (src: `cal-worker/src/index.js:278-292`)
- The Worker sets `Access-Control-Allow-Origin` only for `https://thesundaydraft.com` and `https://www.thesundaydraft.com`; it does not reject requests from other origins or non-browser clients. (unconfirmed) (src: `cal-worker/src/index.js:45-65`)
- Raj runs `git add`/`commit`/`push` and `wrangler deploy` himself; nobody runs them on his behalf. (from docs, unconfirmed) (src: CLAUDE.md)
- Before pushing, fetch `origin/main` and merge first, because the workflow pushes its own commits at any time. (from docs, unconfirmed) (src: CLAUDE.md)
- Hand edits to `index.html` must stay outside the three marker regions. (from docs, unconfirmed) (src: docs/EPISODE_SYNC.md)
- Never live-test `POST /api/book` against production; it creates a real booking. (from docs, unconfirmed) (src: CLAUDE.md, docs/BOOKING_SYSTEM.md)
- If the Cal.com intake form changes, `book.html` and `handleBook()` must be updated by hand, and the Worker redeployed alongside the page. (from docs, unconfirmed) (src: docs/BOOKING_SYSTEM.md)
- The topics grid is all-or-nothing: no partial grid is ever written. (unconfirmed) (src: `scripts/sync_episodes.py:571-576,639-642`)
- `script.js` only builds topic-card URLs from IDs that match `^[A-Za-z0-9_-]{6,20}$`. (unconfirmed) (src: `script.js:21-24,42-44`)
- Apple titles, descriptions and Spotify text are inserted into the generated HTML without HTML escaping (only the `data-pool` JSON and topic labels/titles are escaped). (unconfirmed) (src: `scripts/sync_episodes.py:674-711,995-1007,1057-1061,620-629`)

## 8. Open questions

1. Schedule in docs differs from code: README says the sync runs "every Monday at 14:00 UTC", and CLAUDE.md and EPISODE_SYNC.md say weekly; code differs: the workflow runs daily (`0 14 * * *`, changed 2026-11-05). Update the docs? (src: README.md, `.github/workflows/sync-episodes.yml:4-7`)
2. README's description of the sync is out of date: it says new episodes come from the "Full Episodes" YouTube playlist RSS and pages get a YouTube embed. Code differs: episodes come from Apple's iTunes Lookup and episode pages have no YouTube embed. (src: README.md, `scripts/sync_episodes.py:1206-1224,919-925`)
3. README says timestamp lines are filtered out of show notes. Code differs: lines like `12:30 – Intro` become list items; only a bare time without a following dash is dropped. Which is intended? (src: README.md, `scripts/sync_episodes.py:659,680-681`)
4. The CTA filter runs after the heading check, so lines like "Timestamps:" or "Referenced in this episode:" are kept as bold headings rather than dropped. Intended? (src: `scripts/sync_episodes.py:682-692`)
5. The topics grid is ranked by live view counts, so a change in ranking gives a commit, which triggers `page_build`, which reruns the sync. Daily churn commits are possible, and a fresh rerun can reorder again if counts moved in between. Is this acceptable, given the 2026-09-24 loop incident? (src: `scripts/sync_episodes.py:470,607-619`, `.github/workflows/sync-episodes.yml:12`, docs/EPISODE_SYNC.md)
6. An Apple episode is skipped as "already known" if either its date or its title matches an existing entry, so a second episode released on the same date as an existing one would never be added. Is this intended? (src: `scripts/sync_episodes.py:1212-1216`)
7. Apple and Spotify text (titles, `meta_desc` in `content="..."` attributes, show notes, homepage blurb) goes into HTML unescaped. A `"` or `<` in a title or description would break the markup. Is trusting this text intended? (src: `scripts/sync_episodes.py:772-773,935,993-1007,1057-1061`)
8. When Spotify's text wins a refresh, `meta_desc` is still reset from Apple's text. Intended? (src: `scripts/sync_episodes.py:1168-1176`)
9. If Apple's `releaseDate` cannot be parsed, a new episode gets the run's date as its date. Intended, or should it be skipped? (src: `scripts/sync_episodes.py:759-764`)
10. The comment at `scripts/sync_episodes.py:95-99` says each topic card shows "the latest video from that playlist". Code differs: the cards use the most-viewed videos. Update the comment? (src: `scripts/sync_episodes.py:95-99,450-471`)
11. BOOKING_SYSTEM.md says the routes "enforce CORS" to the two site origins. Code differs: that only limits browsers; `POST /api/book` and `/api/upcoming-bookings` accept any non-browser caller, with no rate limit. Acceptable? (src: docs/BOOKING_SYSTEM.md, `cal-worker/src/index.js:54-65,77-98`)
12. `/api/upcoming-bookings` returns at most the first 20 upcoming bookings, while `book.html` lets visitors browse up to 3 months ahead, so later bookings get no "booked" marker. Is 20 enough? (src: `cal-worker/src/index.js:52,294`, `book.html:443`)
13. When Cal.com answers HTTP 200 but without `status: "success"`, the Worker returns HTTP 200 with `ok: false`. `book.html` handles this; is it intended? (src: `cal-worker/src/index.js:135-141`)
14. Nav menus differ: episode and archive pages have no Topics or Book a chat link, and `book.html` has no Newsletter link. Intended? (src: `scripts/sync_episodes.py:814-820`, `book.html:343-350`, `index.html:29-37`)
15. The legacy root scripts still rewrite the manifest, all pages and the homepage if run. `gen_episodes.py` would replace `episodes/index.html` with a 12-episode list, and `update_from_youtube.py` would re-add `video_id` fields that the current manifest no longer has. Keep them, or remove them? (src: `gen_episodes.py:332-333`, `update_from_youtube.py:35`, CLAUDE.md)
16. `apple_full_notes.py`'s `RAW["why-socialism-struggles"]` contains Meenu Batra text after the socialism synopsis; the live page does not. Is this stale legacy data? (src: `apple_full_notes.py`, `episodes/why-socialism-struggles.html`)
17. The working tree has an untracked `.github/workflows/sync-episodes.yml.bak_20261105_221900` (the old weekly cron) and a modified `.DS_Store`. Are these leftovers to delete? (src: git status)
18. `source` is stored in the manifest but no current code reads it. Is it still needed? (src: `scripts/sync_episodes.py:1296`, `episodes/episodes.json`)
