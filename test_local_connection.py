import sqlite3
import pytest
import storage

def test_checkout_closes_after_commit_and_rollback(tmp_path, monkeypatch):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    path = tmp_path / "test.db"
    with storage.checkout(path) as db:
        db.execute("INSERT INTO jobs VALUES (?, ?)", ("ok", "{}"))
    with pytest.raises(sqlite3.ProgrammingError):
        db.execute("SELECT 1")
    with pytest.raises(ValueError):
        with storage.checkout(path) as db:
            db.execute("DELETE FROM jobs")
            raise ValueError("abort")
    with pytest.raises(sqlite3.ProgrammingError):
        db.execute("SELECT 1")
    with storage.checkout(path) as db:
        assert db.execute("SELECT id FROM jobs").fetchone()[0] == "ok"
    path.unlink()
