import sqlite3
import tools

def make_db(path):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE Album (AlbumId INTEGER, Title TEXT)")
    conn.commit()
    conn.close()

def test_get_table_columns(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    make_db(db)
    monkeypatch.setattr(tools, "DB_PATH", str(db))

    result = tools.get_table_columns("Album")

    assert result["table"] == "Album"
    assert result["columns"] == [
        {"name": "AlbumId", "type": "INTEGER"},
        {"name": "Title", "type": "TEXT"},
    ]

def test_unknown_table_returns_error(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    make_db(db)
    monkeypatch.setattr(tools, "DB_PATH", str(db))

    result = tools.get_table_columns("Nope")

    assert "error" in result