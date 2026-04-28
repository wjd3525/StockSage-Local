# StockSage → Notion 통합 가이드

StockSage-Local의 4대 핵심 기능 산출물을 Notion으로 내보내는 패턴 레퍼런스.

---

## 1. Notion 워크스페이스 구조 (권장)

```
StockSage 워크스페이스 (parent page)
├── 📊 Daily Reports (database)        — 일별 시장 분석 리포트
├── 📁 Stock Analysis (database)       — 종목별 상세 분석
├── 💼 Portfolio Tracker (database)    — 포트폴리오 현황
└── 📰 News Feed (database)            — 뉴스 요약 아카이브
```

### 초기 설정

`notion-state.json`에 워크스페이스 ID를 먼저 등록해야 한다.

```json
{
  "workspace": {
    "parent_page_id": "<StockSage 워크스페이스 페이지 ID>",
    "daily_reports_db_id": "<Daily Reports 데이터베이스 ID>",
    "stock_analysis_db_id": "<Stock Analysis 데이터베이스 ID>",
    "portfolio_db_id": "<Portfolio Tracker 데이터베이스 ID>",
    "news_feed_db_id": "<News Feed 데이터베이스 ID>"
  }
}
```

---

## 2. 기능별 내보내기 패턴

### F1. 주식 분석 리포트 → Notion 페이지

**StockSage 산출물 예시**: `reports/analysis_005930_20260428.md`

**Notion 페이지 구조**:
```
[제목] 삼성전자 (005930) 분석 — 2026-04-28
  ├── 📋 분석 요약 (Callout 블록)
  ├── 📊 핵심 지표 (Table 블록)
  │   ├── 현재가 / 목표가 / 괴리율
  │   ├── PER / PBR / ROE
  │   └── 52주 고가 / 저가
  ├── 📈 기술적 분석 (Heading + Paragraph)
  ├── 💡 투자 의견 (Callout 블록, 색상 강조)
  └── ⚠️ 리스크 요인 (Bulleted List)
```

**내보내기 함수**:
```python
def export_stock_analysis(notion, state, ticker, report_path):
    import json
    from pathlib import Path

    report_md = Path(report_path).read_text(encoding="utf-8")
    blocks = build_stock_analysis_blocks(report_md)

    page_key = f"analysis_{ticker}"
    existing_page_id = get_page_id(state, page_key)

    if existing_page_id:
        replace_page_content(notion, existing_page_id, blocks)
        page_id = existing_page_id
        url = f"https://notion.so/{page_id.replace('-', '')}"
    else:
        db_id = state["workspace"]["stock_analysis_db_id"]
        page = notion.pages.create(
            parent={"database_id": db_id},
            properties={
                "Name": {"title": [{"text": {"content": f"{ticker} 분석"}}]},
                "Ticker": {"rich_text": [{"text": {"content": ticker}}]},
                "Date": {"date": {"start": datetime.today().strftime("%Y-%m-%d")}},
                "Status": {"select": {"name": "최신"}}
            },
            children=blocks[:100]
        )
        page_id = page["id"]
        url = page["url"]

        # 100블록 초과 시 append
        for i in range(100, len(blocks), 100):
            notion.blocks.children.append(block_id=page_id, children=blocks[i:i+100])

    set_page_id(state, page_key, page_id, url)
    save_state(state)
    return url


def build_stock_analysis_blocks(report_md: str) -> list:
    # Markdown 파싱 후 Notion 블록 변환
    blocks = []
    # ... markdown_to_blocks 활용
    return blocks
```

---

### F2. 포트폴리오 현황 → Notion 데이터베이스

**StockSage 산출물 예시**: `portfolio/holdings.json`

```json
{
  "holdings": [
    {"ticker": "005930", "name": "삼성전자", "quantity": 100,
     "avg_price": 82000, "current_price": 85000, "sector": "반도체"},
    {"ticker": "000660", "name": "SK하이닉스", "quantity": 50,
     "avg_price": 195000, "current_price": 210000, "sector": "반도체"}
  ]
}
```

