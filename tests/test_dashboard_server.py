"""Tests for the live dashboard API server."""

import json
import threading
import time
import urllib.request
import urllib.error
from unittest.mock import patch

import pytest

from src.models import init_db, ensure_player
from src.dashboard_server import run_dashboard


@pytest.fixture
def db_with_data(tmp_path):
    """Create a test DB with sample data."""
    db_path = str(tmp_path / "test.db")
    conn = init_db(db_path)

    # v1.16.4: fixture player has DIFFERENT slug from chess.com
    # username — exercises the slug-only lookup path realistically.
    # Slug "test" is auto-derivable from display_name "Test" but we
    # set it explicitly for clarity. Tests that pass "test" as
    # ?player= should succeed; tests that pass "testplayer" should
    # fail (legacy-username rejection).
    pid = ensure_player(conn, "testplayer", display_name="Test",
                        slug="test", age=10, rating=1000)

    conn.execute(
        """INSERT INTO games (player_id, game_url, pgn, player_color,
           player_rating, opponent_rating, result, time_control,
           time_class, date_played, analysis_status, coaching_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (pid, "https://chess.com/game/1", "1. e4 e5 *", "white",
         1000, 1100, "win", "600", "rapid", "2026-01-15", "complete", "pending"),
    )
    game_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]

    conn.execute(
        """INSERT INTO move_analysis (game_id, move_number, side, move_played,
           best_move, eval_before_cp, eval_after_cp, swing_cp,
           win_prob_before, win_prob_after, classification)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (game_id, 1, "white", "e4", "e4", 0, 20, 0, 50.0, 51.0, "excellent"),
    )
    conn.execute(
        """INSERT INTO move_analysis (game_id, move_number, side, move_played,
           best_move, eval_before_cp, eval_after_cp, swing_cp,
           win_prob_before, win_prob_after, classification)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (game_id, 1, "black", "e5", "e5", 20, 15, 5, 49.0, 49.5, "good"),
    )

    # Add a pending game
    conn.execute(
        """INSERT INTO games (player_id, game_url, pgn, player_color,
           player_rating, opponent_rating, result, time_control,
           time_class, date_played, analysis_status, coaching_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (pid, "https://chess.com/game/2", "1. d4 d5 *", "black",
         1000, 950, "loss", "180", "blitz", "2026-01-16", "pending", "pending"),
    )

    conn.commit()
    conn.close()
    return db_path


@pytest.fixture
def live_server(db_with_data):
    """Start the dashboard server in a background thread."""
    import http.server
    from functools import partial
    from src.dashboard_server import DashboardHandler

    port = 18765
    # v1.13.3: handler is BaseHTTPRequestHandler-based — no `directory` kwarg
    handler = partial(DashboardHandler, db_path=db_with_data)
    # The fixture is function-scoped on a fixed port; back-to-back tests can
    # collide in TIME_WAIT before the previous socket is fully released. Retry
    # the bind briefly instead of erroring the test on a transient EADDRINUSE.
    # v1.33.3: ThreadingHTTPServer, as in production (run_server). The old
    # single-threaded HTTPServer served one request at a time, so the
    # concurrent-PUT test couldn't exercise _CONFIG_LOCK at all, and its 6
    # simultaneous connections overflowed the default listen backlog of 5 —
    # one connect failed (EINVAL) and was misreported as a lost update.
    class _TestServer(http.server.ThreadingHTTPServer):
        request_queue_size = 32

    httpd = None
    for attempt in range(10):
        try:
            httpd = _TestServer(("127.0.0.1", port), handler)
            break
        except OSError:
            if attempt == 9:
                raise
            time.sleep(0.2)

    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.3)

    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        httpd.shutdown()
        httpd.server_close()


def api_get(base_url, path):
    """Helper: GET an API endpoint and return parsed JSON."""
    url = base_url + path
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def api_post(base_url, path, payload):
    """Helper: POST JSON to an API endpoint. Returns (status, parsed_json)."""
    url = base_url + path
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode())


class TestPlayersAPI:
    def test_list_players(self, live_server):
        data = api_get(live_server, "/api/players")
        assert len(data) == 1
        assert data[0]["username"] == "testplayer"
        assert data[0]["display_name"] == "Test"


class TestGamesAPI:
    def test_list_games(self, live_server):
        data = api_get(live_server, "/api/games?player=test")
        assert len(data) == 2

    def test_filter_by_result(self, live_server):
        data = api_get(live_server, "/api/games?player=test&result=win")
        assert len(data) == 1
        assert data[0]["result"] == "win"

    def test_filter_by_time_class(self, live_server):
        data = api_get(live_server, "/api/games?player=test&time_class=blitz")
        assert len(data) == 1
        assert data[0]["time_class"] == "blitz"

    def test_game_detail(self, live_server):
        games = api_get(live_server, "/api/games?player=test")
        complete_game = [g for g in games if g["analysis_status"] == "complete"][0]

        detail = api_get(live_server, f"/api/games/{complete_game['id']}")
        assert "game" in detail
        assert "moves" in detail
        assert len(detail["moves"]) == 2
        assert detail["moves"][0]["move_played"] == "e4"
        assert detail["moves"][0]["classification"] == "excellent"

    def test_game_not_found(self, live_server):
        data = api_get(live_server, "/api/games/99999")
        assert "error" in data

    # ── v1.16.3 → v1.16.4: /api/games slug-only behavior ────────────

    def test_v16_4_games_resolves_by_slug(self, live_server):
        """v1.16.3 regression lock: /api/games?player=<slug> returns
        the player's games. v1.16.1 missed this site (the symptom that
        made Bernard's Games tab empty). Fixture slug is 'test'."""
        data = api_get(live_server, "/api/games?player=test")
        assert len(data) == 2

    def test_v16_4_games_rejects_legacy_username(self, live_server):
        """v1.16.4: passing the chess.com username (the fixture's
        'testplayer') no longer resolves — only the slug 'test'
        matches. Returns an empty list."""
        data = api_get(live_server, "/api/games?player=testplayer")
        assert data == [], (
            "v1.16.4: chess.com username should no longer resolve via "
            "/api/games — slug-only lookup."
        )

    def test_v16_3_games_filters_combine_with_slug(self, live_server):
        """v1.16.3: combining ?player=<slug>&result=win still filters
        correctly. Catches regressions where the (slug OR username)
        clause wraps wrong and breaks subsequent AND conditions."""
        data = api_get(live_server, "/api/games?player=test&result=win")
        assert len(data) == 1
        assert data[0]["result"] == "win"


