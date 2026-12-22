from pathlib import Path

CMD = Path(__file__).resolve().parents[1] / "tokendog-plugin" / "commands"


def test_cost_command_frontmatter_and_body():
    txt = (CMD / "tokendog-cost.md").read_text()
    assert txt.startswith("---")
    assert "description:" in txt
    assert "tokendog_cli.py cost" in txt  # injects real rollup


def test_doctor_command_present():
    txt = (CMD / "tokendog-doctor.md").read_text()
    assert "doctor" in txt.lower()


def test_bands_command_present_and_registered():
    import json
    txt = (CMD / "tokendog-bands.md").read_text()
    assert txt.startswith("---") and "description:" in txt
    assert "tokendog_cli.py bands" in txt
    manifest = json.loads((CMD.parent / ".claude-plugin" / "plugin.json").read_text())
    assert "./commands/tokendog-bands.md" in manifest["commands"]


def _registered_names() -> set[str]:
    """Names Claude Code resolves after `/tokendog:`: the `name:` in the
    frontmatter, for command files the manifest lists."""
    import json
    import re
    manifest = json.loads((CMD.parent / ".claude-plugin" / "plugin.json").read_text())
    names = set()
    for rel in manifest["commands"]:
        front = (CMD.parent / rel).read_text().split("---")[1]
        m = re.search(r"^name:\s*(\S+)\s*$", front, re.M)
        names.add(m.group(1) if m else Path(rel).stem)
    return names


def test_every_advertised_slash_command_exists():
    """The statusline told people to run `/tokendog:floor`, which never shipped,
    and the documented short names resolved to nothing: without `name:`, a
    command is called after its file, `/tokendog:tokendog-cost`."""
    import re
    repo = CMD.parents[1]
    files = [repo / "README.md", repo / "CLAUDE.md"]
    for root, pattern in (("docs", "*.md"), ("tokendog-plugin", "*.md"),
                          ("tokendog-plugin", "*.py"), ("tokendog-templates", "*.md"),
                          ("src/tokendog", "*.py")):
        files += (repo / root).rglob(pattern)
    names = _registered_names()
    advertised = {(m, str(f.relative_to(repo))) for f in files
                  for m in re.findall(r"/tokendog:([a-z][a-z-]*)", f.read_text())}
    assert any(n == "floor" for n, _ in advertised)  # the scan reaches the statusline
    assert not {(n, f) for n, f in advertised if n not in names}


def test_every_command_file_is_registered():
    import json
    manifest = json.loads((CMD.parent / ".claude-plugin" / "plugin.json").read_text())
    assert {f"./commands/{p.name}" for p in CMD.glob("*.md")} == set(manifest["commands"])


def test_no_command_puts_arguments_on_a_shell_line():
    """`!` lines are shell. Whatever follows the command name is substituted as
    text, so `; other-command` would run."""
    for p in CMD.glob("*.md"):
        for line in p.read_text().splitlines():
            if "!`" in line:
                assert "ARGUMENTS" not in line and "$1" not in line and "$0" not in line, p.name


def test_commands_pre_approve_only_their_own_report():
    import re
    for p in CMD.glob("*.md"):
        front = p.read_text().split("---")[1]
        name = p.stem.removeprefix("tokendog-")
        allowed = re.search(r"^allowed-tools:\s*(.+)$", front, re.M).group(1)
        script = "python3 ${CLAUDE_PLUGIN_ROOT}/scripts/tokendog_cli.py " + name
        assert allowed in (f"Bash({script} *)", f"Bash({script})"), p.name


def test_commands_that_take_arguments_are_only_run_by_the_person():
    import re
    for p in CMD.glob("*.md"):
        front = p.read_text().split("---")[1]
        if re.search(r'^argument-hint:\s*"\S', front, re.M):
            assert "disable-model-invocation: true" in front, p.name
