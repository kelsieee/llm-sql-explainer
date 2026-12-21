import sqlite3
import pytest
import tools
from ask_with_tools import ask_with_tools
from explain_json import explain_json
from fakes import FakeClient, text_reply, tool_reply

GOOD_JSON = '{"summary": "ok", "inputs": [], "outputs": [], "risks": []}'

def make_db(path):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE Album (AlbumId INTEGER, Title TEXT)")
    conn.commit()
    conn.close()

def test_tool_loop_runs_tool_and_returns_answer(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    make_db(db)
    monkeypatch.setattr(tools, "DB_PATH", str(db))
    fake = FakeClient([
        tool_reply("toolu_01", "get_table_columns", {"table": "Album"}),
        text_reply("Album has 2 columns"),
    ])

    answer = ask_with_tools("What columns does Album have?", client=fake)

    assert answer == "Album has 2 columns"
    assert len(fake.calls) == 2
    last = fake.calls[1][-1]
    assert last["role"] == "user"
    assert last["content"][0]["tool_use_id"] == "toolu_01"

def test_json_retries_once_then_succeeds():
    fake = FakeClient([text_reply("not json at all"), text_reply(GOOD_JSON)])

    result = explain_json("BEGIN NULL; END;", client=fake)

    assert result.summary == "ok"
    assert len(fake.calls) == 2

def test_json_gives_up_after_two_failures():
    fake = FakeClient([text_reply("nope"), text_reply("still nope")])

    with pytest.raises(ValueError):
        explain_json("BEGIN NULL; END;", client=fake)