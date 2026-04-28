# Notion API 패턴 레퍼런스

## 1. 연동 방식 선택

### Notion MCP 서버 (권장)

Claude Code에 Notion MCP 서버가 등록되어 있으면, 별도의 Python 코드 없이 MCP 도구를 직접 호출한다.

**설정 확인:**
```bash
# settings.json에 mcpServers.notion이 있는지 확인
cat ~/.claude/settings.json | python3 -c "import json,sys; d=json.load(sys.stdin); print(list(d.get('mcpServers',{}).keys()))"
```

**MCP 도구 사용 패턴:**
```
# 페이지 생성
notion_create_page(
  parent={"page_id": "<parent_id>"},
  properties={"title": [{"text": {"content": "제목"}}]},
  children=[<block_list>]
)

# 데이터베이스 쿼리
notion_query_database(
  database_id="<db_id>",
  filter={"property": "Status", "select": {"equals": "Active"}},
  sorts=[{"property": "Date", "direction": "descending"}]
)

# 블록 추가
notion_append_block(block_id="<page_id>", children=[<block_list>])

# 페이지 업데이트
notion_update_page(page_id="<page_id>", properties={...})
```

### Python notion-client (대안)

MCP 서버가 없는 환경에서 직접 API 호출.

```bash
pip install notion-client
```

```python
from notion_client import Client

notion = Client(auth=os.environ["NOTION_API_KEY"])
```

---

## 2. 인증

### Integration Token 발급

1. https://www.notion.so/my-integrations 접속
2. "New integration" → 이름 입력 → 워크스페이스 선택
3. "Internal Integration Token" 복사
4. 연동할 페이지/데이터베이스에서 "Share" → 인테그레이션 추가

### 환경 변수 설정

```bash
# .env 파일
NOTION_API_KEY=secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Python에서 로드
from dotenv import load_dotenv
load_dotenv()
```

---

## 3. 블록 타입 레퍼런스

Notion 콘텐츠는 블록 단위로 구성된다. 자주 사용하는 블록 타입:

### 헤딩

```python
def heading_block(text: str, level: int = 1) -> dict:
    type_key = f"heading_{level}"  # heading_1, heading_2, heading_3
    return {
        "object": "block",
        "type": type_key,
        type_key: {
            "rich_text": [{"type": "text", "text": {"content": text}}]
        }
    }
```

### 단락

```python
def paragraph_block(text: str) -> dict:
    return {
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [{"type": "text", "text": {"content": text}}]
        }
    }
```

### 구분선

```python
divider_block = {"object": "block", "type": "divider", "divider": {}}
```

### 코드 블록

```python
def code_block(code: str, language: str = "python") -> dict:
    return {
        "object": "block",
        "type": "code",
        "code": {
            "rich_text": [{"type": "text", "text": {"content": code}}],
            "language": language
        }
    }
```

### 콜아웃 (강조 박스)

```python
def callout_block(text: str, emoji: str = "💡") -> dict:
    return {
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": [{"type": "text", "text": {"content": text}}],
            "icon": {"type": "emoji", "emoji": emoji}
        }
    }
```

### 표 (Table)

```python
def table_block(headers: list[str], rows: list[list[str]]) -> list[dict]:
    def cell(text):
        return [{"type": "text", "text": {"content": str(text)}}]

    table = {
        "object": "block",
        "type": "table",
        "table": {
            "table_width": len(headers),
            "has_column_header": True,
            "has_row_header": False,
            "children": [
                {"object": "block", "type": "table_row",
                 "table_row": {"cells": [cell(h) for h in headers]}}
            ] + [
                {"object": "block", "type": "table_row",
                 "table_row": {"cells": [cell(v) for v in row]}}
                for row in rows
            ]
        }
    }
    return [table]
```

---

## 4. 페이지 CRUD 패턴

### 페이지 생성

```python
def create_page(notion: Client, parent_id: str, title: str, blocks: list) -> dict:
    return notion.pages.create(
        parent={"page_id": parent_id},
        properties={
            "title": {
                "title": [{"type": "text", "text": {"content": title}}]
            }
        },
        children=blocks[:100]  # 최대 100블록 제한
    )
```

### 100블록 초과 콘텐츠 처리