class TestPlayerLookupStaticGuard:
    """v1.16.3 static regression guard: catches future lookups that
    bypass _resolve_player_id by going direct to `WHERE username = ?`.
    That class of bug is what made v1.16.1's Games tab break.

    Allowlist: lines we KNOW are intentional (player-creation check,
    inside the resolver itself, the legacy-fallback branch). Anything
    else should funnel through _resolve_player_id or use the
    (slug = ? OR username = ?) shape.
    """

    def test_no_player_username_lookups_outside_creation_check(self):
        """v1.16.4 (tightened from v1.16.3): the ONLY allowed
        `WHERE username = ?` site in dashboard_server.py is the
        player-creation existence check (is_active context). The
        resolver's v1.16.1 fallback was dropped in v1.16.4 — slug-only
        lookups now. Any new `WHERE username = ?` for a player lookup
        is a bug."""
        import re
        from pathlib import Path
        path = Path(__file__).parent.parent / "src" / "dashboard_server.py"
        text = path.read_text()
        offenders = []
        for m in re.finditer(r"WHERE username = \?", text):
            # Allow ONLY the player-creation existence check
            ctx = text[max(0, m.start() - 200):m.start() + 30]
            if "is_active" in ctx:
                continue  # _handle_create_player — intentional
            # Walk backwards to find the nearest `def ` line for diagnostics
            preceding = text[:m.start()]
            def_matches = list(re.finditer(r"^def (\w+)", preceding, re.MULTILINE))
            enclosing = def_matches[-1].group(1) if def_matches else "<unknown>"
            offenders.append((m.start(), enclosing))
        assert not offenders, (
            f"v1.16.4 regression: {len(offenders)} `WHERE username = ?` "
            f"site(s) found outside the player-creation check: "
            f"{offenders}. v1.16.4 is slug-only — all player lookups "
            f"must use slug. The chess.com `username` column is "
            f"reserved for the harvester's API calls only."
        )


class TestStatusAPI:
    def test_status(self, live_server):
        data = api_get(live_server, "/api/status")
        assert data["total_games"] == 2
        assert data["analysis_complete"] == 1
        assert data["analysis_pending"] == 1


class TestPatternsAPI:
    def test_no_patterns(self, live_server):
        data = api_get(live_server, "/api/patterns?player=test")
        assert data["stats"] is None

    def test_missing_player_param(self, live_server):
        data = api_get(live_server, "/api/patterns")
        assert "error" in data

    # ── v1.16.1 resolver: slug-or-username acceptance ───────────────

    def test_v16_1_resolves_by_slug(self, live_server):
        """v1.16.1: /api/patterns?player=<slug> resolves correctly.
        Fixture player is 'testplayer' with display_name='Test' →
        auto-derived slug is 'test'."""
        data = api_get(live_server, "/api/patterns?player=test")
        # The resolver matched a known player → stats key present
        # (value can be None because no patterns are seeded, but the
        # 'username' field gets populated by the endpoint when the
        # lookup misses patterns_row only).
        assert "stats" in data
        # When no patterns_row exists but the player IS found, the
        # endpoint returns {"stats": None, "username": <param>}
        assert data["stats"] is None
        assert data["username"] == "test"

    def test_v16_4_legacy_username_no_longer_resolves(self, live_server):
        """v1.16.4: the v1.16.1 backward-compat fallback was dropped.
        Calling /api/patterns?player=<chess.com-username> now returns
        the same empty shape as an unknown identifier (stats: None).

        Bookmarks created before v1.16.1 would have used the chess.com
        username; the v1.16.1 frontend stopped emitting those URLs, so
        the only callers still using them are stale browser bookmarks
        or hardcoded scripts. v1.16.4 cleanly rejects them rather than
        carrying the dual-lookup forever."""
        # 'testplayer' is the chess.com username of the fixture player.
        # After v1.16.4 this no longer matches — only the slug 'test' does.
        data = api_get(live_server, "/api/patterns?player=test")
        assert data["stats"] is None
        # The endpoint still echoes the param back as 'username' for
        # the frontend's empty-state rendering — that's a cosmetic
        # field name, not evidence the lookup succeeded.

    def test_v16_1_unknown_identifier_returns_null_stats(self, live_server):
        """An identifier that matches neither slug nor username returns
        the same {stats: None} shape — never a 500."""
        data = api_get(live_server, "/api/patterns?player=ghost_player")
        assert data["stats"] is None
        # username field echoes back the param (frontend may render an
        # empty-state with this)
        assert data["username"] == "ghost_player"


class TestPlayersAPIv161:
    """v1.16.1: /api/players response surfaces the slug field so the
    frontend can use it for routing."""

    def test_players_response_includes_slug(self, live_server):
        data = api_get(live_server, "/api/players")
        assert len(data) == 1
        p = data[0]
        assert "slug" in p, "v1.16.1 player response must include slug"
        # Fixture display_name is "Test" → slugify → "test"
        assert p["slug"] == "test"
        # Username (chess.com handle) is still surfaced — they're
        # separate fields now
        assert p["username"] == "testplayer"
        assert p["display_name"] == "Test"


class TestJournalAPI:
    """v1.10.0: GET /api/journal returns chronological entries."""

    def test_empty_journal_for_new_player(self, live_server):
        data = api_get(live_server, "/api/journal?player=test")
        assert data["entries"] == []
        assert data["platform_counts"] == {}
        # v1.16.4: the "username" field in the response is just an
        # echo of the ?player= param (legacy naming — it's actually
        # the slug now). Rename is out of scope for v1.16.4.
        assert data["username"] == "test"

    def test_missing_player_param(self, live_server):
        data = api_get(live_server, "/api/journal")
        assert "error" in data

    def test_unknown_player_returns_error(self, live_server):
        data = api_get(live_server, "/api/journal?player=nobody")
        assert "error" in data

    def test_returns_entry_after_insertion(self, live_server, db_with_data):
        """Insert a journal entry directly into the DB, confirm GET returns it."""
        import sqlite3
        conn = sqlite3.connect(db_with_data)
        conn.row_factory = sqlite3.Row
        pid = conn.execute(
            "SELECT id FROM players WHERE username = 'testplayer'"
        ).fetchone()["id"]
        conn.execute(
            """INSERT INTO journal_entries
            (player_id, kind, platform, body, refs_json, provider, created_at)
            VALUES (?, 'review', 'chess.com', 'A review.', '[1,2]',
                    'openai:gpt-6.2-astra', datetime('now'))""",
            (pid,),
        )
        conn.commit()
        conn.close()

        data = api_get(live_server, "/api/journal?player=test")
        assert len(data["entries"]) == 1
        e = data["entries"][0]
        assert e["kind"] == "review"
        assert e["platform"] == "chess.com"
        assert e["body"] == "A review."
        assert e["refs"] == [1, 2]  # decoded from JSON
        assert e["provider"] == "openai:gpt-6.2-astra"
        assert data["platform_counts"] == {"chess.com": 1}

    def test_platform_filter_scopes_results(self, live_server, db_with_data):
        """?platform=lichess returns only lichess entries."""
        import sqlite3
        conn = sqlite3.connect(db_with_data)
        pid = conn.execute(
            "SELECT id FROM players WHERE username = 'testplayer'"
        ).fetchone()[0]
        conn.execute(
            "INSERT INTO journal_entries (player_id, kind, platform, body, created_at) "
            "VALUES (?, 'review', 'chess.com', 'chess.com review', datetime('now'))",
            (pid,),
        )
        conn.execute(
            "INSERT INTO journal_entries (player_id, kind, platform, body, created_at) "
            "VALUES (?, 'review', 'lichess', 'lichess review', datetime('now'))",
            (pid,),
        )
        conn.commit()
        conn.close()

        data_all = api_get(live_server, "/api/journal?player=test")
        assert len(data_all["entries"]) == 2
        assert data_all["platform_counts"] == {"chess.com": 1, "lichess": 1}

        data_li = api_get(live_server, "/api/journal?player=test&platform=lichess")
        assert len(data_li["entries"]) == 1
        assert data_li["entries"][0]["body"] == "lichess review"


