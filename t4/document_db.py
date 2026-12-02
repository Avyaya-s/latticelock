"""Optional SQLite persistence with indexed leaf records and atomic incremental writes.

Existing JSON directories remain JSON. Set LATTICELOCK_STORAGE=sqlite for new
directories. Once created, the database is discovered automatically. The state
envelope's existing integrity tag still authenticates the reconstructed document.
"""
import hashlib
import json
import os
from pathlib import Path

from t4.persistence import encode, decode


def database(path):
    return Path(path).with_suffix(".sqlite3")


def enabled(path):
    return database(path).exists() or (os.environ.get("LATTICELOCK_STORAGE") == "sqlite" and not Path(path).exists())


def exists(path):
    return database(path).exists() or Path(path).exists()


def _connect(path, *, readonly=False):
    import sqlite3  # only when a database is used: JSON deployments never load it

    if readonly:
        return sqlite3.connect(database(path).resolve().as_uri() + "?mode=ro",
                               uri=True, timeout=15, isolation_level=None)
    connection = sqlite3.connect(database(path), timeout=15, isolation_level=None)
    connection.execute("PRAGMA synchronous=FULL")
    connection.execute("PRAGMA journal_mode=WAL")
    return connection


def _slot(path, key):
    return Path(path).with_name("cell-" + hashlib.sha256(key.encode()).hexdigest())


def _flatten(value, prefix=()):
    if isinstance(value, dict) and value:
        for key, child in value.items():
            yield from _flatten(child, prefix + (key,))
    else:
        yield json.dumps(prefix, separators=(",", ":")), json.dumps(value, separators=(",", ":"), ensure_ascii=True).encode()


def write(path, raw):
    values = dict(_flatten(json.loads(raw)))
    connection = _connect(path)
    try:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute("CREATE TABLE IF NOT EXISTS cells (path TEXT PRIMARY KEY, value BLOB NOT NULL) WITHOUT ROWID")
        existing = dict(connection.execute("SELECT path, value FROM cells"))
        for key, value in values.items():
            if key in existing and decode(_slot(path, key), existing[key]) == value:
                continue
            connection.execute("INSERT OR REPLACE INTO cells VALUES (?, ?)", (key, encode(_slot(path, key), value)))
        connection.executemany("DELETE FROM cells WHERE path=?", ((key,) for key in existing.keys() - values.keys()))
        connection.execute("COMMIT")
    except BaseException:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        raise
    finally:
        connection.close()


def read(path):
    import sqlite3

    try:
        return _read(path)
    except sqlite3.Error:
        raise ValueError("state database is missing or unreadable") from None


def _read(path):
    connection = _connect(path, readonly=True)
    try:
        connection.execute("BEGIN")
        rows = list(connection.execute("SELECT path, value FROM cells"))
        if not rows:
            raise ValueError("empty state database")
        result = {}
        for key, raw in rows:
            parts = json.loads(key)
            value = json.loads(decode(_slot(path, key), raw))
            if not parts:
                result = value
                continue
            target = result
            for part in parts[:-1]:
                target = target.setdefault(part, {})
            target[parts[-1]] = value
        return json.dumps(result, separators=(",", ":"), ensure_ascii=True).encode()
    finally:
        connection.close()


def migrate(path):
    """Offline JSON-to-SQLite conversion. Stop all users of this directory first.

    After the database verifies, the JSON file is renamed to ``state.json.migrated``
    (its bytes are kept as evidence). Left in place, it would become the live state
    again if the database were deleted, silently undoing every later change; renamed,
    a missing database is a missing state and fails closed.
    """
    path = Path(path)
    if database(path).exists():
        raise ValueError("database already exists")
    raw = decode(path, path.read_bytes())
    # Validate an existing integrity envelope before creating any output.
    document = json.loads(raw)
    if "docs" in document:
        from t4.store import FileStore
        with FileStore(path.parent).locked():
            pass
    elif "records" in document:
        from t4.node.state import FileStore
        with FileStore(path.parent).locked():
            pass
    else:
        raise ValueError("not a supported state document")
    write(path, raw)
    if json.loads(read(path)) != document:
        raise ValueError("migration verification failed")
    os.replace(path, migrated(path))
    return database(path)


def migrated(path):
    return Path(path).with_name(Path(path).name + ".migrated")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Offline JSON-to-SQLite migration; stop writers first.")
    parser.add_argument("state", type=Path)
    args = parser.parse_args()
    print(migrate(args.state))
