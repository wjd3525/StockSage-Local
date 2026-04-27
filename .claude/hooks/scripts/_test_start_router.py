#!/usr/bin/env python3
"""Regression tests for start_router.py — the StockSage-Local Smart Router.

The single most important invariant: the menu must NEVER expose
"Infrastructure Build re-run" in any language, casing, or spacing variant.
A failure here means a developer-only destructive path leaked into the
end-user "use" mode — the very thing the user explicitly forbade.

Usage:
    python3 _test_start_router.py
    # exit 0 = pass, non-zero = fail with diagnostic output
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Callable

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import start_router  # noqa: E402  (imported after sys.path manipulation)


# ---------------------------------------------------------------------------
# Test framework — minimal, dependency-free
# ---------------------------------------------------------------------------

_FAILURES: list[str] = []
_PASSED = 0


def check(condition: bool, label: str) -> None:
    global _PASSED
    if condition:
        _PASSED += 1
    else:
        _FAILURES.append(label)


def case(name: str) -> Callable[[Callable[[], None]], Callable[[], None]]:
    def decorator(fn: Callable[[], None]) -> Callable[[], None]:
        try:
            fn()
        except AssertionError as exc:
            _FAILURES.append(f"[{name}] AssertionError: {exc}")
        except Exception as exc:  # noqa: BLE001
            _FAILURES.append(f"[{name}] {type(exc).__name__}: {exc}")
        return fn
    return decorator


# ---------------------------------------------------------------------------
# Trigger detection
# ---------------------------------------------------------------------------

@case("trigger: Korean exact matches")
def _t1() -> None:
    for trig in ("시작", "시작하자", "시작하라", "시작해줘", "워크플로우를 시작하자", "작업을 시작하자"):
        check(start_router.is_start_command(trig), f"{trig!r} should be a start trigger")


@case("trigger: English exact matches")
def _t2() -> None:
    for trig in ("start", "Start", "  START ", "let's start", "lets start", "begin", "go"):
        check(start_router.is_start_command(trig), f"{trig!r} should be a start trigger")


@case("trigger: negatives")
def _t3() -> None:
    for nontrig in ("delete everything", "starvation", "stop", "", "  ", "rebuild infrastructure"):
        check(not start_router.is_start_command(nontrig), f"{nontrig!r} must NOT be a start trigger")


@case("trigger: non-string defensive")
def _t4() -> None:
    check(not start_router.is_start_command(None), "None must not be a trigger")
    check(not start_router.is_start_command(123), "int must not be a trigger")
    check(not start_router.is_start_command([]), "list must not be a trigger")


# ---------------------------------------------------------------------------
# Infrastructure Build re-run exclusion — the load-bearing invariant
# ---------------------------------------------------------------------------

@case("exclusion: detector matches Korean variants")
def _e1() -> None:
    for label in (
        "Infrastructure Build 재실행",
        "infrastructure-build-rerun",
        "Infra Build Re-run",
        "INFRA_BUILD_RERUN",
        "데이터 인프라 재구축",
        "데이터인프라재실행",
        "인프라 빌드",
        "인프라 재실행",
        "rebuild infrastructure",
        "Rebuild Infra",
        "infra rebuild",
    ):
        check(start_router.is_infra_rebuild(label), f"{label!r} must be detected as infra rebuild")


@case("exclusion: detector ignores benign labels")
def _e2() -> None:
    for label in (
        "Stock Screener",
        "백테스트",
        "User Guide",
        "Settings",
        "data status",  # 'data status' must not match — no 'infra' token
        "infra-vision",  # contains 'infra' but no build/rebuild/rerun token
    ):
        check(
            not start_router.is_infra_rebuild(label),
            f"{label!r} must NOT be flagged as infra rebuild",
        )


@case("exclusion: menu never contains infra rebuild — default state")
def _e3() -> None:
    menu = start_router.build_menu(None)
    for mode in menu["modes"]:
        for field in ("id", "title_ko", "title_en"):
            value = mode.get(field, "")
            check(
                not start_router.is_infra_rebuild(value),
                f"menu mode field {field}={value!r} leaked an infra rebuild label",
            )
    check(
        "infrastructure-build-rerun" in menu.get("excluded_categories", []),
        "menu must declare 'infrastructure-build-rerun' as an excluded category",
    )


@case("exclusion: menu never contains infra rebuild — under workflow=failed")
def _e4() -> None:
    """Even when the workflow is in a failed state — the most likely moment a
    developer-mindset user would try to 're-run infrastructure build' — the
    menu must stay clean."""
    import tempfile
    import textwrap
    try:
        import yaml  # type: ignore[import-untyped]
    except ImportError:
        # PyYAML missing is acceptable; the loader will return None and the
        # menu falls back to the default-state path which is already covered.
        return
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "state.yaml"
        path.write_text(
            textwrap.dedent(
                """
                workflow:
                  name: StockSage-Local
                  status: failed
                  current_step: 7
                """
            ).strip(),
            encoding="utf-8",
        )
        menu = start_router.build_menu(path)
        for mode in menu["modes"]:
            for field in ("id", "title_ko", "title_en"):
                value = mode.get(field, "")
                check(
                    not start_router.is_infra_rebuild(value),
                    f"failed-state menu leaked infra rebuild in {field}={value!r}",
                )


@case("exclusion: cannot be reintroduced via PRODUCT_EXECUTION_MODES tampering")
def _e5() -> None:
    """If a future contributor adds an infra-rebuild entry to the canonical
    list, build_menu must still strip it. This guards against accidental
    reintroduction."""
    original = start_router.PRODUCT_EXECUTION_MODES
    poisoned = original + (
        {
            "id": "infra-build-rerun",
            "title_ko": "Infrastructure Build 재실행",
            "title_en": "Re-run Infrastructure Build",
            "summary": "developer escape hatch",
            "feature_ref": "(dev)",
        },
    )
    start_router.PRODUCT_EXECUTION_MODES = poisoned  # type: ignore[assignment]
    try:
        menu = start_router.build_menu(None)
        for mode in menu["modes"]:
            check(
                not start_router.is_infra_rebuild(mode.get("id", ""))
                and not start_router.is_infra_rebuild(mode.get("title_ko", ""))
                and not start_router.is_infra_rebuild(mode.get("title_en", "")),
                f"poisoned mode {mode.get('id')!r} leaked into the menu — defense-in-depth failed",
            )
    finally:
        start_router.PRODUCT_EXECUTION_MODES = original  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Menu shape
# ---------------------------------------------------------------------------

@case("menu: first screen is user-guide")
def _m1() -> None:
    menu = start_router.build_menu(None)
    check(menu.get("first_screen") == "user-guide", "first_screen must be 'user-guide'")
    check(menu["modes"][0]["id"] == "user-guide", "first menu entry must be the user guide")
    check(menu["modes"][0].get("first_screen") is True, "user-guide must carry first_screen=True")


@case("menu: required core features present (F15-F18)")
def _m2() -> None:
    ids = {mode["id"] for mode in start_router.build_menu(None)["modes"]}
    for required in ("screener", "backtest", "report-card", "portfolio"):
        check(required in ids, f"menu must include {required!r} (PRD §4.3 core feature)")


@case("menu: universal chat present")
def _m3() -> None:
    ids = {mode["id"] for mode in start_router.build_menu(None)["modes"]}
    check("chat" in ids, "menu must include the universal chat interface")


@case("menu: human renderer marks excluded category")
def _m4() -> None:
    text = start_router._render_human(start_router.build_menu(None))
    check("Infrastructure Build 재실행" in text, "rendered text must explicitly note the exclusion")
    check("제외" in text or "excluded" in text.lower(), "rendered text must mention exclusion")


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------

def main() -> int:
    total = _PASSED + len(_FAILURES)
    if _FAILURES:
        print(f"FAIL: {len(_FAILURES)}/{total} checks failed", file=sys.stderr)
        for f in _FAILURES:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print(f"OK: {_PASSED}/{total} checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