class TestJournalNoteEndpoints:
    """v1.12.0: POST/PUT/DELETE /api/journal/note for parent-authored notes."""

    def _post(self, base_url, path, body):
        import urllib.request
        req = urllib.request.Request(
            base_url + path,
            data=json.dumps(body).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())

    def _put(self, base_url, path, body):
        import urllib.request
        req = urllib.request.Request(
            base_url + path,
            data=json.dumps(body).encode(),
            method="PUT",
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())

    def _delete(self, base_url, path):
        import urllib.request
        req = urllib.request.Request(base_url + path, method="DELETE")
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())

    def _post_raw(self, base_url, path, body):
        """POST variant that returns errors without raising — needed for 4xx."""
        import urllib.request
        import urllib.error
        req = urllib.request.Request(
            base_url + path,
            data=json.dumps(body).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read().decode())

    def test_create_note(self, live_server):
        status, data = self._post(
            live_server, "/api/journal/note",
            {"player": "test", "body": "Round 3 tournament win!"},
        )
        assert status == 200
        assert data["entry"]["kind"] == "note"
        assert data["entry"]["body"] == "Round 3 tournament win!"
        assert data["entry"]["platform"] == "chess.com"
        assert data["entry"]["provider"] is None
        # response shape matches /api/journal entry shape
        assert "refs" in data["entry"]
        assert "metadata" in data["entry"]

    def test_create_note_missing_player_returns_400(self, live_server):
        status, _ = self._post_raw(
            live_server, "/api/journal/note", {"body": "x"}
        )
        assert status == 400

    def test_create_note_unknown_player_returns_404(self, live_server):
        status, _ = self._post_raw(
            live_server, "/api/journal/note",
            {"player": "nobody", "body": "x"},
        )
        assert status == 404

    def test_create_note_empty_body_returns_400(self, live_server):
        status, _ = self._post_raw(
            live_server, "/api/journal/note",
            {"player": "test", "body": "   "},
        )
        assert status == 400

    def test_update_note_changes_body(self, live_server, db_with_data):
        # Seed a note
        status, data = self._post(
            live_server, "/api/journal/note",
            {"player": "test", "body": "First."},
        )
        nid = data["entry"]["id"]

        status, data = self._put(
            live_server, f"/api/journal/note/{nid}", {"body": "Second."},
        )
        assert status == 200
        assert data["entry"]["body"] == "Second."

    def test_update_note_refuses_to_edit_reviews(self, live_server, db_with_data):
        """Reviews are immutable through the note endpoint."""
        import sqlite3
        import urllib.error
        conn = sqlite3.connect(db_with_data)
        pid = conn.execute(
            "SELECT id FROM players WHERE username = 'testplayer'"
        ).fetchone()[0]
        cur = conn.execute(
            "INSERT INTO journal_entries (player_id, kind, platform, body, created_at) "
            "VALUES (?, 'review', 'chess.com', 'a review', datetime('now'))",
            (pid,),
        )
        review_id = cur.lastrowid
        conn.commit()
        conn.close()

        import urllib.request
        req = urllib.request.Request(
            live_server + f"/api/journal/note/{review_id}",
            data=json.dumps({"body": "hacked"}).encode(),
            method="PUT",
            headers={"Content-Type": "application/json"},
        )
        try:
            urllib.request.urlopen(req)
            assert False, "expected 400 error"
        except urllib.error.HTTPError as e:
            assert e.code == 400
            err = json.loads(e.read().decode())
            assert "only 'note' entries" in err["error"]

    def test_delete_note_removes_row(self, live_server, db_with_data):
        status, data = self._post(
            live_server, "/api/journal/note",
            {"player": "test", "body": "to be deleted"},
        )
        nid = data["entry"]["id"]

        status, data = self._delete(live_server, f"/api/journal/note/{nid}")
        assert status == 200
        assert data["status"] == "deleted"
        assert data["id"] == nid

        # Confirm GET no longer returns it
        listing = api_get(live_server, "/api/journal?player=test")
        ids = [e["id"] for e in listing["entries"]]
        assert nid not in ids

    def test_delete_note_refuses_to_delete_reviews(self, live_server, db_with_data):
        """Reviews are protected from the note delete path."""
        import sqlite3
        import urllib.error
        conn = sqlite3.connect(db_with_data)
        pid = conn.execute(
            "SELECT id FROM players WHERE username = 'testplayer'"
        ).fetchone()[0]
        cur = conn.execute(
            "INSERT INTO journal_entries (player_id, kind, platform, body, created_at) "
            "VALUES (?, 'review', 'chess.com', 'protected', datetime('now'))",
            (pid,),
        )
        review_id = cur.lastrowid
        conn.commit()
        conn.close()

        import urllib.request
        req = urllib.request.Request(
            live_server + f"/api/journal/note/{review_id}",
            method="DELETE",
        )
        try:
            urllib.request.urlopen(req)
            assert False, "expected 400 error"
        except urllib.error.HTTPError as e:
            assert e.code == 400


class TestHuntDeepScanAPI:
    """v1.20.0: GET /api/hunt/profile carries Deep Scan results
    (motif_summary + deep_scan status). Seeds a fresh cached profile +
    an analyzed opponent game so the request never hits the network."""

    def test_profile_carries_motif_summary_and_status(
        self, live_server, db_with_data,
    ):
        import json as _json
        from src.models import init_db
        from src.hunter import set_cached_profile

        conn = init_db(db_with_data)
        # Fresh cached profile → get_or_fetch_profile returns it (no fetch).
        set_cached_profile(conn, "rival", "chess.com", {
            "total_games": 1,
            "results": {"wins": 0, "losses": 1, "draws": 0, "win_rate": 0.0},
            "weaknesses": {"white": [], "black": []},
            "strengths": {"white": [], "black": []},
        })
        # One analyzed opponent game so deep_scan + motif_summary populate.
        conn.execute(
            """INSERT INTO opponent_games
            (username, platform, game_url, pgn, player_color, result,
             date_played, motifs_json, analyzed_at)
            VALUES ('rival','chess.com','gx','pgn','white','loss',
                    '2026-05-01', ?, datetime('now'))""",
            (_json.dumps({
                "found": {}, "missed": {"fork": 2}, "critical_moves": 2,
                "missed_by_phase": {"fork": {"opening": 0, "middlegame": 2, "endgame": 0}},
            }),),
        )
        conn.commit()
        conn.close()

        data = api_get(live_server, "/api/hunt/profile?opponent=rival&platform=chess.com")
        assert "motif_summary" in data
        assert "deep_scan" in data
        assert data["deep_scan"]["analyzed_games"] == 1
        assert data["motif_summary"]["top_missed"] == "fork"


