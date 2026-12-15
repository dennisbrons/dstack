import json
import sys
from pathlib import Path

import pr_watch
import pytest

KEY = "my-pr:acme/repo#7"
URL = "https://github.com/acme/repo/pull/7"


def test_loading_state_strips_a_carriage_return_from_keys_and_values() -> None:
    prs = pr_watch.stripped_prs({KEY + "\r": {"url": URL + "\r", "thread_link": " link-7\r\n", "rounds": 1}})
    assert prs == {KEY: {"url": URL, "thread_link": "link-7", "rounds": 1}}


def test_link_from_a_windows_bash_loop_stores_clean_values(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    state_file = tmp_path / "state.json"
    monkeypatch.setattr(pr_watch, "STATE_FILE", state_file)
    monkeypatch.setattr(sys, "argv", ["pr_watch.py", "link", "--key", KEY + "\r", "--url", URL + "\r",
                                      "--thread-id", "t7\r", "--thread-link", "link-7\r"])
    assert pr_watch.main() == 0
    stored = json.loads(state_file.read_text(encoding="utf-8"))["prs"]
    assert stored == {KEY: {"url": URL, "thread_id": "t7", "thread_link": "link-7"}}
