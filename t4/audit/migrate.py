"""Offline migration of legacy archives into a NEW directory; source files stay intact.

python tools/migrate_audit.py --live OLD_LOG --archive OLD_ARCHIVE --out NEW_ROOT
(``python -m t4.audit.migrate`` works on POSIX; on Windows it refuses, because the output holds
the signing key and the private-folder tool lives in ``tools/``, which ``t4/`` must not import.)
The completed output has live/ and archive/ folders and migration.json. Stop writers
before invoking this command and point the deployment at the verified output afterward.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

from t4.audit.archive import segments, _is_once, _fsync_file
from t4.audit.log import (AuditError, AuditLog, ANCHOR_TYPE, SEGMENT_NAME,
                          anchor_message, checkpoint_message, load_signer,
                          once_digest, canonical, _write_atomically, GENESIS_HASH,
                          _fsync_directory)
from t4.audit.verify import verify_log
from t4.crypto import sig


def migrate(live: Path, archive: Path, output: Path, *, make_private=None) -> dict:
    live, archive, output = (Path(p).resolve() for p in (live, archive, output))
    if output.exists() or any(p == output or p in output.parents or output in p.parents for p in (live, archive)):
        raise AuditError("migration needs a new, separate output directory")
    signer = load_signer(live)
    if signer is None:
        raise AuditError("the original signing key is required")
    if os.name == "nt" and make_private is None:
        raise AuditError("on Windows run tools/migrate_audit.py, which makes the output private")
    output.mkdir(mode=0o700, parents=True)
    if make_private is not None:
        make_private(output)
    (output / "archive").mkdir(mode=0o700)
    previous = (0, GENESIS_HASH)
    mark = {"epoch": 0, "generation": 0}
    once: set[str] = set()
    new_anchor = None

    def copy_checked(source, target):
        nonlocal previous
        old = source / SEGMENT_NAME
        if old.exists():
            record = json.loads(old.read_bytes())
            message = (anchor_message(record) if record.get("type") == ANCHOR_TYPE else
                       checkpoint_message(record["seq"], record["hash"], record["ts"]))
            if not sig.verify(signer.public_key, message, bytes.fromhex(record["sig"])):
                raise AuditError("old anchor signature failed")
            if (record["seq"], record["hash"]) != previous:
                raise AuditError("missing or reordered source segments")
        elif previous[0]:
            raise AuditError("source segment has no continuity anchor")
        shutil.copytree(source, target)
        if new_anchor is not None:
            _write_atomically(target / SEGMENT_NAME, canonical(new_anchor))
        pin_file = source / "pin.json"
        pin = json.loads(pin_file.read_bytes()) if pin_file.exists() else None
        report = verify_log(target, pin, signer.public_key)
        if not report.ok:
            raise AuditError("source segment does not verify")
        if pin is not None and report.head_hash != pin["hash"]:
            raise AuditError("archive pin does not cover the complete segment")
        return pin

    for number, source in enumerate(segments(archive), 1):
        target = output / "archive" / f"segment-{number:06d}"
        pin = copy_checked(source, target)
        if pin is None:
            raise AuditError("archived segment has no pin")
        for entry in AuditLog(target, None).iter_entries():
            for field in mark:
                value = entry["detail"].get(field)
                if type(value) is int:
                    mark[field] = max(mark[field], value)
            if _is_once(entry):
                once.add(once_digest(entry["request_id"], entry["rule"]))
        previous = (pin["seq"], pin["hash"])
        new_anchor = {"type": ANCHOR_TYPE, "seq": pin["seq"], "hash": pin["hash"], "ts": pin["ts"],
                      "segment": number, "watermark": dict(mark), "once": sorted(once)}
        new_anchor["sig"] = signer.sign(anchor_message(new_anchor)).hex()
        _write_atomically(target / "next-anchor.json", canonical(new_anchor))
    copy_checked(live, output / "live")
    result = {"version": 1, "segments": len(segments(archive)), "watermark": mark, "complete": True}
    for path in output.rglob("*"):
        if path.is_file():
            _fsync_file(path)
    _write_atomically(output / "migration.json", canonical(result))
    _fsync_directory(output)
    return result


def main(argv=None, make_private=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("live", "archive", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        print(json.dumps(migrate(args.live, args.archive, args.out, make_private=make_private)))
        return 0
    except (AuditError, OSError, ValueError, KeyError, TypeError):
        print("Migration failed; sources unchanged. Do not deploy incomplete output.")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
