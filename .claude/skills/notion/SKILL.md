---
name: notion
description: Notion 워크스페이스 연동 스킬. Notion API / MCP 서버를 통해 페이지 생성·조회·수정, 데이터베이스 쿼리·업데이트, StockSage 분석 결과 내보내기 등을 지원한다. 사용자가 "노션에 저장해줘", "노션 페이지 만들어줘", "노션 데이터베이스 업데이트", "노션으로 내보내기", "Notion 연동", "notion export", "notion page" 등을 요청할 때 사용.
---

# Notion 연동 스킬

## Overview

Notion API 또는 Notion MCP 서버를 통해 Claude Code가 Notion 워크스페이스와 직접 상호작용할 수 있게 한다.

**주요 기능**:
- 페이지 생성 / 조회 / 업데이트
- 데이터베이스 쿼리 / 레코드 추가·수정
- StockSage 분석 리포트 → Notion 페이지 자동 내보내기
- 포트폴리오 현황을 Notion 데이터베이스에 동기화

## When to Use This Skill

- "노션에 분석 결과 저장해줘"
- "노션 페이지 만들어줘"
- "노션 데이터베이스에 종목 추가해줘"
- "Notion으로 리포트 내보내기"
- StockSage 산출물(분석 리포트, 포트폴리오, 뉴스 요약)을 Notion에 동기화할 때

## 절대 기준

### 절대 기준 1: 최종 결과물의 품질

> **API 호출 횟수, 토큰 비용, 작업량은 완전히 무시한다.**
> 모든 Notion 연동 의사결정의 절대 기준은 **최종 결과물의 완전성과 정확성**이다.
> 누락된 데이터가 있으면 재시도하거나 단계를 추가해서라도 완전한 결과를 만든다.

### 절대 기준 2: 단일 파일 SOT + 계층적 메모리 구조

> **Notion 연동 상태(page_id, database_id, sync_status)는 단일 SOT 파일에 집중 관리한다.**
> 여러 에이전트가 동시에 같은 Notion 페이지를 수정하는 구조를 만들지 않는다.

이 규칙의 설계 함의:
- **상태 SOT**: Notion page_id / database_id / block_id는 `notion-state.json` 한 곳에 기록
- **쓰기 권한**: Notion 콘텐츠 쓰기는 단일 에이전트 또는 Orchestrator만
- **멱등성**: 같은 내용을 두 번 내보내도 중복 페이지가 생기지 않도록 page_id를 SOT에서 확인 후 update vs create 결정

```
Bad:  Agent A → Notion 페이지 생성
      Agent B → 동일 데이터로 Notion 페이지 생성  → 중복 페이지
Good: Orchestrator → SOT 확인 → page_id 있으면 update, 없으면 create → SOT에 page_id 기록
```

### 절대 기준 3: 코드 변경 프로토콜 (Code Change Protocol)

> **Notion 연동 코드(API 호출, MCP 도구 사용)를 작성·수정할 때, 반드시 의도 파악 → 영향 범위 분석 → 변경 설계 3단계를 수행한다.**

특히 `notion-state.json`(SOT) 스키마 변경, API 인증 방식 변경, 기존 page_id/database_id 참조 수정 시 영향 범위를 반드시 분석한다.

### 절대 기준 간 우선순위

> **절대 기준 1(품질·완전성)이 최상위이다.**
> SOT 구조를 지키느라 데이터가 누락되거나 Notion 페이지가 불완전하게 생성되는 설계는 허용하지 않는다.

---

## 환경 요구 사항

### Notion MCP 서버 (권장)

Claude Code에서 Notion MCP 서버를 사용하면 별도 API 코드 없이 자연어로 Notion을 조작할 수 있다.

```json
// claude_desktop_config.json 또는 settings.json mcpServers 항목
{
  "mcpServers": {
    "notion": {
      "command": "npx",
      "args": ["-y", "@notionhq/notion-mcp-server"],
      "env": {
        "NOTION_API_KEY": "<your_integration_token>"
      }
    }
  }
}
```

MCP 서버가 활성화되면 다음 도구를 직접 사용할 수 있다:
- `notion_create_page` — 새 페이지 생성
- `notion_update_page` — 페이지 내용 수정
- `notion_query_database` — 데이터베이스 필터·정렬 조회
- `notion_append_block` — 블록 추가
- `notion_retrieve_page` — 페이지 메타데이터 조회

### Notion API 직접 사용 (대안)

MCP 서버가 없는 환경에서는 Python `notion-client` 라이브러리를 사용한다.
상세: `references/notion-api-patterns.md`

---

## Workflow

### Step 1: 연동 환경 확인

```
1. Notion MCP 서버 활성화 여부 확인
2. NOTION_API_KEY 환경변수 또는 .env 파일 존재 확인
3. notion-state.json (SOT) 존재 확인 — 없으면 초기화
```

