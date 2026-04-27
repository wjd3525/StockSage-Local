---
description: "StockSage-Local Product Execution Mode 진입 — '시작/start/시작하자' 등 자연어 명령으로도 호출됨"
---

# /start — Product Execution (Use) Mode

이 슬래시 커맨드는 **StockSage-Local 자식 시스템의 사용자(End-User) 모드**로 진입한다.

## 자연어 트리거

다음 중 하나라도 사용자가 입력하면 이 커맨드를 호출하라:

- 한국어: "시작", "시작하자", "시작하라", "시작해", "시작해줘", "시작합시다", "워크플로우를 시작하자", "워크플로우 시작", "작업을 시작하자", "작업 시작"
- 영어: "start", "let's start", "lets start", "begin", "go", "kickoff", "kick off"

(부모 시스템의 빌드·검증 슬래시 커맨드 — `/install`, `/maintenance`, `/run-prompts`, `/setup-prompts` 등 — 은 이 라우터의 영향 범위 밖이다. 빌드 모드 진입은 명시적 슬래시 커맨드로만 가능하다.)

## 절대 차단

> **"Infrastructure Build 재실행" 옵션은 이 메뉴에 절대 노출되지 않는다.**

이 옵션은 데이터 인프라 전체 재구축을 의미하며, 파괴적·되돌리기 비용이 큰 개발자 전용 경로다. 사용자가 이 항목을 명시적으로 요청하더라도, 본 커맨드는 그것을 거부하고 별도 개발자 채널(예: `/run-prompts`로 071번 이후 재실행)로 안내해야 한다.

차단 검증은 `.claude/hooks/scripts/start_router.py` 의 `INFRA_REBUILD_PATTERNS` + `is_infra_rebuild()` 가 보장하며, `_test_start_router.py` 가 회귀를 막는다.

## 실행 절차

### 1단계 — 메뉴 생성

다음 명령으로 메뉴를 생성한다 (state.yaml 이 있으면 함께 전달):

```
!python3 "$CLAUDE_PROJECT_DIR/.claude/hooks/scripts/start_router.py" --format human --state "$CLAUDE_PROJECT_DIR/state.yaml"
```

state.yaml 이 없으면 `--state` 인자를 생략한다.

### 2단계 — 사용자 안내 모드 표시 (필수, 가장 먼저)

메뉴의 첫 항목 `★ 사용자 안내 모드` 를 사용자에게 가장 먼저 보여준다. 다음 항목을 순서대로 안내:

1. **현재 데이터 상태**: "데이터 최종 갱신 시각 / 소스 / 결측 여부" (F6.1) — 비어 있으면 "초기화가 필요합니다" 안내 후 `data-status` 모드로 진입 권유
2. **디스클레이머 1회 동의** (F22): 미동의 상태면 동의 화면 우선
3. **4대 핵심 기능 탐색 가이드** (F15·F16·F17·F18) — 각 1줄 설명 + "예시로 보기" 버튼
4. **범용 채팅 인터페이스 안내** — "원하는 작업을 자연어로 입력하세요. 예: '삼성전자 리포트 보여줘'"

### 3단계 — 사용자 입력 처리

사용자가 다음 중 하나로 응답한다:

- **번호 입력** (예: "3") → 해당 모드의 진입 동작 수행
- **자연어 입력** (예: "PER 10 미만 종목 보여줘") → 범용 채팅 인터페이스로 라우팅
- **`/dashboard`** → 로컬 웹 대시보드 (`localhost`) 기동

### 4단계 — 대시보드 기동(요청 시)

사용자가 대시보드를 원하면 다음을 안내·실행:

```
!python3 "$CLAUDE_PROJECT_DIR/dashboard/server.py" --port 8765
```

기동 후 사용자에게 `http://localhost:8765` 접속을 안내한다.

## 출력 스타일

- 한국어 우선, 영문 병기.
- 짧고 명확한 문장. 불릿·번호 매핑 일관성 유지.
- 디스클레이머·트랙 레코드 진입 링크는 항상 화면 하단에 노출 (F22, F23).

## 비고

- 이 커맨드는 **사용자 안내 모드를 매번 보여준다**. 반복 사용자라도 첫 화면에서 데이터 상태·디스클레이머를 확인하는 비용은 매우 작고, 신뢰성·정직성(P4)에 기여한다.
- 메뉴 항목이 늘어나면 `start_router.py` 의 `PRODUCT_EXECUTION_MODES` 만 수정한다. 본 마크다운은 손대지 않는다(절대 기준 3 — 외과적 변경).
