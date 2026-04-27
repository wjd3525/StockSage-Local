#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Smart Router for the StockSage-Local Product Execution (Use) Mode.

Routes natural-language "start" commands to the user-facing entry point.
Hard-excludes any "Infrastructure Build re-run" options from the menu.

Outputs structured JSON to stdout. Callers (slash command, dashboard, hook)
parse the JSON and render it appropriately.

Why: end users entering through "시작하자" / "start" must NEVER be offered
the developer-facing infrastructure rebuild path — it is destructive (rebuilds
the data layer from scratch) and is irrelevant to the use-mode persona.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

# Windows consoles default to cp949/cp1252 which cannot encode the Korean text
# below. Reconfigure stdout/stderr to UTF-8 so the same script works across
# Windows, macOS, and Linux without ad-hoc encoding wrappers in callers.
for _stream in (sys.stdout, sys.stderr):
    _reconf = getattr(_stream, "reconfigure", None)
    if callable(_reconf):
        try:
            _reconf(encoding="utf-8", errors="replace")
        except (OSError, ValueError):
            pass

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

PROJECT_NAME = "StockSage-Local"

# Natural-language triggers that should land users in product execution mode.
# Match is case-insensitive, accent-insensitive, and whitespace-tolerant.
START_TRIGGERS = (
    "시작",
    "시작하자",
    "시작하라",
    "시작해",
    "시작해줘",
    "시작합시다",
    "워크플로우를 시작하자",
    "워크플로우 시작",
    "작업을 시작하자",
    "작업 시작",
    "start",
    "lets start",
    "let's start",
    "begin",
    "go",
    "kickoff",
    "kick off",
)

# Patterns that identify "Infrastructure Build re-run" in any form.
# These are HARD-EXCLUDED from the start menu — non-negotiable.
INFRA_REBUILD_PATTERNS = (
    re.compile(r"infra(?:structure)?[ _-]*(?:build|rebuild|re[ _-]?run)", re.I),
    re.compile(r"data[ _-]*infra", re.I),
    re.compile(r"rebuild[ _-]*infra", re.I),
    re.compile(r"인프라[ _-]*(?:빌드|재구축|재실행)", re.I),
    re.compile(r"데이터[ _-]*인프라[ _-]*(?:재구축|재실행)", re.I),
    re.compile(r"infrastructure[ _-]*build[ _-]*재실행", re.I),
)

# Canonical execution modes shown to end users.
# Sourced from prompt/prd.md F14-F23 (the four core features + supporting modes).
# Order matters: the user guide MUST be first to satisfy the "사용자 안내 모드"
# first-screen requirement.
PRODUCT_EXECUTION_MODES: tuple[dict[str, Any], ...] = (
    {
        "id": "user-guide",
        "title_ko": "사용자 안내 모드",
        "title_en": "User Guide",
        "summary": "첫 사용자를 위한 5분 가이드 — 데이터 갱신·디스클레이머·핵심 4기능 탐색",
        "feature_ref": "F20, F22",
        "first_screen": True,
    },
    {
        "id": "screener",
        "title_ko": "종목 스크리너",
        "title_en": "Stock Screener",
        "summary": "재무·기술적·퀀트 팩터로 종목 필터링 (F15)",
        "feature_ref": "F15",
    },
    {
        "id": "backtest",
        "title_ko": "백테스트 시뮬레이터",
        "title_en": "Backtest Simulator",
        "summary": "사용자 룰을 과거 데이터로 검증 — 편향 검출 보고서 동반 (F16)",
        "feature_ref": "F16",
    },
    {
        "id": "report-card",
        "title_ko": "종목 리포트 카드",
        "title_en": "Stock Report Card",
        "summary": "1종목 1페이지 자동 생성 — 재무·기술·공시·리스크 통합 (F17)",
        "feature_ref": "F17",
    },
    {
        "id": "portfolio",
        "title_ko": "포트폴리오 트래커",
        "title_en": "Portfolio Tracker",
        "summary": "보유 종목 손익·세후 수익률·집중도·상관행렬 (F18)",
        "feature_ref": "F18",
    },
    {
        "id": "alerts",
        "title_ko": "알림 센터",
        "title_en": "Alert Center",
        "summary": "가격·공시·실적 이벤트 알림 — Windows Toast 기본 (F19)",
        "feature_ref": "F19",
    },
    {
        "id": "track-record",
        "title_ko": "트랙 레코드",
        "title_en": "Track Record",
        "summary": "시스템이 낸 모든 추천·시그널의 사후 결과 전수 공개 (F23)",
        "feature_ref": "F23",
    },
    {
        "id": "data-status",
        "title_ko": "데이터 상태 확인",
        "title_en": "Data Status",
        "summary": "최종 갱신 시각·소스·결측 현황·API 한도 (F6)",
        "feature_ref": "F6",
    },
    {
        "id": "settings",
        "title_ko": "설정",
        "title_en": "Settings",
        "summary": "API 키·갱신 주기·백업 폴더·알림 채널 (F21)",
        "feature_ref": "F21",
    },
    {
        "id": "chat",
        "title_ko": "범용 채팅 인터페이스",
        "title_en": "Universal Chat",
        "summary": "자연어로 모든 기능에 접근 — 새 기능 추가 시 UI 변경 불필요",
        "feature_ref": "(meta)",
    },
)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def is_start_command(text: str) -> bool:
    """True if the user input is a 'start' trigger."""
    if not isinstance(text, str):
        return False
    normalized = text.strip().lower()
    if not normalized:
        return False
    for trigger in START_TRIGGERS:
        if normalized == trigger.lower():
            return True
    # Substring match for the highest-confidence Korean triggers
    for trigger in ("시작하자", "워크플로우 시작", "작업 시작"):
        if trigger in normalized:
            return True
    return False


