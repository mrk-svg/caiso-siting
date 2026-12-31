"""Read the latest two CAISO snapshots for a local, evidence-limited node watchlist."""
from datetime import date
from pathlib import Path

import pandas as pd

from . import diff
from .config import SNAPSHOTS


def _keyed(frame: pd.DataFrame) -> pd.DataFrame:
    """Exclude rows without a consistent report and queue-position key."""
    key = frame.index.to_series().astype("string")
    report = frame["report"].astype("string").str.strip()
    pos = frame["queue_position"].astype("string").str.strip()
    valid = (report.isin(["PUBLIC", "C15"]) & pos.notna()
             & ~pos.str.lower().isin(["", "nan", "none", "<na>"])
             & key.eq(report + ":" + pos))
    return frame.loc[valid.fillna(False)]


def latest_node_changes(nodes: pd.DataFrame, snapshots: Path | None = None, today=None):
    """Return (range, changes by node); None range means evidence unavailable, not no change."""
    required = {"node_key", "utility", "utility_unambiguous"}
    if not required.issubset(nodes.columns):
        return None, {}
    root = SNAPSHOTS if snapshots is None else snapshots
    dirs = []
    now = date.fromisoformat(today) if isinstance(today, str) else (today or date.today())
    for p in root.glob("????-??-??"):
        try:
            d = date.fromisoformat(p.name)
        except ValueError:
            continue
        if d <= now and (p / "projects.csv").is_file():
            dirs.append(p)
    dirs.sort(key=lambda p: p.name)
    if len(dirs) < 2:
        return None, {}
    old, new = dirs[-2:]
    try:
        a, b = diff.load_snapshot(old), diff.load_snapshot(new)
        needed = set(diff.TRACKED) | {"report", "queue_position"}
        if not (a.index.is_unique and b.index.is_unique and needed.issubset(a.columns)
                and needed.issubset(b.columns) and len(a) and len(b)):
            return None, {}
        a, b = _keyed(a), _keyed(b)
        if not len(a) or not len(b):
            return None, {}
        changes, _ = diff.diff(a, b, old.name, new.name)
    except (OSError, ValueError, KeyError, TypeError, UnicodeError, pd.errors.ParserError):
        return None, {}
    n = nodes.copy()
    n = n[~n.node_key.duplicated(keep=False) & n.utility_unambiguous.eq(1)]
    allowed = {str(r.node_key): str(r.utility).strip().upper() for r in n.itertuples()
               if pd.notna(r.node_key) and pd.notna(r.utility) and str(r.utility).strip()}
    result = {}
    for c in changes.itertuples(index=False):
        roles = {}
        for frame, role in ((a, "old"), (b, "new")):
            if c.key not in frame.index:
                continue
            row = frame.loc[c.key]
            if pd.isna(row.node_key) or pd.isna(row.utility):
                continue
            key, utility = str(row.node_key), str(row.utility).strip().upper()
            if key in allowed and utility == allowed[key]:
                roles.setdefault(key, []).append(role)
        for key, role in roles.items():
            result.setdefault(key, []).append({
                "key": c.key, "change": c.change, "project": c.project,
                "detail": c.detail, "role": "/".join(role),
            })
    return f"{old.name} to {new.name}", result
