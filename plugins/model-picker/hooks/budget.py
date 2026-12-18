"""Daily spend vs a soft cap, read from a local JSON file (MODEL_PICKER_BUDGET_FILE).

model-picker never computes spend and never writes this file: another tool keeps it fresh. Expected shape
(schema v1, one JSON object):

    {"v": 1, "day": "YYYY-MM-DD", "tz": "<IANA zone>", "usd": <number>, "cap": <number>,
     "over": <bool>, "updated": "<UTC ISO 8601>"}

Anything else (missing file, bad JSON, another schema, another day in the file's own time zone, older than
MODEL_PICKER_BUDGET_MAX_AGE minutes, a cap that is not positive) is "unknown": no signal, nothing changes.

Levels (fractions of the cap, fixed): note >= 50%, near >= 80%, high >= 95%, over >= 100% (or "over": true).
The cap itself always comes from the file; model-picker holds no copy of it.
"""

import json
import math
import os
import stat
from datetime import datetime, timezone
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover - Python < 3.9
    ZoneInfo = None

SCHEMA = 1
MAX_BYTES = 64 * 1024
DEFAULT_MAX_AGE_MIN = 15.0
FUTURE_SLACK_S = 300  # a clock a few minutes ahead is fine; further ahead is not trusted
# (level, minimum fraction of the cap), strongest first.
LEVELS = (("over", 1.0), ("high", 0.95), ("near", 0.8), ("note", 0.5))
RANK = {"ok": 0, "note": 1, "near": 2, "high": 3, "over": 4}


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _parse_utc(text):
    if not isinstance(text, str) or not text:
        return None
    try:
        stamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    return stamp if stamp.tzinfo else None


def read(cfg, now=None):
    """The spend signal as a dict (usd, cap, pct, level, day), or None when the file gives no usable signal.
    Never raises: a bad setting (an unknown ~user path, a huge MAX_AGE) must not cost a launch or a router call."""
    try:
        return _read(cfg, now)
    except Exception:
        return None


def _read(cfg, now=None):
    path = cfg.get("MODEL_PICKER_BUDGET_FILE")
    if not path or ZoneInfo is None:
        return None
    try:
        p = Path(str(path)).expanduser()
        if not stat.S_ISREG(os.stat(p).st_mode):
            return None  # a FIFO or device could block the hook until its timeout
        with p.open("rb") as fh:
            raw = fh.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            return None
        data = json.loads(raw.decode("utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict) or data.get("v") != SCHEMA:
        return None
    usd, cap = _number(data.get("usd")), _number(data.get("cap"))
    if usd is None or cap is None or usd < 0 or cap <= 0:
        return None
    try:
        zone = ZoneInfo(str(data.get("tz") or ""))
    except Exception:
        return None
    now = now if now is not None else datetime.now(timezone.utc)
    if data.get("day") != now.astimezone(zone).date().isoformat():
        return None  # yesterday's total says nothing about today
    updated = _parse_utc(data.get("updated"))
    if updated is None:
        return None
    try:
        max_age = float(cfg.get("MODEL_PICKER_BUDGET_MAX_AGE"))
    except (TypeError, ValueError):
        max_age = DEFAULT_MAX_AGE_MIN
    if not math.isfinite(max_age) or max_age <= 0:
        max_age = DEFAULT_MAX_AGE_MIN  # nan/inf would switch the stale check off; 0 would switch the signal off
    age = (now - updated).total_seconds()
    if age > max_age * 60 or age < -FUTURE_SLACK_S:
        return None
    pct = usd / cap
    level = "over" if data.get("over") is True else next((name for name, at in LEVELS if pct >= at), "ok")
    return {"usd": round(usd, 2), "cap": round(cap, 2), "pct": round(pct, 4), "level": level, "day": data["day"]}


def money(value):
    return f"${value:,.0f}" if value >= 10 else f"${value:,.2f}"


def summary(b):
    """'spend ~$85 of $100 cap (85%)'. The percent rounds down, so 99.6% never reads as 100% (not yet over)."""
    return f"spend ~{money(b['usd'])} of {money(b['cap'])} cap ({math.floor(round(b['pct'] * 100, 6))}%)"