**Notion Database Properties 구조**:
```
Portfolio Tracker Database:
  - Name (title): 종목명
  - Ticker (rich_text): 티커
  - Quantity (number): 보유수량
  - Avg Price (number): 평균단가
  - Current Price (number): 현재가
  - Return % (formula): (현재가-평균단가)/평균단가*100
  - Sector (select): 섹터
  - Last Updated (date): 마지막 업데이트
```

**동기화 함수**:
```python
def sync_portfolio(notion, state, holdings_path):
    import json
    holdings = json.loads(Path(holdings_path).read_text())["holdings"]
    db_id = state["workspace"]["portfolio_db_id"]

    # 기존 레코드 조회 (ticker 기준)
    existing = query_database(notion, db_id)
    existing_by_ticker = {
        page["properties"]["Ticker"]["rich_text"][0]["text"]["content"]: page["id"]
        for page in existing
        if page["properties"]["Ticker"]["rich_text"]
    }

    for holding in holdings:
        ticker = holding["ticker"]
        props = {
            "Name": {"title": [{"text": {"content": holding["name"]}}]},
            "Ticker": {"rich_text": [{"text": {"content": ticker}}]},
            "Quantity": {"number": holding["quantity"]},
            "Avg Price": {"number": holding["avg_price"]},
            "Current Price": {"number": holding["current_price"]},
            "Sector": {"select": {"name": holding.get("sector", "기타")}},
            "Last Updated": {"date": {"start": datetime.today().strftime("%Y-%m-%d")}}
        }

        if ticker in existing_by_ticker:
            notion.pages.update(page_id=existing_by_ticker[ticker], properties=props)
        else:
            notion.pages.create(parent={"database_id": db_id}, properties=props)

        time.sleep(0.35)  # rate limit
```

---

### F3. 일일 시장 뉴스 요약 → Notion 리포트 페이지

**StockSage 산출물**: 뉴스 요약 텍스트 또는 JSON

**Notion 페이지 구조**:
```
[제목] 시장 브리핑 — 2026-04-28
  ├── 🗓️ 오늘의 핵심 (Callout — 3줄 요약)
  ├── 📰 주요 뉴스 (Heading)
  │   ├── [뉴스 제목 1] — [출처] (Paragraph with link)
  │   ├── [뉴스 제목 2] — [출처]
  │   └── ...
  ├── 📊 섹터 동향 (Table — 섹터/등락/주요이슈)
  └── 🔮 내일 주목 이벤트 (Bulleted List)
```

**일별 리포트 내보내기**:
```python
def export_daily_report(notion, state, date_str, summary_data):
    db_id = state["workspace"]["daily_reports_db_id"]
    page_key = f"daily_{date_str}"

    blocks = build_daily_report_blocks(summary_data)

    existing_page_id = get_page_id(state, page_key)
    if existing_page_id:
        replace_page_content(notion, existing_page_id, blocks)
        url = f"https://notion.so/{existing_page_id.replace('-', '')}"
    else:
        page = notion.pages.create(
            parent={"database_id": db_id},
            properties={
                "Name": {"title": [{"text": {"content": f"시장 브리핑 — {date_str}"}}]},
                "Date": {"date": {"start": date_str}},
                "Status": {"select": {"name": "완료"}}
            },
            children=blocks[:100]
        )
        for i in range(100, len(blocks), 100):
            notion.blocks.children.append(block_id=page["id"], children=blocks[i:i+100])
        existing_page_id = page["id"]
        url = page["url"]

    set_page_id(state, page_key, existing_page_id, url)
    save_state(state)
    return url
```

---

### F4. 관심 종목 (Watchlist) → Notion 데이터베이스

**Notion Database Properties**:
```
Watchlist Database:
  - Name (title): 종목명
  - Ticker (rich_text): 티커
  - Target Price (number): 목표가
  - Current Price (number): 현재가
  - Gap % (formula): (목표가-현재가)/현재가*100
  - Priority (select): High / Medium / Low
  - Notes (rich_text): 투자 메모
  - Added Date (date): 추가일
```