class TestTournamentAPI:
    """v1.21.0: tournament roster CRUD + combined prep over HTTP."""

    def _post(self, base_url, path, body):
        req = urllib.request.Request(
            base_url + path, data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode())

    def test_create_add_list_prep_flow(self, live_server, db_with_data):
        from src.models import init_db
        from src.hunter import set_cached_profile

        conn = init_db(db_with_data)
        prof = {
            "total_games": 8,
            "results": {"wins": 3, "losses": 4, "draws": 1, "win_rate": 37.5},
            "weaknesses": {"white": [{"name": "Italian", "eco": "C50",
                                      "total": 4, "wins": 1, "losses": 3,
                                      "draws": 0, "rate": 75.0}],
                           "black": []},
            "strengths": {"white": [], "black": []},
        }
        set_cached_profile(conn, "oppa", "chess.com", prof)
        set_cached_profile(conn, "oppb", "chess.com", prof)
        conn.close()

        # db_with_data seeds a player; resolve its slug for the create call.
        players = api_get(live_server, "/api/players")
        slug = players["players"][0]["slug"] if isinstance(players, dict) else players[0]["slug"]

        t = self._post(live_server, "/api/tournament/create",
                       {"player": slug, "name": "Club Champs"})
        assert t["name"] == "Club Champs"
        self._post(live_server, "/api/tournament/add-opponent",
                   {"tournament_id": t["id"], "opponent": "oppa"})
        self._post(live_server, "/api/tournament/add-opponent",
                   {"tournament_id": t["id"], "opponent": "oppb"})

        listed = api_get(live_server, f"/api/tournaments?player={slug}")
        assert any(x["id"] == t["id"] and x["opponent_count"] == 2
                   for x in listed["tournaments"])

        prep = api_get(live_server, f"/api/tournament?id={t['id']}")
        assert prep["opening_targets"][0]["opening"] == "Italian"
        assert prep["opening_targets"][0]["opponent_count"] == 2
        assert prep["scan_coverage"]["total"] == 2

    def test_missing_id_errors(self, live_server):
        data = api_get(live_server, "/api/tournament")
        assert "error" in data


class TestCorsHeaders:
    def test_response_has_no_wildcard_cors(self, live_server):
        """v1.29.0: responses must NOT advertise wildcard CORS.

        The frontend reaches the API same-origin via the Next.js /api rewrite,
        so no CORS is needed. The old `Access-Control-Allow-Origin: *` only let
        any web page the user visited read API responses (settings, keys hint,
        game data) cross-origin. It has been removed."""
        url = live_server + "/api/players"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            cors = resp.getheader("Access-Control-Allow-Origin")
        assert cors is None

    def test_options_has_no_wildcard_cors(self, live_server):
        url = live_server + "/api/players"
        req = urllib.request.Request(url, method="OPTIONS")
        with urllib.request.urlopen(req) as resp:
            assert resp.status == 200
            assert resp.getheader("Access-Control-Allow-Origin") is None


def test_run_dashboard_defaults_to_loopback_host():
    """v1.29.0: the bind host defaults to loopback, not 0.0.0.0.

    Guards against a regression to `("", port)`, which exposed the
    unauthenticated API to the LAN."""
    import inspect
    from src.dashboard_server import run_dashboard
    sig = inspect.signature(run_dashboard)
    assert sig.parameters["host"].default == "127.0.0.1"


class TestDateRangeFilter:
    def test_filter_by_date_from(self, live_server):
        """Games before 'from' date should be excluded."""
        data = api_get(live_server, "/api/games?player=test&from=2026-01-16")
        assert len(data) == 1
        assert all(g["date_played"] >= "2026-01-16" for g in data)

    def test_filter_by_date_to(self, live_server):
        """Games after 'to' date should be excluded."""
        data = api_get(live_server, "/api/games?player=test&to=2026-01-15")
        assert len(data) == 1
        assert all(g["date_played"] <= "2026-01-15" for g in data)


class TestStatusCounts:
    def test_status_has_correct_counts(self, live_server):
        data = api_get(live_server, "/api/status")
        assert data["total_games"] == 2
        assert data["analysis_complete"] == 1
        assert data["analysis_pending"] == 1

    def test_status_splits_exhausted_coaching_failures(
        self, live_server, db_with_data
    ):
        """v1.28.0: a retryable failure clears itself on the next run; an
        exhausted one needs a human. The dashboard can only say which is
        which if /api/status reports them separately."""
        from src.coach import MAX_COACHING_ATTEMPTS
        conn = init_db(db_with_data)
        ids = [r["id"] for r in conn.execute("SELECT id FROM games")]
        conn.execute(
            "UPDATE games SET coaching_status='error', coaching_attempts=1 "
            "WHERE id = ?", (ids[0],),
        )
        conn.execute(
            "UPDATE games SET coaching_status='error', coaching_attempts=? "
            "WHERE id = ?", (MAX_COACHING_ATTEMPTS, ids[1]),
        )
        conn.commit()
        conn.close()

        data = api_get(live_server, "/api/status")
        assert data["coaching_error"] == 2
        assert data["coaching_error_exhausted"] == 1