def is_infra_rebuild(label: str) -> bool:
    """True if the label refers to Infrastructure Build re-run in any language."""
    if not isinstance(label, str):
        return False
    return any(p.search(label) for p in INFRA_REBUILD_PATTERNS)


def build_menu(state_path: Path | None = None) -> dict[str, Any]:
    """Build the product execution mode menu.

    Hard-excludes Infrastructure Build re-run. Reads optional state.yaml to
    enrich the menu (e.g., mark options unavailable until prerequisites are met),
    but the exclusion is enforced regardless of state.
    """
    state = _load_state(state_path)
    modes: list[dict[str, Any]] = []
    for mode in PRODUCT_EXECUTION_MODES:
        # Defense in depth: even if PRODUCT_EXECUTION_MODES is mutated later,
        # the rebuild filter applies to every entry.
        if is_infra_rebuild(mode.get("id", "")) or is_infra_rebuild(mode.get("title_ko", "")) or is_infra_rebuild(mode.get("title_en", "")):
            continue
        entry = dict(mode)
        entry["enabled"] = _is_mode_enabled(mode["id"], state)
        modes.append(entry)
    return {
        "project": PROJECT_NAME,
        "entry": "product-execution-mode",
        "first_screen": "user-guide",
        "modes": modes,
        "excluded_categories": ["infrastructure-build-rerun"],
        "state_present": state is not None,
    }


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _load_state(path: Path | None) -> dict[str, Any] | None:
    if path is None:
        return None
    if not path.exists():
        return None
    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError:
        return None
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return None


def _is_mode_enabled(mode_id: str, state: dict[str, Any] | None) -> bool:
    """Whether a mode is currently usable.

    Defaults to True. State-driven gating (e.g., "screener requires data
    infrastructure to be initialized") is added here as the system matures.
    """
    if state is None:
        return True
    workflow = state.get("workflow") or {}
    status = workflow.get("status")
    # If the workflow is in a failed state, only data-status and settings are enabled.
    if status == "failed" and mode_id not in {"data-status", "settings", "user-guide", "chat"}:
        return False
    return True


def _render_human(menu: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append(f"# {menu['project']} — Product Execution Mode")
    lines.append("")
    lines.append("사용자 안내 모드부터 시작합니다. 원하는 번호를 입력하거나, 채팅창에 자연어로 요청하세요.")
    lines.append("")
    for i, mode in enumerate(menu["modes"], start=1):
        enabled = "" if mode["enabled"] else " (대기 — 선행 단계 필요)"
        marker = " ★" if mode.get("first_screen") else ""
        lines.append(f"{i}. **{mode['title_ko']}** ({mode['title_en']}){marker}{enabled}")
        lines.append(f"   - {mode['summary']}")
        lines.append(f"   - 기능 참조: {mode['feature_ref']}")
    lines.append("")
    lines.append("※ Infrastructure Build 재실행은 사용자 모드 메뉴에서 제외되었습니다 (개발자 전용 경로).")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="StockSage-Local Smart Router")
    parser.add_argument(
        "--format",
        choices=("json", "human"),
        default="human",
        help="Output format. JSON for programmatic callers (dashboard), human for slash command.",
    )
    parser.add_argument(
        "--state",
        type=Path,
        default=None,
        help="Path to workflow state.yaml (optional).",
    )
    parser.add_argument(
        "--check",
        type=str,
        default=None,
        help="If provided, prints 'true'/'false' for whether the input is a start trigger.",
    )
    args = parser.parse_args(argv)

    if args.check is not None:
        print("true" if is_start_command(args.check) else "false")
        return 0

    menu = build_menu(args.state)
    if args.format == "json":
        json.dump(menu, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        sys.stdout.write(_render_human(menu) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
