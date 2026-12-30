"""External "seats" beside the Claude tiers: their model cards and the static routing file. Shadow only:
model-picker records what it would pick among seats and never recommends, launches or runs one.

A seat is a name the user configures in MODEL_PICKER_SEATS: `local:<model>` (a model on this machine, run by a
local agent CLI) or `cli:<name>:<model>` (another command-line agent). Each needs a card in the card file.

Nothing here raises on bad user input: loaders return what is usable plus a list of warnings.
"""

import json
import re
from pathlib import Path

SEAT_RE = re.compile(r"^(local:\S+|cli:[^:\s]+:\S+)$")
TIER_NAMES = ("haiku", "sonnet", "opus", "fable")
TEXT_FIELDS = ("can", "cannot", "latency")
CARD_FIELDS = ("name", "kind", "can", "cannot", "company_data", "cost_per_mtok", "latency")
TEXT_MAX = 500           # characters of a card field sent to the router
FILE_MAX = 256 * 1024    # a card or routing file is small; anything bigger is a mistake


def pattern_rx(pat):
    """A plain word ("review") matches at a word start (reviews, reviewer; not "preview"), anything else is a
    regex. Raises re.error."""
    return re.compile(r"\b" + re.escape(pat) if re.fullmatch(r"[\w -]+", pat) else pat, re.I)


def configured(cfg):
    """(seat names from MODEL_PICKER_SEATS, warnings). A JSON array or a comma-separated string."""
    raw = cfg.get("MODEL_PICKER_SEATS")
    if not raw:
        return [], []
    if isinstance(raw, str):
        try:
            raw = json.loads(raw) if raw.lstrip().startswith("[") else raw.split(",")
        except ValueError:
            return [], ["MODEL_PICKER_SEATS is not a valid JSON array"]
    if not isinstance(raw, list):
        return [], ["MODEL_PICKER_SEATS must be a list or a comma-separated string"]
    names, warnings = [], []
    for item in raw:
        name = str(item).strip()
        if not name:
            continue
        if not SEAT_RE.match(name):
            warnings.append(f"seat {name[:80]!r} skipped: use local:<model> or cli:<name>:<model>")
        elif name not in names:
            names.append(name)
    return names, warnings


def file_path(cfg, key, config_dir, default):
    value = cfg.get(key)
    return Path(str(value)).expanduser() if value else config_dir / default


def _read_json(path):
    if not path.is_file():
        raise FileNotFoundError(path)
    with open(path, "rb") as fh:
        data = fh.read(FILE_MAX + 1)
    if len(data) > FILE_MAX:
        raise ValueError("file is too large")
    return json.loads(data.decode("utf-8-sig"))


def _cost(value):
    """{"input", "output"} in $ per million tokens, or raise."""
    if not isinstance(value, dict):
        raise ValueError
    out = {}
    for key in ("input", "output"):
        n = value.get(key)
        if isinstance(n, bool) or not isinstance(n, (int, float)) or not 0 <= n < 1e6:
            raise ValueError
        out[key] = n
    return out


def _card(entry):
    """(card, None) or (None, why it was skipped)."""
    if not isinstance(entry, dict):
        return None, "not an object"
    name, kind = entry.get("name"), entry.get("kind")
    if not isinstance(name, str) or not name.strip():
        return None, "no name"
    name = name.strip()
    if kind == "tier":
        if name not in TIER_NAMES:
            return None, f"{name[:80]!r}: a tier card is named {', '.join(TIER_NAMES)}"
    elif kind == "seat":
        if not SEAT_RE.match(name):
            return None, f"{name[:80]!r}: a seat card is named local:<model> or cli:<name>:<model>"
        if not isinstance(entry.get("company_data"), bool):
            return None, f"{name[:80]!r}: a seat card needs company_data: true or false"
    else:
        return None, f"{name[:80]!r}: kind must be \"tier\" or \"seat\""
    if not isinstance(entry.get("can"), str) or not entry["can"].strip():
        return None, f"{name[:80]!r}: needs a \"can\" text"
    card = {"name": name, "kind": kind}
    for key in TEXT_FIELDS:
        value = entry.get(key)
        if value is None:
            continue
        if not isinstance(value, str):
            return None, f"{name[:80]!r}: {key} must be text"
        card[key] = " ".join(value.split())[:TEXT_MAX]
    if entry.get("company_data") is not None:
        if not isinstance(entry["company_data"], bool):
            return None, f"{name[:80]!r}: company_data must be true or false"
        card["company_data"] = entry["company_data"]
    if entry.get("cost_per_mtok") is not None:
        try:
            card["cost_per_mtok"] = _cost(entry["cost_per_mtok"])
        except ValueError:
            return None, f"{name[:80]!r}: cost_per_mtok must be {{\"input\": $, \"output\": $}}"
    return card, None