```python
def create_page_with_many_blocks(notion, parent_id, title, all_blocks):
    # 첫 번째 호출: 페이지 생성 (100블록까지)
    page = create_page(notion, parent_id, title, all_blocks[:100])
    page_id = page["id"]

    # 나머지 블록을 청크로 나눠 append
    for i in range(100, len(all_blocks), 100):
        chunk = all_blocks[i:i+100]
        notion.blocks.children.append(block_id=page_id, children=chunk)
        time.sleep(0.4)  # rate limit 준수 (3 req/s)

    return page_id
```

### 페이지 전체 콘텐츠 교체

```python
def replace_page_content(notion, page_id, new_blocks):
    # 기존 블록 모두 삭제
    existing = notion.blocks.children.list(block_id=page_id)
    for block in existing["results"]:
        notion.blocks.delete(block_id=block["id"])

    # 새 블록 삽입
    for i in range(0, len(new_blocks), 100):
        notion.blocks.children.append(
            block_id=page_id,
            children=new_blocks[i:i+100]
        )
        time.sleep(0.4)
```

---

## 5. 데이터베이스 패턴

### 데이터베이스 쿼리

```python
def query_database(notion, database_id, filter_obj=None, sorts=None):
    params = {"database_id": database_id}
    if filter_obj:
        params["filter"] = filter_obj
    if sorts:
        params["sorts"] = sorts

    results = []
    has_more = True
    start_cursor = None

    while has_more:
        if start_cursor:
            params["start_cursor"] = start_cursor
        response = notion.databases.query(**params)
        results.extend(response["results"])
        has_more = response["has_more"]
        start_cursor = response.get("next_cursor")

    return results
```

### 데이터베이스 레코드 추가

```python
def add_database_record(notion, database_id, properties: dict) -> dict:
    return notion.pages.create(
        parent={"database_id": database_id},
        properties=properties
    )
```

### 자주 쓰는 Property 타입

```python
# 제목 (title)
"Name": {"title": [{"text": {"content": "삼성전자"}}]}

# 텍스트 (rich_text)
"Ticker": {"rich_text": [{"text": {"content": "005930"}}]}

# 숫자 (number)
"Price": {"number": 85000}

# 선택 (select)
"Sector": {"select": {"name": "반도체"}}

# 날짜 (date)
"Date": {"date": {"start": "2026-04-28"}}

# 체크박스 (checkbox)
"Watched": {"checkbox": True}

# URL
"Link": {"url": "https://finance.naver.com/item/main.nhn?code=005930"}
```

---

## 6. 오류 처리 및 재시도

```python
import time
from notion_client.errors import APIResponseError

def notion_call_with_retry(func, *args, max_retries=4, **kwargs):
    delays = [2, 4, 8, 16]
    for attempt, delay in enumerate(delays):
        try:
            return func(*args, **kwargs)
        except APIResponseError as e:
            if e.status == 429:  # rate limited
                print(f"Rate limited, waiting {delay}s (attempt {attempt+1})")
                time.sleep(delay)
            elif e.status >= 500:  # server error
                time.sleep(delay)
            else:
                raise  # 4xx 클라이언트 오류는 재시도 불가
    raise RuntimeError(f"Failed after {max_retries} retries")
```

---

## 7. Markdown → Notion 블록 변환

```python
import re

def markdown_to_blocks(markdown: str) -> list[dict]:
    blocks = []
    lines = markdown.split("\n")

    for line in lines:
        if not line.strip():
            continue
        if line.startswith("# "):
            blocks.append(heading_block(line[2:], 1))
        elif line.startswith("## "):
            blocks.append(heading_block(line[3:], 2))
        elif line.startswith("### "):
            blocks.append(heading_block(line[4:], 3))
        elif line.startswith("---"):
            blocks.append(divider_block)
        elif line.startswith("```"):
            pass  # 코드 블록은 별도 파싱 필요
        else:
            blocks.append(paragraph_block(line))

    return blocks
```

---

## 8. notion-state.json 관리

```python
import json
from pathlib import Path

STATE_PATH = Path(".claude/notion-state.json")

def load_state() -> dict:
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text())
    return {"workspace": {}, "pages": {}, "databases": {}}

def save_state(state: dict):
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2, ensure_ascii=False))

def get_page_id(state: dict, key: str) -> str | None:
    return state.get("pages", {}).get(key, {}).get("page_id")

def set_page_id(state: dict, key: str, page_id: str, url: str = ""):
    from datetime import datetime, timezone
    state.setdefault("pages", {})[key] = {
        "page_id": page_id,
        "last_synced": datetime.now(timezone.utc).isoformat(),
        "url": url
    }
```
