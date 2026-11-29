"""Optional encrypted deployment entry point; the official adapter stays unchanged."""
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.live_storage import configure
from track4_service import main

if __name__ == "__main__":
    try:
        configure(Path(os.environ["LATTICELOCK_LIVE_ROOT"]))
    except Exception:
        print("Deployment storage unavailable.", file=sys.stderr)
        raise SystemExit(1)
    raise SystemExit(main())
