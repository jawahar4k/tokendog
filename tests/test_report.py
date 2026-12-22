from tokendog import report
from tokendog.sink import write_event
from tokendog.event import TokenEvent, RUNTIME_CLAUDE


def _seed(tmp_path, monkeypatch):
    monkeypatch.setenv("TOKENDOG_HOME", str(tmp_path))
    write_event(TokenEvent(ts="2026-07-12T00", session_id="s", runtime=RUNTIME_CLAUDE,
                           event="PostToolUse", tool="Read", input_tokens=10, output_tokens=4))


def test_cost_summary_shape(tmp_path, monkeypatch):
    _seed(tmp_path, monkeypatch)
    s = report.cost_summary(group_by="runtime")
    assert s["group_by"] == "runtime"
    assert s["rows"][0]["key"] == "claude-code"
    assert s["rows"][0]["input_tokens"] == 10


def test_format_rollup_is_markdown(tmp_path, monkeypatch):
    _seed(tmp_path, monkeypatch)
    out = report.format_rollup(report.cost_summary())
    assert "| Group" in out and "claude-code" in out
    # The four billing buckets are shown, not one collapsed total.
    assert "Cache write" in out and "Cache read" in out
    # And the provenance of the cost figure is stated.
    assert "authoritative" in out.lower()


def test_doctor_mentions_home(tmp_path, monkeypatch):
    _seed(tmp_path, monkeypatch)
    txt = report.doctor_report(str(tmp_path))
    assert str(tmp_path) in txt and "tiktoken" in txt.lower()


def test_cli_cost(tmp_path, monkeypatch, capsys):
    _seed(tmp_path, monkeypatch)
    rc = report.main(["cost", "--group-by", "tool"])
    assert rc == 0
    assert "Read" in capsys.readouterr().out


def test_audit_shows_payload_volume_not_structural_zeros(tmp_path, monkeypatch, capsys):
    """`audit` grouped by tool and rendered the PRICED columns.

    A transcript turn is where the cost is and carries no tool name; the hook
    events that do name a tool are never priced, because their bytes are billed
    by the turn that follows. So every tool row read $0.00 with all-zero token
    columns — structural zeros that look exactly like measured ones — while the
    payload volume the hooks had recorded went unshown.
    """
    monkeypatch.setenv("TOKENDOG_HOME", str(tmp_path))
    from tokendog.event import SOURCE_HOOK
    write_event(TokenEvent(ts="2026-09-07T00:00:00+00:00", session_id="s",
                           runtime=RUNTIME_CLAUDE, event="PostToolUse",
                           source=SOURCE_HOOK, tool="Bash",
                           tool_payload_tokens=900))
    write_event(TokenEvent(ts="2026-09-07T00:00:01+00:00", session_id="s",
                           runtime=RUNTIME_CLAUDE, event="PostToolUse",
                           source=SOURCE_HOOK, tool="Read",
                           tool_payload_tokens=100))
    assert report.main(["audit"]) == 0
    out = capsys.readouterr().out
    assert "Payload tokens" in out
    assert "900" in out and "90.0%" in out
    # and it must not imply a per-tool price exists
    assert "$0.0000" not in out
    assert "no per-tool dollar figure" in out.lower()


def _metered(sid, req, tokens, **extra):
    import json
    return json.dumps({"type": "assistant", "requestId": req, "sessionId": sid, "cwd": "/w/p",
                       "timestamp": "2026-12-01T00:00:00Z",
                       "message": {"id": req, "model": "claude-opus-5-6", "content": [],
                                   "usage": {"input_tokens": tokens, "output_tokens": 1}}} | extra) + "\n"


def _agent_corpus(tmp_path, monkeypatch):
    import json
    monkeypatch.setenv("TOKENDOG_HOME", str(tmp_path / "state"))
    d = tmp_path / "tx" / "-w-p"; sub = d / "sess-one" / "subagents"; sub.mkdir(parents=True)
    (d / "sess-one.jsonl").write_text(_metered("sess-one", "r1", 1000))
    (d / "sess-two.jsonl").write_text(_metered("sess-two", "r2", 10))
    (sub / "agent-a.jsonl").write_text(_metered("sess-one", "r3", 500))
    (sub / "agent-a.meta.json").write_text(json.dumps({"agentType": "Explore"}))
    (sub / "agent-b.jsonl").write_text(_metered("sess-one", "r4", 200))      # no meta
    return tmp_path / "tx"


def test_spend_splits_into_main_and_subagents(tmp_path, monkeypatch):
    """Grouping by agent returned one `(none)` row while subagents were 40%."""
    tx = _agent_corpus(tmp_path, monkeypatch)
    rows = report.cost_summary(group_by="agent", transcript_root=tx)["rows"]
    assert {r["key"]: r["input_tokens"] for r in rows} == {
        "main": 1010, "subagent:Explore": 500, "subagent": 200}


def test_cost_can_be_scoped_to_one_session(tmp_path, monkeypatch):
    tx = _agent_corpus(tmp_path, monkeypatch)
    rows = report.cost_summary(group_by="agent", transcript_root=tx, session="sess-o")["rows"]
    assert sum(r["input_tokens"] for r in rows) == 1700


def test_a_limited_rollup_says_what_it_left_out(tmp_path, monkeypatch):
    tx = _agent_corpus(tmp_path, monkeypatch)
    s = report.cost_summary(group_by="agent", transcript_root=tx, limit=1)
    assert [r["key"] for r in s["rows"]] == ["main"]
    assert s["omitted"]["rows"] == 2 and s["omitted"]["est_cost_usd"] > 0
    assert "2 more" in report.format_rollup(s)
    assert "omitted" not in report.cost_summary(group_by="agent", transcript_root=tx)


def test_the_mcp_tool_limits_rows_by_default():
    """By session it returned 57 KB, itself a context cost."""
    from pathlib import Path
    src = (Path(__file__).resolve().parents[1] / "tokendog-plugin" / "mcpServers"
           / "tokendog-cost" / "server.py").read_text()
    assert "limit: int = 10" in src and "limit=limit" in src


def test_bands_says_how_to_compact_earlier():
    from types import SimpleNamespace as T
    from tokendog.bands import band_summary
    def out(ctx):
        return report.format_bands(band_summary([T(is_turn=True, input_tokens=ctx, cache_read_tokens=0,
            cache_creation_tokens=0, transcript_id="t", session_id="s")]))
    assert "/autocompact" in out(500_000) and "/autocompact" not in out(60_000)