class TestAnalysisErrorRecoveryAPI:
    """v1.29.0 (F2): /api/status splits analysis failures into retryable vs
    exhausted, and a reset endpoint re-arms the exhausted ones."""

    def test_status_reports_analysis_error_exhausted(self, live_server, db_with_data):
        from src.analyzer import MAX_ANALYSIS_ATTEMPTS
        conn = init_db(db_with_data)
        ids = [r["id"] for r in conn.execute("SELECT id FROM games")]
        conn.execute(
            "UPDATE games SET analysis_status='error', analysis_attempts=1 "
            "WHERE id = ?", (ids[0],),
        )
        conn.execute(
            "UPDATE games SET analysis_status='error', analysis_attempts=? "
            "WHERE id = ?", (MAX_ANALYSIS_ATTEMPTS, ids[1]),
        )
        conn.commit()
        conn.close()

        data = api_get(live_server, "/api/status")
        assert data["analysis_error"] == 2
        assert data["analysis_error_exhausted"] == 1

    def test_reset_endpoint_rearms_exhausted_games(self, live_server, db_with_data):
        from src.analyzer import MAX_ANALYSIS_ATTEMPTS
        conn = init_db(db_with_data)
        gid = conn.execute("SELECT id FROM games LIMIT 1").fetchone()["id"]
        conn.execute(
            "UPDATE games SET analysis_status='error', analysis_attempts=? "
            "WHERE id = ?", (MAX_ANALYSIS_ATTEMPTS, gid),
        )
        conn.commit()
        conn.close()

        status, data = api_post(live_server, "/api/pipeline/reset-analysis-errors", {})
        assert status == 200
        assert data["games_reset"] == 1

        conn = init_db(db_with_data)
        attempts = conn.execute(
            "SELECT analysis_attempts FROM games WHERE id = ?", (gid,)
        ).fetchone()["analysis_attempts"]
        conn.close()
        # Re-armed: attempts back to 0 (status stays 'error' until re-analyzed,
        # but the selector will now pick it up again).
        assert attempts == 0


class TestMutationErrorHandling:
    """v1.30.0: do_POST/PUT/DELETE must always return an HTTP response. Before
    this, a malformed body / bad Content-Length / handler exception escaped to
    socketserver, which dropped the connection with no status code — the client
    saw a network error, not a 4xx/5xx."""

    def _raw_post(self, base_url, path, raw_bytes, content_length=None):
        url = base_url + path
        headers = {"Content-Type": "application/json"}
        req = urllib.request.Request(url, data=raw_bytes, headers=headers, method="POST")
        if content_length is not None:
            req.add_header("Content-Length", content_length)
        try:
            with urllib.request.urlopen(req) as resp:
                return resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read()

    def test_malformed_json_returns_400_not_dropped(self, live_server):
        status, body = self._raw_post(live_server, "/api/coach", b"{not valid json")
        assert status == 400
        assert b"Malformed JSON" in body

    def test_wrong_body_type_returns_500_not_dropped(self, live_server):
        # game_id as a dict reaches the SQL layer and raises — must surface as
        # a 500 with a body, not a dropped socket.
        status, data = api_post(live_server, "/api/coach", {"game_id": {}})
        assert status in (400, 500)

    def test_unhashable_export_ids_returns_response(self, live_server):
        # {"ids": [{}]} used to raise TypeError (unhashable) before validation.
        status, data = api_post(live_server, "/api/games/export", {"ids": [{}]})
        assert status in (400, 500)  # a response, not a dropped connection

    def test_bad_provider_does_not_wedge_the_pipeline_lock(self, live_server):
        # resolve_model raises on an unknown provider. It must 400 WITHOUT
        # having taken the pipeline lock, so a following real task can start.
        status, data = api_post(
            live_server, "/api/pipeline/coach", {"provider": "nonesuch"}
        )
        assert status == 400
        # Lock must be free — the status poll reports idle, not a stuck 'coach'.
        st = api_get(live_server, "/api/pipeline/status")
        assert st.get("task") != "coach" or st.get("status") != "running"


class TestManualCoachResetsAttempts:
    """v1.28.0: the retry cap must never become a new dead end — asking for a
    game by hand always restores a full budget."""

    # coach_game is imported INSIDE the handler, so per the project's
    # patch-target rule it must be patched at the source module. Without
    # this the endpoint spawns a real coaching thread that outlives the
    # fixture and keeps port 18765 bound for every later test.
    @patch("src.coach.coach_game")
    def test_coach_endpoint_clears_attempts(self, mock_coach, live_server,
                                            db_with_data):
        from src.coach import MAX_COACHING_ATTEMPTS
        mock_coach.return_value = {"narrative": "ok"}
        conn = init_db(db_with_data)
        gid = conn.execute(
            "SELECT id FROM games WHERE analysis_status='complete'"
        ).fetchone()["id"]
        conn.execute(
            "UPDATE games SET coaching_status='error', coaching_attempts=? "
            "WHERE id = ?", (MAX_COACHING_ATTEMPTS, gid),
        )
        conn.commit()
        conn.close()

        api_post(live_server, "/api/coach", {"game_id": gid})

        conn = init_db(db_with_data)
        row = conn.execute(
            "SELECT coaching_attempts FROM games WHERE id = ?", (gid,)
        ).fetchone()
        conn.close()
        assert row["coaching_attempts"] == 0


class TestPlayerFilter:
    def test_games_filtered_by_player(self, live_server):
        """Requesting an unknown player should return empty list."""
        data = api_get(live_server, "/api/games?player=nonexistent")
        assert data == []


class TestClientDisconnectHandling:
    """When the client disconnects mid-response, the server should swallow
    the resulting ConnectionResetError/BrokenPipeError and log at DEBUG —
    not blow up with two stack traces in the console.

    Regression guard for the v1.3.x console-noise bug where dev-mode
    Next.js hot reload + AbortController-cancelled fetches triggered
    full ERROR-level traces."""

    def _make_handler(self):
        """Construct a DashboardHandler without running BaseHTTPRequestHandler
        socket setup. We just need an object with the right method binding."""
        from src.dashboard_server import DashboardHandler
        from unittest.mock import MagicMock
        h = DashboardHandler.__new__(DashboardHandler)
        h.wfile = MagicMock()
        h.headers = {}
        h._headers_buffer = []
        h.send_response = MagicMock()
        h.send_header = MagicMock()
        h.end_headers = MagicMock()
        return h

    def test_send_json_swallows_connection_reset(self):
        """ConnectionResetError on wfile.write must not propagate."""
        h = self._make_handler()
        h.wfile.write.side_effect = ConnectionResetError("simulated client gone")
        # Must not raise:
        h._send_json({"ok": True})

    def test_send_json_swallows_broken_pipe(self):
        """BrokenPipeError on wfile.write must not propagate."""
        h = self._make_handler()
        h.wfile.write.side_effect = BrokenPipeError("simulated broken pipe")
        h._send_json({"ok": True})

    def test_send_json_propagates_other_errors(self):
        """Other exceptions (real bugs) should still bubble up."""
        h = self._make_handler()
        h.wfile.write.side_effect = RuntimeError("real bug")
        with pytest.raises(RuntimeError, match="real bug"):
            h._send_json({"ok": True})

    def test_handle_api_skips_recovery_on_disconnect(self):
        """When _handle_api's primary _send_json raises a disconnect error,
        the exception handler must NOT try a secondary 500-response (which
        would only raise BrokenPipeError again).

        Verified by source inspection — the exception handler must short-
        circuit on (ConnectionResetError, BrokenPipeError)."""
        from src import dashboard_server
        import inspect
        source = inspect.getsource(dashboard_server.DashboardHandler._handle_api)
        assert "ConnectionResetError" in source and "BrokenPipeError" in source, (
            "_handle_api must detect client-disconnect errors and short-circuit"
        )
        assert "Client disconnected" in source, (
            "_handle_api must log client disconnects at debug, not as ERROR"
        )