def load_cards(path):
    """({name: card}, warnings) from {"cards": [card, ...]}."""
    try:
        data = _read_json(path)
        entries = data.get("cards") if isinstance(data, dict) else None
        if not isinstance(entries, list):
            return {}, [f"card file {path}: expected {{\"cards\": [...]}}"]
        cards, warnings = {}, []
        for i, entry in enumerate(entries):
            card, why = _card(entry)
            if card is None:
                warnings.append(f"card {i + 1} skipped: {why}")
                continue
            unknown = sorted(str(k)[:40] for k in set(entry) - set(CARD_FIELDS))
            if unknown:
                warnings.append(f"card {card['name']!r}: unknown fields ignored: {', '.join(unknown)}")
            if card["name"] in cards:
                warnings.append(f"card {card['name']!r} is listed twice; the first one is used")
                continue
            cards[card["name"]] = card
        return cards, warnings
    except FileNotFoundError:
        return {}, [f"card file {path} not found"]
    except Exception as exc:  # unreadable, not JSON, too deeply nested: never more than a warning
        return {}, [f"card file {path} not readable ({type(exc).__name__})"]


def describe(card):
    """The card as a router reads it: the description of one choice."""
    parts = [f"Can: {card['can']}"]
    if card.get("cannot"):
        parts.append(f"Cannot: {card['cannot']}")
    if "company_data" in card:
        parts.append("Company data: allowed" if card["company_data"] else "Company data: NOT allowed")
    cost = card.get("cost_per_mtok")
    if cost:
        parts.append(cost_text(cost))
    if card.get("latency"):
        parts.append(f"Latency: {card['latency']}")
    return ". ".join(p.rstrip(". ") for p in parts) + "."


def cost_text(cost):
    if not cost["input"] and not cost["output"]:
        return "Cost: $0"
    return f"Cost: ${cost['input']:g} input / ${cost['output']:g} output per million tokens"


def load_routing(path, choices, required=False):
    """([(pattern regex, pattern, choice)], warnings) from {"task kind": "choice"}. A missing file is silent
    unless the user named it (required)."""
    try:
        data = _read_json(path)
        if not isinstance(data, dict):
            return [], [f"routing file {path}: expected an object of task kind -> seat"]
        routes, warnings = [], []
        for pat, choice in data.items():
            pat = pat.strip()
            if not pat or not isinstance(choice, str) or choice not in choices:
                warnings.append(f"route {pat[:80]!r} skipped: {str(choice)[:80]!r} is not a configured seat "
                                "or an available tier")
                continue
            try:
                routes.append((pattern_rx(pat), pat, choice))
            except re.error:
                warnings.append(f"route {pat[:80]!r} skipped: not a valid pattern")
        return routes, warnings
    except FileNotFoundError:
        return [], [f"routing file {path} not found"] if required else []
    except Exception as exc:
        return [], [f"routing file {path} not readable ({type(exc).__name__})"]


def static_pick(routes, text):
    """The first route in file order whose task kind matches, or None."""
    for rx, pat, choice in routes:
        if rx.search(text):
            return {"pick": choice, "rule": pat}
    return None
