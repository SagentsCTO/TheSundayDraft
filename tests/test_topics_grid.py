"""Offline tests for the homepage "What we cover" grid in scripts/sync_episodes.py.

No network or API key needed: every function that calls YouTube is replaced
with fake data. Run from the repo root:

    python3 tests/test_topics_grid.py

Prints "ALL OK" on success; any failure stops with an AssertionError.
"""
import html
import importlib.util
import io
import json
import os
import re

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_module():
    spec = importlib.util.spec_from_file_location(
        "sync_episodes", os.path.join(REPO, "scripts", "sync_episodes.py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.os.environ["YOUTUBE_API_KEY"] = "fake-key-for-test"
    return mod


# Fake channel. The order playlists were CREATED in is deliberately the
# opposite of the order their newest videos were UPLOADED in.
PLAYLISTS = [
    {"id": "PL_A", "title": "Alpha", "published": "2026-12-01T00:00:00Z"},
    {"id": "PL_B", "title": 'Bravo & "Co"', "published": "2026-06-01T00:00:00Z"},
    {"id": "PL_C", "title": "Charlie", "published": "2026-01-01T00:00:00Z"},
    {"id": "PL_S", "title": "Shorts only", "published": "2026-11-01T00:00:00Z"},
]
# (video_id, title, upload date). PL_B lists b1 twice, like a video added
# to a playlist two times.
VIDEOS = {
    "PL_A": [("a1", "A one", "2026-03-01T00:00:00Z"), ("a2", "A two", "2026-04-01T00:00:00Z")],
    "PL_B": [
        ("b1", "B one", "2026-08-01T00:00:00Z"),
        ("b1", "B one", "2026-08-01T00:00:00Z"),
        ("b2", "B's two", "2026-05-01T00:00:00Z"),
        ("b3", "B three", "2026-02-01T00:00:00Z"),
    ],
    "PL_C": [
        ("c1", "C old hit", "2025-01-01T00:00:00Z"),
        ("c2", "C fresh", "2026-12-10T00:00:00Z"),
        ("c3", "C mid", "2026-02-01T00:00:00Z"),
        ("c4", "C four", "2026-01-01T00:00:00Z"),
    ],
    "PL_S": [("s1", "A Short", "2026-12-12T00:00:00Z")],
}
VIEWS = {"a1": 50, "a2": 10, "b1": 500, "b2": 100, "b3": 5,
         "c1": 9000, "c2": 1, "c3": 30, "c4": 20, "s1": 99999}
DURATION = {vid: 600 for vid in VIEWS}
DURATION["s1"] = 30  # a Short: never shown, and its date must not count


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def fake_playlist_items_urlopen(req, timeout=30):
    """Stands in for urllib's urlopen for playlistItems.list calls, so the
    REAL fetch_playlist_video_ids_api() (including its de-dupe and date
    parsing) is exercised."""
    url = req.full_url
    pid = re.search(r"playlistId=([^&]+)", url).group(1)
    items = [
        {
            "snippet": {"title": t, "publishedAt": "2000-01-01T00:00:00Z"},
            "contentDetails": {"videoId": vid, "videoPublishedAt": p},
        }
        for vid, t, p in VIDEOS[pid]
    ]
    return FakeResponse(json.dumps({"items": items}).encode("utf-8"))


def install_fakes(mod):
    mod.fetch_channel_playlists = lambda api_key: [dict(p) for p in PLAYLISTS]
    mod.fetch_playlist_entries = lambda playlist_id, limit=5: [{"video_id": "latest_ep"}]
    mod.urllib.request.urlopen = fake_playlist_items_urlopen
    mod.fetch_video_stats = lambda ids, api_key: {
        i: {"views": VIEWS[i], "duration_seconds": DURATION[i]} for i in ids
    }


def cards(grid):
    labels = re.findall(r'<span class="topic-label">(.*?)</span>', grid)
    hrefs = re.findall(r'class="topic-card" href="https://www.youtube.com/watch\?v=([^"]+)"', grid)
    pools = [json.loads(html.unescape(p)) for p in re.findall(r'data-pool="([^"]*)"', grid)]
    return labels, hrefs, pools


def main():
    mod = load_module()
    install_fakes(mod)

    grid = mod.build_topics_grid_html()
    assert grid is not None, "grid should build"

    # 1. Same input, same output (the auto-commit-loop rule).
    assert mod.build_topics_grid_html() == grid, "output is not deterministic"

    labels, hrefs, pools = cards(grid)

    # 2. Order: newest upload first (C: Dec 10, B: Aug 1, A: Apr 1).
    #    The Shorts-only playlist is skipped and its newer date ignored.
    assert labels == ["Charlie", "Bravo &amp; &quot;Co&quot;", "Alpha"], labels

    # 3. What each card SHOWS is unchanged: most-viewed first, not newest.
    assert hrefs == ["c1", "b1", "a1"], hrefs
    assert [v["id"] for v in pools[0]] == ["c1", "c3", "c4"], pools[0]

    # 4. No video appears twice in one card's pool (b1 was listed twice).
    for pool in pools:
        ids = [v["id"] for v in pool]
        assert len(ids) == len(set(ids)), ids
    assert [v["id"] for v in pools[1]] == ["b1", "b2", "b3"], pools[1]

    # 5. Ties on upload date fall back to playlist creation date, deterministically.
    VIDEOS["PL_A"][1] = ("a2", "A two", "2026-12-10T00:00:00Z")  # same date as C's newest
    labels_tie, _, _ = cards(mod.build_topics_grid_html())
    assert labels_tie[:2] == ["Alpha", "Charlie"], labels_tie  # A was created later
    VIDEOS["PL_A"][1] = ("a2", "A two", "2026-04-01T00:00:00Z")

    # 6. A playlist that fails to load still aborts the whole grid.
    real_urlopen = mod.urllib.request.urlopen

    def failing(req, timeout=30):
        if "PL_B" in req.full_url:
            raise OSError("network down")
        return real_urlopen(req, timeout)

    mod.urllib.request.urlopen = failing
    assert mod.build_topics_grid_html() is None, "load failure must abort the grid"

    print("ALL OK")


if __name__ == "__main__":
    main()