```python
def sync_watchlist(notion, state, watchlist: list[dict]):
    db_id = state["workspace"].get("watchlist_db_id")
    if not db_id:
        raise ValueError("watchlist_db_id not set in notion-state.json")

    for item in watchlist:
        props = {
            "Name": {"title": [{"text": {"content": item["name"]}}]},
            "Ticker": {"rich_text": [{"text": {"content": item["ticker"]}}]},
            "Target Price": {"number": item.get("target_price")},
            "Current Price": {"number": item.get("current_price")},
            "Priority": {"select": {"name": item.get("priority", "Medium")}},
            "Notes": {"rich_text": [{"text": {"content": item.get("notes", "")}}]},
            "Added Date": {"date": {"start": datetime.today().strftime("%Y-%m-%d")}}
        }
        notion.pages.create(parent={"database_id": db_id}, properties=props)
        time.sleep(0.35)
```

---

## 3. 완전한 내보내기 스크립트 (통합)

`scripts/export_to_notion.py`:

```python
#!/usr/bin/env python3
"""StockSage → Notion 통합 내보내기 스크립트."""
import os
import sys
import time
import json
from datetime import datetime, timezone
from pathlib import Path

from notion_client import Client

# 공유 유틸리티 (notion-api-patterns.md 참조)
sys.path.insert(0, str(Path(__file__).parent.parent))

STATE_PATH = Path(".claude/notion-state.json")


def main():
    api_key = os.environ.get("NOTION_API_KEY")
    if not api_key:
        sys.exit("NOTION_API_KEY 환경변수가 설정되지 않았습니다.")

    notion = Client(auth=api_key)
    state = load_state()

    # 내보내기 대상 선택
    if len(sys.argv) < 2:
        print("사용법: python export_to_notion.py [all|portfolio|watchlist|report|analysis <ticker>]")
        sys.exit(1)

    target = sys.argv[1]

    if target in ("all", "portfolio"):
        if Path("portfolio/holdings.json").exists():
            url = sync_portfolio(notion, state, "portfolio/holdings.json")
            print(f"포트폴리오 동기화 완료: {url}")

    if target in ("all", "report"):
        date_str = datetime.today().strftime("%Y-%m-%d")
        # StockSage 뉴스 요약 데이터 로드 (프로젝트 구조에 따라 경로 조정)
        summary_path = Path(f"reports/news_{date_str}.json")
        if summary_path.exists():
            summary_data = json.loads(summary_path.read_text())
            url = export_daily_report(notion, state, date_str, summary_data)
            print(f"일일 리포트 내보내기 완료: {url}")

    if target == "analysis" and len(sys.argv) >= 3:
        ticker = sys.argv[2]
        report_path = Path(f"reports/analysis_{ticker}_{datetime.today().strftime('%Y%m%d')}.md")
        if report_path.exists():
            url = export_stock_analysis(notion, state, ticker, str(report_path))
            print(f"종목 분석 내보내기 완료: {url}")
        else:
            print(f"분석 파일을 찾을 수 없습니다: {report_path}")


if __name__ == "__main__":
    main()
```

---

## 4. MCP 서버를 활용한 자연어 내보내기

Notion MCP 서버가 활성화된 환경에서는 Python 스크립트 없이 직접 Claude Code에 요청할 수 있다.

**사용 패턴 예시**:
```
"삼성전자 분석 결과를 노션 Stock Analysis 데이터베이스에 저장해줘"
→ notion 스킬 활성화
→ reports/ 폴더에서 삼성전자 최신 분석 파일 읽기
→ notion-state.json에서 stock_analysis_db_id 확인
→ MCP notion_create_page 또는 notion_update_page 호출
→ page_id를 notion-state.json에 기록
→ URL 반환
```

---

## 5. 체크리스트 — 내보내기 전 확인

- [ ] `NOTION_API_KEY` 환경변수 설정 확인
- [ ] Notion 인테그레이션이 대상 페이지/데이터베이스에 공유되었는가
- [ ] `notion-state.json`에 `parent_page_id` 및 필요한 `*_db_id` 설정 완료
- [ ] 내보낼 StockSage 산출물 파일이 존재하는가
- [ ] 중복 내보내기 방지: 기존 `page_id` 확인 후 update vs create 결정
- [ ] 100블록 초과 콘텐츠: 청크 분할 처리 적용
- [ ] Rate limit: API 호출 간 0.35s 이상 간격 확보
