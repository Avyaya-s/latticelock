"""Offline audit-archive migration with a private output folder (see t4/audit/migrate.py)."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from t4.audit.migrate import main  # noqa: E402
from tools.windows_private import make_private  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main(make_private=make_private if os.name == "nt" else None))