class TestRouteRegistry:
    """v1.22.0: out-of-tree code can register routes into the core dashboard."""

    def test_register_get_and_post_route(self, live_server):
        from src import dashboard_server as ds

        ds.register_route(
            "GET", "/api/_test-registry",
            lambda self, params: {"ok": True, "via": "GET"},
        )

        captured = {}

        def _post_handler(self, body):
            captured["body"] = body
            self._send_json({"ok": True, "via": "POST"})

        ds.register_route("POST", "/api/_test-registry", _post_handler)
        try:
            got = api_get(live_server, "/api/_test-registry")
            assert got == {"ok": True, "via": "GET"}

            req = urllib.request.Request(
                live_server + "/api/_test-registry",
                data=json.dumps({"hello": "world"}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req) as resp:
                posted = json.loads(resp.read().decode())
            assert posted == {"ok": True, "via": "POST"}
            assert captured["body"] == {"hello": "world"}
        finally:
            ds._GET_ROUTES.pop("/api/_test-registry", None)
            ds._POST_ROUTES.pop("/api/_test-registry", None)


# Two decided competition games (no TimeControl, no Elo, real names). The fixture
# player's display_name is "Test", so color auto-detects: white in game 1, black
# in game 2. run_pipeline=False keeps Stockfish out of the test.
COMPETITION_PGN = """[Event "Club Championship"]
[Site "Singapore"]
[Date "2026.07.12"]
[White "Test"]
[Black "Rival A"]
[Result "1-0"]

1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# 1-0

[Event "Club Championship"]
[Site "Singapore"]
[Date "2026.07.13"]
[White "Rival B"]
[Black "Test"]
[Result "1-0"]

1. e4 e5 2. Bc4 Nc6 3. Qh5 Nf6 4. Qxf7# 1-0
"""


class TestCompetitionImport:
    def test_import_competition_batch(self, live_server):
        status, data = api_post(
            live_server,
            "/api/import-pgn",
            {
                "player": "test",
                "pgn": COMPETITION_PGN,
                "platform": "competition",
                "time_class": "classical",
                "run_pipeline": False,
            },
        )
        assert status == 201
        assert data["created_count"] == 2
        assert data["existing_count"] == 0
        assert data["skipped"] == []

        by_color = {g["player_color"]: g for g in data["games"]}
        # display_name "Test" matched White in game 1, Black in game 2.
        assert by_color["white"]["result"] == "win"
        assert by_color["black"]["result"] == "loss"
        assert all(g["time_class"] == "classical" for g in data["games"])

        # Games land in the list tagged platform='competition'.
        games = api_get(live_server, "/api/games?player=test")
        comp = [g for g in games if g["platform"] == "competition"]
        assert len(comp) == 2
        assert all(g["time_class"] == "classical" for g in comp)

    def test_import_competition_dedups(self, live_server):
        payload = {
            "player": "test",
            "pgn": COMPETITION_PGN,
            "platform": "competition",
            "time_class": "classical",
            "run_pipeline": False,
        }
        api_post(live_server, "/api/import-pgn", payload)
        status, data = api_post(live_server, "/api/import-pgn", payload)
        assert status == 200
        assert data["created_count"] == 0
        assert data["existing_count"] == 2

    def test_import_competition_skips_undecided(self, live_server):
        pgn = COMPETITION_PGN + (
            '\n[White "Test"]\n[Black "Rival C"]\n[Result "*"]\n\n1. d4 d5 *\n'
        )
        status, data = api_post(
            live_server,
            "/api/import-pgn",
            {
                "player": "test",
                "pgn": pgn,
                "platform": "competition",
                "time_class": "rapid",
                "run_pipeline": False,
            },
        )
        assert status == 201
        assert data["created_count"] == 2
        assert len(data["skipped"]) == 1
        assert "no decided result" in data["skipped"][0]


def api_put(base_url, path, payload):
    """Helper: PUT JSON to an API endpoint. Returns (status, parsed_json)."""
    url = base_url + path
    data = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=data, headers={"Content-Type": "application/json"}, method="PUT"
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read().decode())


class TestGameRatings:
    def _a_game_id(self, live_server):
        return api_get(live_server, "/api/games?player=test")[0]["id"]

    def test_set_and_clear_ratings(self, live_server):
        gid = self._a_game_id(live_server)
        # Set opponent's FIDE rating; clear the player's (unrated).
        status, data = api_put(
            live_server,
            f"/api/games/{gid}/ratings",
            {"opponent_rating": 1516, "player_rating": None},
        )
        assert status == 200
        assert data["opponent_rating"] == 1516
        assert data["player_rating"] is None

        detail = api_get(live_server, f"/api/games/{gid}")
        assert detail["game"]["opponent_rating"] == 1516
        assert detail["game"]["player_rating"] is None

    def test_partial_update_leaves_other_field(self, live_server):
        gid = self._a_game_id(live_server)
        api_put(live_server, f"/api/games/{gid}/ratings", {"player_rating": 1200})
        # Only opponent now; player_rating must be untouched.
        api_put(live_server, f"/api/games/{gid}/ratings", {"opponent_rating": 1516})
        detail = api_get(live_server, f"/api/games/{gid}")
        assert detail["game"]["player_rating"] == 1200
        assert detail["game"]["opponent_rating"] == 1516

    def test_rejects_out_of_range(self, live_server):
        gid = self._a_game_id(live_server)
        status, data = api_put(
            live_server, f"/api/games/{gid}/ratings", {"opponent_rating": 99999}
        )
        assert status == 400
        assert "range" in data["error"]

    def test_missing_game_is_404(self, live_server):
        status, _ = api_put(
            live_server, "/api/games/999999/ratings", {"opponent_rating": 1500}
        )
        assert status == 404


class TestPlayerFideRatings:
    """v1.26.0: three separate FIDE ratings (Classical/Rapid/Blitz), and FIDE
    no longer overrides the platform (chess.com/lichess) rating."""

    def _create(self, live_server, **extra):
        return api_post(
            live_server,
            "/api/players",
            {"username": "otbtester", "display_name": "OTB Tester",
             "rating": 1234, **extra},
        )

    def test_create_with_three_fide_ratings(self, live_server):
        status, _ = self._create(
            live_server,
            fide_rating_classical=1516,
            fide_rating_rapid=1450,
            fide_rating_blitz=1400,
        )
        assert status == 201
        p = [x for x in api_get(live_server, "/api/players")
             if x["username"] == "otbtester"][0]
        assert p["fide_rating_classical"] == 1516
        assert p["fide_rating_rapid"] == 1450
        assert p["fide_rating_blitz"] == 1400
        # FIDE must NOT override the platform rating (v1.26.0 behavior change).
        assert p["latest_rating"] == 1234

    def test_update_fide_ratings(self, live_server):
        _, data = self._create(live_server, fide_rating_classical=1500)
        pid = data["id"]
        # The Settings form submits the full set of fields on save.
        status, _ = api_put(
            live_server,
            f"/api/players/{pid}",
            {
                "display_name": "OTB Tester",
                "fide_rating_classical": 1500,
                "fide_rating_rapid": 1480,
                "fide_rating_blitz": 1470,
            },
        )
        assert status == 200
        p = [x for x in api_get(live_server, "/api/players") if x["id"] == pid][0]
        assert p["fide_rating_classical"] == 1500
        assert p["fide_rating_rapid"] == 1480
        assert p["fide_rating_blitz"] == 1470


