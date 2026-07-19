from pathlib import Path


def test_patch_commands_ignore_context_only_whitespace_changes() -> None:
    source = (Path(__file__).parents[1] / "fetch_repos.py").read_text(
        encoding="utf-8"
    )

    assert source.count('"--ignore-space-change"') == 3
