import json
import sqlite3

import pytest

from t4 import document_db
from t4.persistence import register, encode, decode


def test_sqlite_incremental_updates_and_deletions(tmp_path):
    path = tmp_path / "state.json"
    first = {"version": 1, "docs": {"a": [1, 2], "b": {"c": True}, "empty": {}}}
    document_db.write(path, json.dumps(first).encode())
    assert json.loads(document_db.read(path)) == first
    with sqlite3.connect(document_db.database(path)) as db:
        db.execute("CREATE TABLE changed(path TEXT)")
        db.execute("CREATE TRIGGER observe AFTER INSERT ON cells BEGIN INSERT INTO changed VALUES(new.path); END")
    second = {"version": 2, "docs": {"a": [1, 2], "empty": {}}}
    document_db.write(path, json.dumps(second).encode())
    assert json.loads(document_db.read(path)) == second
    with sqlite3.connect(document_db.database(path)) as db:
        assert db.execute("SELECT path FROM changed").fetchall() == [('["version"]',)]


def test_encrypted_cells_and_path_binding(tmp_path):
    aead = pytest.importorskip("cryptography.hazmat.primitives.ciphers.aead")
    import os
    cipher = aead.ChaCha20Poly1305(os.urandom(32))
    def encrypt(data, name):
        nonce = os.urandom(12)
        return nonce + cipher.encrypt(nonce, data, name)
    register(tmp_path, encrypt, lambda data, name: cipher.decrypt(data[:12], data[12:], name))
    path = tmp_path / "state.json"
    document_db.write(path, b'{"secret":"sensitive-message-body"}')
    assert json.loads(document_db.read(path))["secret"] == "sensitive-message-body"
    assert b"sensitive-message-body" not in document_db.database(path).read_bytes()
    encrypted = encode(tmp_path / "one", b"secret")
    with pytest.raises(ValueError):
        decode(tmp_path / "two", encrypted)
    with pytest.raises(ValueError):
        decode(tmp_path / "one", b"plaintext")


def test_node_store_sqlite_reopens_and_checks_integrity(tmp_path, monkeypatch):
    from t4.node.state import FileStore
    from t4.node.state import IntegrityError
    monkeypatch.setenv("LATTICELOCK_STORAGE", "sqlite")
    store = FileStore.create(tmp_path / "node", {"record": {"revoked": {"a": 1}}})
    monkeypatch.delenv("LATTICELOCK_STORAGE")
    with store.locked() as txn:
        assert txn.get("record")["revoked"] == {"a": 1}
        txn.put("record", {"revoked": {"a": 1, "b": 2}})
    with sqlite3.connect(store.directory / "state.sqlite3") as db:
        db.execute("UPDATE cells SET value='0' WHERE path=?", ('["version"]',))
    with pytest.raises(IntegrityError):
        with store.locked():
            pass


def test_migration_preserves_original_and_reopens(tmp_path, monkeypatch):
    from t4.node.state import FileStore
    monkeypatch.delenv("LATTICELOCK_STORAGE", raising=False)
    store = FileStore.create(tmp_path / "node", {"record": {"revoked": {"a": 1}}})
    path = store.directory / "state.json"
    original = path.read_bytes()
    document_db.migrate(path)
    # The JSON is kept as evidence but moved out of the way: it can no longer become the state.
    assert not path.exists() and document_db.migrated(path).read_bytes() == original
    with store.locked() as txn:
        assert txn.get("record")["revoked"] == {"a": 1}
        txn.put("record", {"revoked": {"a": 1, "b": 2}})
    with store.locked() as txn:
        assert txn.get("record")["revoked"]["b"] == 2


def test_missing_database_read_does_not_create_one(tmp_path):
    path = tmp_path / "state.json"
    with pytest.raises(ValueError, match="unreadable"):
        document_db.read(path)
    assert not document_db.database(path).exists()


def test_deleting_the_database_after_migration_does_not_revive_the_old_json(tmp_path, monkeypatch):
    from t4.api import IntegrityError
    from t4.node.common import NodeError
    from t4.node.state import FileStore

    monkeypatch.delenv("LATTICELOCK_STORAGE", raising=False)
    store = FileStore.create(tmp_path / "node", {"record": {"revoked": {}}})
    path = store.directory / "state.json"
    document_db.migrate(path)
    with store.locked() as txn:
        txn.put("record", {"revoked": {"a": 1}})
    for leftover in store.directory.glob("state.sqlite3*"):
        leftover.unlink()
    with pytest.raises((IntegrityError, NodeError)):
        with store.locked() as txn:
            txn.get("record")


def test_json_state_never_loads_sqlite():
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    out = subprocess.run([sys.executable, "-B", "-c", "import sys, t4.store, t4.node.state, t4.service; "
                          "print('sqlite3' in sys.modules)"], cwd=root, capture_output=True, text=True, check=True)
    assert out.stdout.strip() == "False"