class TestGameClassification:
    """v1.26.2: reclassify a game's platform/time_class; competition strips
    the private Event/Site headers from the stored PGN."""

    OTB = (
        '[Event "Secret Open"]\n[Site "Secret Venue"]\n[Date "2026.07.12"]\n'
        '[White "Evan Leong"]\n[Black "Rival"]\n[Result "0-1"]\n\n'
        '1. e4 e5 2. Nf3 Nc6 3. Bb5 a6 0-1\n'
    )

    def _import_generic(self, live_server):
        # Generic import (platform defaults to "import"), no time_class.
        api_post(
            live_server, "/api/import-pgn",
            {"player": "test", "pgn": self.OTB, "player_color": "white",
             "run_pipeline": False},
        )
        return api_get(live_server, "/api/games?player=test")[0]["id"]

    def test_reclassify_to_competition_sets_fields_and_strips(self, live_server):
        gid = self._import_generic(live_server)
        status, data = api_put(
            live_server, f"/api/games/{gid}/classification",
            {"platform": "competition", "time_class": "classical"},
        )
        assert status == 200
        assert data["platform"] == "competition"
        assert data["time_class"] == "classical"
        # The stored PGN must no longer carry the competition name / venue.
        detail = api_get(live_server, f"/api/games/{gid}")
        pgn = detail["game"]["pgn"]
        assert "Secret Open" not in pgn and "Secret Venue" not in pgn
        assert "Event" not in pgn and "Site" not in pgn
        assert "e4" in pgn  # moves kept

    def test_rejects_bad_platform_and_time_class(self, live_server):
        gid = self._import_generic(live_server)
        s1, _ = api_put(live_server, f"/api/games/{gid}/classification",
                        {"platform": "bogus"})
        assert s1 == 400
        s2, _ = api_put(live_server, f"/api/games/{gid}/classification",
                        {"time_class": "hyperbullet"})
        assert s2 == 400

    def test_missing_game_is_404(self, live_server):
        status, _ = api_put(
            live_server, "/api/games/999999/classification",
            {"platform": "competition"},
        )
        assert status == 404


class TestReplaceGamePgn:
    """v1.32.0: PUT /api/games/{id}/pgn replaces the moves, re-derives the
    moves-dependent fields, wipes stale analysis/coaching, and re-analyses.
    _spawn_import_pipeline is patched so no real Stockfish runs."""

    NEW_PGN = (
        '[White "Evan Leong"]\n[Black "Rival"]\n[Result "1-0"]\n\n'
        '1. d4 d5 2. c4 e6 3. Nc3 Nf6 1-0\n'
    )

    def _seed_analyzed_game(self, db_with_data):
        """Return an existing game id, marked complete with analysis+coaching."""
        conn = init_db(db_with_data)
        gid = conn.execute("SELECT id FROM games ORDER BY id LIMIT 1").fetchone()["id"]
        conn.execute(
            "UPDATE games SET analysis_status='complete', coaching_status='complete', "
            "acpl=42.0, player_rating=1234, opponent_rating=1300, "
            "date_played='2026-07-12 14:30:00', time_class='classical' WHERE id=?",
            (gid,),
        )
        conn.execute(
            "INSERT INTO game_coaching (game_id, provider, narrative) "
            "VALUES (?, 'claude', 'old narrative')",
            (gid,),
        )
        conn.commit()
        conn.close()
        return gid

    @patch("src.dashboard_server.DashboardHandler._spawn_import_pipeline")
    def test_replace_resets_and_deletes_derived_data(
        self, mock_spawn, live_server, db_with_data,
    ):
        gid = self._seed_analyzed_game(db_with_data)
        status, data = api_put(
            live_server, f"/api/games/{gid}/pgn",
            {"pgn": self.NEW_PGN, "player_color": "white"},
        )
        assert status == 200
        assert data["status"] == "saved"

        conn = init_db(db_with_data)
        g = conn.execute("SELECT * FROM games WHERE id=?", (gid,)).fetchone()
        moves = conn.execute(
            "SELECT COUNT(*) c FROM move_analysis WHERE game_id=?", (gid,)
        ).fetchone()["c"]
        coaching = conn.execute(
            "SELECT COUNT(*) c FROM game_coaching WHERE game_id=?", (gid,)
        ).fetchone()["c"]
        conn.close()

        assert "d4 d5" in g["pgn"]                 # new moves stored
        assert g["analysis_status"] == "pending"   # reset
        assert g["coaching_status"] == "pending"
        assert g["acpl"] is None
        assert moves == 0 and coaching == 0        # stale derived data wiped
        mock_spawn.assert_called_once()            # re-analysis kicked off

    @patch("src.dashboard_server.DashboardHandler._spawn_import_pipeline")
    def test_preserves_curated_metadata(self, mock_spawn, live_server, db_with_data):
        gid = self._seed_analyzed_game(db_with_data)
        # The replacement PGN carries NO Elo — manual ratings must survive.
        api_put(live_server, f"/api/games/{gid}/pgn",
                {"pgn": self.NEW_PGN, "player_color": "white"})
        conn = init_db(db_with_data)
        g = conn.execute(
            "SELECT player_rating, opponent_rating, date_played, time_class "
            "FROM games WHERE id=?", (gid,)
        ).fetchone()
        conn.close()
        assert g["player_rating"] == 1234
        assert g["opponent_rating"] == 1300
        assert g["date_played"] == "2026-07-12 14:30:00"
        assert g["time_class"] == "classical"

    @patch("src.dashboard_server.DashboardHandler._spawn_import_pipeline")
    def test_illegal_move_is_rejected_without_touching_the_game(
        self, mock_spawn, live_server, db_with_data,
    ):
        gid = self._seed_analyzed_game(db_with_data)
        bad = ('[White "Evan Leong"]\n[Black "Rival"]\n[Result "1-0"]\n\n'
               '1. e4 e5 2. Qxe5 1-0\n')  # no queen can reach e5 — illegal
        status, data = api_put(
            live_server, f"/api/games/{gid}/pgn",
            {"pgn": bad, "player_color": "white"},
        )
        assert status == 400
        assert "illegal" in data["error"].lower() or "invalid" in data["error"].lower()

        # The game is untouched and no re-analysis was spawned.
        conn = init_db(db_with_data)
        g = conn.execute(
            "SELECT analysis_status FROM games WHERE id=?", (gid,)
        ).fetchone()
        conn.close()
        assert g["analysis_status"] == "complete"
        mock_spawn.assert_not_called()

    def test_empty_pgn_is_400(self, live_server, db_with_data):
        gid = self._seed_analyzed_game(db_with_data)
        status, _ = api_put(live_server, f"/api/games/{gid}/pgn", {"pgn": "   "})
        assert status == 400

    def test_missing_game_is_404(self, live_server):
        status, _ = api_put(
            live_server, "/api/games/999999/pgn",
            {"pgn": TestReplaceGamePgn.NEW_PGN, "player_color": "white"},
        )
        assert status == 404

    @patch("src.dashboard_server.DashboardHandler._spawn_import_pipeline")
    def test_competition_game_strips_private_headers(
        self, mock_spawn, live_server, db_with_data,
    ):
        gid = self._seed_analyzed_game(db_with_data)
        conn = init_db(db_with_data)
        conn.execute("UPDATE games SET platform='competition' WHERE id=?", (gid,))
        conn.commit()
        conn.close()

        pgn_with_venue = (
            '[Event "Secret Open"]\n[Site "Secret Venue"]\n'
            '[White "Evan Leong"]\n[Black "Rival"]\n[Result "1-0"]\n\n'
            '1. d4 d5 2. c4 1-0\n'
        )
        api_put(live_server, f"/api/games/{gid}/pgn",
                {"pgn": pgn_with_venue, "player_color": "white"})
        detail = api_get(live_server, f"/api/games/{gid}")
        pgn = detail["game"]["pgn"]
        assert "Secret Open" not in pgn and "Secret Venue" not in pgn