### Step 2: 의도 파악 — 4가지 작업 유형

| 작업 유형 | 판별 키워드 | 진행 경로 |
|----------|------------|----------|
| **페이지 생성** | "만들어줘", "작성해줘", "새 페이지" | Step 3A |
| **페이지 업데이트** | "수정해줘", "업데이트", "추가해줘" | Step 3B |
| **데이터베이스 조회** | "조회해줘", "보여줘", "가져와줘" | Step 3C |
| **내보내기 (Export)** | "저장해줘", "내보내줘", "동기화" | Step 3D |

### Step 3A: 페이지 생성

```
1. notion-state.json에서 parent_page_id 또는 database_id 확인
2. 콘텐츠를 Notion 블록 구조로 변환
3. MCP 도구 또는 API로 페이지 생성
4. 반환된 page_id를 notion-state.json에 기록 (SOT 갱신)
5. 생성된 페이지 URL을 사용자에게 보고
```

### Step 3B: 페이지 업데이트

```
1. notion-state.json에서 기존 page_id 조회
2. page_id가 없으면 → Step 3A(생성)으로 전환
3. 변경 내용을 블록 단위로 분해
4. 기존 블록 삭제 후 새 블록 삽입 또는 append
5. notion-state.json 갱신 (last_synced timestamp)
```

### Step 3C: 데이터베이스 조회

```
1. notion-state.json에서 database_id 확인
2. 필터·정렬 조건 구성
3. query_database 호출 → 결과 파싱
4. 필요시 P1(데이터 정제) 적용 후 사용자에게 반환
```

### Step 3D: StockSage → Notion 내보내기

StockSage 산출물별 내보내기 패턴은 `references/stocksage-integration-guide.md` 참조.

```
1. 내보낼 StockSage 산출물 파일 읽기
2. notion-state.json에서 대상 page_id/database_id 확인
3. 콘텐츠 변환 (Markdown → Notion 블록)
4. 중복 방지: 기존 page_id 있으면 update, 없으면 create
5. notion-state.json 갱신 + 사용자에게 URL 보고
```

### Step 4: 결과 검증

```
✓ 생성/수정된 page_id가 notion-state.json에 기록되었는가
✓ Notion 페이지가 실제로 접근 가능한가 (URL 반환 확인)
✓ 콘텐츠 누락이 없는가 (전체 데이터 섹션 포함 여부)
✓ 중복 페이지가 생성되지 않았는가
```

---

## 핵심 설계 원칙

### P1. 정확도를 위한 데이터 정제

Notion API에 전달하기 전, 원시 데이터를 정제한다.

```python
# Bad: 전체 HTML/Markdown을 그대로 Notion 블록으로 변환 시도
# Good: 핵심 구조(제목, 소제목, 표, 코드 블록)만 추출 후 변환
```

### P2. 멱등성 보장

같은 내보내기 작업을 두 번 실행해도 중복이 생기지 않아야 한다.

```python
# notion-state.json 조회 → page_id 존재 시 update, 미존재 시 create
if state.get("report_page_id"):
    notion.pages.update(page_id=state["report_page_id"], ...)
else:
    page = notion.pages.create(...)
    state["report_page_id"] = page["id"]
```

### P3. 블록 크기 제한 준수

Notion API는 단일 요청에 블록 100개 제한이 있다. 큰 콘텐츠는 청크로 나눠 순차 append한다.

### P4. 오류 복구

Notion API rate limit(평균 3 req/s) 및 일시적 오류 시 지수 백오프(2s, 4s, 8s) 재시도를 적용한다.

---

## SOT 구조 (notion-state.json)

```json
{
  "workspace": {
    "parent_page_id": "...",
    "portfolio_database_id": "...",
    "reports_database_id": "..."
  },
  "pages": {
    "daily_report": {
      "page_id": "...",
      "last_synced": "2026-04-28T10:00:00Z",
      "url": "https://notion.so/..."
    },
    "portfolio_summary": {
      "page_id": "...",
      "last_synced": "...",
      "url": "..."
    }
  },
  "databases": {
    "watchlist": {
      "database_id": "...",
      "last_queried": "..."
    }
  }
}
```

---

## 참조 문서

- Notion API 패턴 (Python 클라이언트, MCP 도구 사용법): `references/notion-api-patterns.md`
- StockSage 산출물별 내보내기 가이드: `references/stocksage-integration-guide.md`

> **파일 간 역할 분담**:
> - **SKILL.md**: 원칙, 워크플로우, 판단 기준 (WHY + WHAT)
> - **notion-api-patterns.md**: API 호출 코드, MCP 도구 사용 패턴 (HOW)
> - **stocksage-integration-guide.md**: StockSage 산출물 → Notion 변환 패턴 (HOW — 도메인 특화)
