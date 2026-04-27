# -*- coding: utf-8 -*-
"""SOT (state.yaml) read adapter for the dashboard.

The dashboard is read-only on the SOT — only the Orchestrator/Team Lead may
write (Absolute Criterion 2). For dashboard-side ephemeral state (chat
history, last-seen menu version) we use a separate file so the SOT remains
canonical for workflow execution.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SOT_PATH = PROJECT_ROOT / "state.yaml"
DASHBOARD_LOG_DIR = PROJECT_ROOT / ".claude" / "dashboard-logs"


def read_sot() -> dict[str, Any]:
    """Read the SOT. Returns an empty dict if absent or invalid.

    Never raises — the dashboard must keep rendering even when the workflow
    has not been initialized yet.
    """
    if not SOT_PATH.exists():
        return {}
    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError:
        return {"_error": "PyYAML not installed; pip install pyyaml"}
    try:
        loaded = yaml.safe_load(SOT_PATH.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return {"_error": f"failed to read state.yaml: {exc}"}
    return loaded or {}


def state_summary() -> dict[str, Any]:
    """Produce a UI-friendly summary of the current SOT."""
    sot = read_sot()
    workflow = sot.get("workflow") or {}
    return {
        "project": workflow.get("name") or "StockSage-Local",
        "status": workflow.get("status") or "unknown",
        "current_step": workflow.get("current_step"),
        "data_freshness": _data_freshness(sot),
        "disclaimer_acknowledged": bool(sot.get("disclaimer_acknowledged")),
        "errors": [sot["_error"]] if sot.get("_error") else [],
    }


def _data_freshness(sot: dict[str, Any]) -> dict[str, Any]:
    """Surface F6.1 — last-updated timestamp / source / missing flag.

    The actual data layer populates this when it runs; until then we show a
    neutral placeholder rather than fake numbers (P4 — honesty).
    """
    df = sot.get("data_freshness") or {}
    return {
        "last_updated": df.get("last_updated"),
        "source": df.get("source"),
        "missing": df.get("missing"),
        "stale": df.get("stale"),
        "note": None if df else "데이터 인프라가 아직 초기화되지 않았습니다.",
    }


def append_chat(message: str, role: str) -> dict[str, Any]:
    """Append a chat message to the dashboard log.

    Stored as JSONL. The dashboard log is NOT part of the SOT — workflow
    execution must not depend on it.
    """
    DASHBOARD_LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = DASHBOARD_LOG_DIR / "chat.jsonl"
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "role": role,
        "message": message,
    }
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def read_chat(limit: int = 50) -> list[dict[str, Any]]:
    log_path = DASHBOARD_LOG_DIR / "chat.jsonl"
    if not log_path.exists():
        return []
    with log_path.open("r", encoding="utf-8") as fh:
        lines = fh.readlines()
    out: list[dict[str, Any]] = []
    for line in lines[-limit:]:
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out