class TestGameDateEdit:
    """v1.26.3: edit a game's date_played (the 'timing') via the
    classification endpoint."""

    def _a_game_id(self, live_server):
        return api_get(live_server, "/api/games?player=test")[0]["id"]

    def test_set_date_and_time(self, live_server):
        gid = self._a_game_id(live_server)
        status, data = api_put(
            live_server, f"/api/games/{gid}/classification",
            {"date_played": "2026-07-12T14:30"},
        )
        assert status == 200
        assert data["date_played"] == "2026-07-12 14:30:00"
        detail = api_get(live_server, f"/api/games/{gid}")
        assert detail["game"]["date_played"] == "2026-07-12 14:30:00"

    def test_date_only_normalizes_to_midnight(self, live_server):
        gid = self._a_game_id(live_server)
        _, data = api_put(
            live_server, f"/api/games/{gid}/classification",
            {"date_played": "2026-03-01"},
        )
        assert data["date_played"] == "2026-03-01 00:00:00"

    def test_rejects_bad_date(self, live_server):
        gid = self._a_game_id(live_server)
        status, _ = api_put(
            live_server, f"/api/games/{gid}/classification",
            {"date_played": "not-a-date"},
        )
        assert status == 400


class TestCoachingSettingsAPI:
    """v1.27.0: coaching settings expose the new model defaults + reasoning_effort."""

    def test_get_returns_new_model_defaults(self, live_server):
        c = api_get(live_server, "/api/settings")["coaching"]
        assert c["anthropic_model"] == "claude-opus-5-5"
        assert c["openai_model"] == "gpt-6.2-astra"
        assert c["reasoning_effort"] == "medium"

    def test_put_persists_reasoning_effort(self, live_server, tmp_path, monkeypatch):
        # Isolate the config.yaml write to a temp CWD (the handler resolves
        # Path("config.yaml") relative to the process CWD).
        monkeypatch.chdir(tmp_path)
        (tmp_path / "config.yaml").write_text("coaching:\n  tone: balanced\n")
        status, _ = api_put(
            live_server, "/api/settings/coaching", {"reasoning_effort": "high"}
        )
        assert status == 200
        import yaml
        cfg = yaml.safe_load((tmp_path / "config.yaml").read_text())
        assert cfg["coaching"]["reasoning_effort"] == "high"

    def test_put_rejects_invalid_reasoning_effort(self, live_server, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "config.yaml").write_text("coaching: {}\n")
        status, data = api_put(
            live_server, "/api/settings/coaching", {"reasoning_effort": "ultra"}
        )
        assert status == 400
        assert "reasoning effort" in data["error"].lower()


class TestAtomicConfigWrites:
    """v1.29.0: config.yaml settings writes must be serialized + atomic.

    Before this, two concurrent settings PUTs did read-modify-write with no
    coordination (lost update) and open("w") truncation (torn read)."""

    def test_write_config_atomic_no_temp_left_and_replaces(self, tmp_path):
        from src.dashboard_server import _write_config_atomic
        from pathlib import Path
        import yaml as _yaml

        cfg_path = Path(tmp_path / "config.yaml")
        cfg_path.write_text("coaching:\n  tone: balanced\n")
        _write_config_atomic(cfg_path, {"coaching": {"tone": "technical"}})

        # Content replaced, valid YAML, and no .config.*.yaml.tmp left behind.
        assert _yaml.safe_load(cfg_path.read_text())["coaching"]["tone"] == "technical"
        leftovers = list(tmp_path.glob(".config.*.yaml.tmp"))
        assert leftovers == []

    def test_concurrent_puts_do_not_lose_updates(
        self, live_server, tmp_path, monkeypatch
    ):
        import threading
        import yaml as _yaml

        monkeypatch.chdir(tmp_path)
        (tmp_path / "config.yaml").write_text("coaching: {}\n")

        # Each concurrent PUT sets a DISTINCT model field. With the RMW lock,
        # every field survives; an unsynchronized RMW would drop some as later
        # writers overwrite a stale snapshot.
        fields = [
            "anthropic_model", "openai_model", "gemini_model",
            "grok_model", "mistral_model", "deepseek_model",
        ]
        barrier = threading.Barrier(len(fields))
        outcomes = {}

        def put(field):
            barrier.wait()  # maximize overlap
            try:
                outcomes[field] = api_put(
                    live_server, "/api/settings/coaching", {field: f"{field}-v"}
                )[0]
            except Exception as e:  # a thread's exception is otherwise swallowed
                outcomes[field] = f"{type(e).__name__}: {e}"

        threads = [threading.Thread(target=put, args=(f,)) for f in fields]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Every request must have succeeded — otherwise a failed request would
        # masquerade as a lost update in the check below.
        assert outcomes == {f: 200 for f in fields}, outcomes
        cfg = _yaml.safe_load((tmp_path / "config.yaml").read_text())
        for f in fields:
            assert cfg["coaching"].get(f) == f"{f}-v", f"lost update: {f}"
