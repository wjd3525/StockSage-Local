# StockSage-Local: Architecture and Philosophy

> 이 문서는 자식 시스템 **StockSage-Local 의 설계 철학·아키텍처 조감도**를 기술한다.
> "무엇을(What)"은 [`prompt/prd.md`](prompt/prd.md), "어떻게 쓰는가(How-to-use)"는 [`StockSage-Local-USER-MANUAL.md`](StockSage-Local-USER-MANUAL.md), 본 문서는 **"왜 이렇게 설계했는가(Why)"**.
> 부모 시스템(AgenticWorkflow) 의 일반 아키텍처는 [`AGENTICWORKFLOW-ARCHITECTURE-AND-PHILOSOPHY.md`](AGENTICWORKFLOW-ARCHITECTURE-AND-PHILOSOPHY.md).

---

## 0. 부모-자식 분리 패턴

StockSage-Local 은 부모 만능줄기세포(AgenticWorkflow) 에서 분화한 자식 시스템이다. 부모와 자식은 **문서·운영이 분리** 된다.

```
                  ┌─────────────────────────────────────┐
                  │  부모: AgenticWorkflow (Pluripotent) │
                  │  ─ AGENTICWORKFLOW-*.md              │
                  │  ─ 방법론·프레임워크·DNA 정의            │
                  │  ─ 어떤 도메인이든 자식을 낳을 수 있음    │
                  └──────────────────┬──────────────────┘
                                     │ 분화 (DNA 유전)
                                     ▼
            ┌─────────────────────────────────────────┐
            │  자식: StockSage-Local                   │
            │  ─ StockSage-Local-*.md                  │
            │  ─ 도메인 고유 아키텍처 (한국 주식)       │
            │  ─ 부모 게놈을 구조적으로 내장             │
            └─────────────────────────────────────────┘
```

**왜 분리하는가**:

1. **자식의 독립적 운영** — StockSage-Local 사용자는 부모 프레임워크의 내부를 알 필요가 없다. 부모 문서에 종속되면 인지 부하가 커진다.
2. **부모의 재사용성 보존** — 같은 부모로부터 다른 자식 시스템(예: 뉴스 크롤러, 논문 시뮬레이터)이 또 분화될 수 있다. 부모 문서에 자식 도메인을 섞으면 재사용성이 망가진다.
3. **DNA 추적** — 자식의 `state.yaml` 의 `parent_genome` 메타데이터로 어떤 부모 버전에서 분화했는지 시간순 추적 가능 (`workflow-generator/references/state.yaml.example`).

**유전된 DNA 목록 (`soul.md` §0)**:

| DNA | 부모에서의 위치 | 자식 StockSage-Local 에서의 발현 |
|-----|---------------|---------------------------------|
| 절대 기준 1 (품질) | CLAUDE.md §절대 기준 1 | PRD §1.3 P3 |
| 절대 기준 2 (SOT) | CLAUDE.md §절대 기준 2 | `state.yaml` 단일 SOT, 대시보드 RO |
| 절대 기준 3 (CCP) | CLAUDE.md §절대 기준 3 | 모든 코드 변경에 의도-영향-설계 |
| 4계층 품질 보장 (L0~L2) | docs/protocols/quality-gates.md | 백테스트 편향 자동 검증, pACS 점수 |
| Safety Hooks | .claude/settings.json | 시크릿 필터·민감 파일 가드·파괴 명령 차단 |
| Adversarial Review | .claude/agents/reviewer.md, fact-checker.md | 추천·시그널의 적대적 사후 검증 |
| Decision Log | DECISION-LOG.md | 동일 파일에 자식 결정 추가 |
| Context Preservation | .claude/hooks/scripts/restore_context.py 등 | 세션 끊김에도 사용자 입력 맥락 보존 |
| Cross-Step Traceability | validate_traceability.py | 종목 선정 → 백테스트 → 트랙 레코드 추적 |
| Domain Knowledge | validate_domain_knowledge.py | 한국 시장 캘린더·계좌·세제 도메인 지식 강제 |

---

## 1. 핵심 설계 신념

### 1.1 정직성 절대주의 (P4)

이 프로젝트의 모든 의사결정은 **하나의 차별화 약속**으로 수렴한다:

> **"더 정직한 도구"** — 절대수익 약속·차트 미화·체리피킹·환각 없음.

이것은 슬로건이 아니다. 시스템 차원의 강제 규칙이다:

| 영역 | 일반적 선택 | StockSage-Local 의 선택 | 근거 |
|------|-----------|------------------------|------|
| 백테스트 결과 | 누적수익률만 표시 | + 4종 벤치마크 + 신뢰구간 음영 + 편향 검출 패널 | F11.4, F16.4 |
| 시도 파라미터 | 사용자에게 비공개 | **체리피킹 로그** 자동 누적, 삭제 불가 | F11.5 / F16.7 |
| 추천 결과 사후 추적 | 성공 사례만 강조 | **트랙 레코드** append-only, 해시 체인, N<30 시 "표본 부족" 경고 | F23 |
| LLM 자연어 설명 | 자유 생성 | **템플릿 채움**만 허용 (P7) — 자유 생성 금지 | F17.3 |
| 광고성 표현 | "최고의 종목" 등 사용 | **금칙어 사전** + 출력 전 사전 검수 | F24 |
| 디스클레이머 | 푸터 작은 글씨 | 첫 화면 + PDF 워터마크 + 외부 공유 금지 명시 | F22 |

### 1.2 결정론·LLM 분리 (P7)

```
┌─────────────────────────────────────────────────────────┐
│  ④ 신뢰·컴플라이언스층  (Trust & Compliance Layer)        │  ← 모든 출력에 강제
├─────────────────────────────────────────────────────────┤
│  ③ 사용자 경험층  (User Experience Layer)                │  ← LLM은 여기서만, 템플릿 채움
├─────────────────────────────────────────────────────────┤
│  ② 분석 엔진층  (Analysis Engine Layer)                  │  ← 결정론 코드만, LLM 개입 X
├─────────────────────────────────────────────────────────┤
│  ① 데이터 인프라층  (Data Infrastructure Layer)          │  ← 가장 중요, 가장 보이지 않음
└─────────────────────────────────────────────────────────┘
```

**왜 4-layer 분리인가**:

- **②층(분석 엔진)**: 결정론 코드만. LLM 환각이 PER·ROE·MDD·Bonferroni 보정값에 들어가면 사용자는 시스템을 신뢰할 수 없다. 모든 계산식은 코드에 명시되며 화면에 수식 토글로 공개된다 (F8.4, F8.5).
- **③층(UX)**: LLM은 ②층 결과를 사용자 친화 자연어로 변환할 때만 호출된다. 그것도 자유 생성이 아닌 **템플릿 채움**. 변수 = 결정론 데이터에서 나온 값들만 (F17.3).
- **④층(신뢰·컴플라이언스)**: 모든 출력에 강제 적용. 사용자 OFF 불가. 디스클레이머·금칙어·트랙 레코드·워터마크.

**이 분리가 깨지면**: 결과는 더 이상 정직하지 않다. P4 위반 = 시스템의 차별화 가치 소실.

### 1.3 사용자 비코딩 가정 (P2)

사용자의 코딩 능력 = 0. 코드를 보면 모르고, 작성·수정·디버깅 못한다. 이 가정이 모든 UI/플로우 결정을 지배한다:

| 사용자가 할 일 | 시스템이 할 일 |
|--------------|--------------|
| API 키 발급 (DART, KIS) — 본인 인증 필요 | 발급 절차 단계별 GUI + 키 입력 폼 |
| Python 1회 설치 | 자동 설치 스크립트 + "실행" 버튼 |
| 데이터 폴더 1개 지정 | 기본값 제안 (`Documents/StockSage-Local/`) |
| 첫 디스클레이머 동의 | 첫 화면 자동 노출 |
| 그 외 모든 것 | **Claude Code (Agentic Workflow) 자동 수행** |

이 가정은 **Infrastructure Build 재실행 차단** 의 직접적 근거이기도 하다. 데이터 인프라 재구축은 코드 이해를 요구하는 파괴적 동작이므로, 사용자 모드 메뉴에서는 절대 노출되지 않는다 (`start_router.py` 의 `INFRA_REBUILD_PATTERNS`, 검증 120개).

---

## 2. 시스템 아키텍처 조감도

### 2.1 전체 구성도

```
                                  ┌──────────────────────────────┐
사용자 입력                         │  ① 데이터 인프라층 (Data)     │
"시작하자" / "삼성전자 리포트" /     │  ─ KRX OHLCV (pykrx + FDR)    │
"PER<10..."                       │  ─ DART 재무 (정정공시 반영)  │
       │                          │  ─ 매크로 (ECOS+FRED)         │
       │                          │  ─ 다중 소스 교차 검증 (F1.6)  │
       ▼                          │  ─ Parquet + SQLite 영속화     │
┌──────────────────┐              │  ─ append-only 트랙 레코드     │
│  Smart Router    │              └──────┬───────────────────────┘
│  start_router.py │                     │
│  ─ 트리거 인식    │                     ▼
│  ─ 메뉴 빌드      │              ┌──────────────────────────────┐
│  ─ Infra Rebuild │              │  ② 분석 엔진층 (결정론)       │
│    하드 차단      │              │  ─ 펀더멘털 지표 (PER·ROE 등)│
└──────┬───────────┘              │  ─ 기술적 지표 (MA·MACD 등)  │
       │                          │  ─ 퀀트 팩터 (Value/Momentum)│
       ▼                          │  ─ 백테스트 엔진 (편향 검증) │
┌──────────────────┐              │  ─ 리스크 모델 (β·σ·VaR)     │
│  Product         │              └──────┬───────────────────────┘
│  Execution Mode  │                     │
│  진입점 + 메뉴   │                      ▼
└──────┬───────────┘              ┌──────────────────────────────┐
       │                          │  ③ UX 층 (얇은 UI)           │
       ▼                          │  ─ localhost 웹 대시보드     │
┌──────────────────┐              │  ─ 고정 버튼 3개              │
│  Universal Chat  │ ◄────────────│  ─ 범용 채팅 (자연어 의도)   │
│  Interface       │              │  ─ 차트·테이블·PDF 내보내기 │
│  ─ 자연어 의도    │              │  ─ LLM = 템플릿 채움 only    │
│  ─ 도구 호출      │              └──────┬───────────────────────┘
└──────────────────┘                     │
                                          ▼
                                   ┌──────────────────────────────┐
                                   │  ④ 신뢰·컴플라이언스 (강제)   │
                                   │  ─ 디스클레이머              │
                                   │  ─ 워터마크 ("Personal Use") │
                                   │  ─ 금칙어 사전                │
                                   │  ─ 트랙 레코드 강제 누적     │
                                   │  ─ 데이터 시점 명시          │
                                   └──────────────────────────────┘
```

### 2.2 SOT (Single Source of Truth) — `state.yaml`

부모 절대 기준 2의 발현. 모든 워크플로우 상태는 단일 파일에 집중된다.

```yaml
workflow:
  name: StockSage-Local
  current_step: <int>
  status: in_progress | completed | failed
  parent_genome:
    source: AgenticWorkflow
    version: 2026-04-27
    inherited_dna: [absolute-criteria, sot-pattern, ...]
  data_freshness:
    last_updated: <ISO-8601 KST>
    source: KRX | DART | FRED | ...
    missing: <list of gap intervals>
    stale: <bool>
  disclaimer_acknowledged: <bool>
  user_preferences:
    screener_presets: [...]   # F15.2 — 버전 이력 보존
    backtest_history: [...]   # F11.5 — 체리피킹 로그
    portfolio_holdings: [...]
  pacs:
    current_step_score: <int>
    weak_dimension: F | C | L
```

**쓰기 권한**: Orchestrator/Team Lead 만. 대시보드는 RO. 병렬 에이전트의 동일 파일 동시 수정 금지. 위반 시 부모의 `setup_init.py` 의 SOT 쓰기 안전 검증이 경고.

### 2.3 추적성 (Cross-Step Traceability)

부모의 `validate_traceability.py` 가 자식 도메인에 적용된 형태:

```
종목 선정 (스크리너 통과 사유)
       ↓ traced via run_id
백테스트 결과 (어떤 룰·기간·시도 조합인가)
       ↓ traced via run_id
트랙 레코드 (사후 N영업일 수익률)
       ↓ traced via run_id
사용자 의사결정 (보유 / 매도 / 관망)
```

각 단계는 동일한 `run_id` 와 timestamp 로 묶이고, append-only 로 보존되어 사후 감사가 가능하다 (F23.4 — SQLite UPDATE/DELETE 차단 트리거 + 해시 체인).

---

## 3. UI 설계 — 왜 얇은 UI + 범용 채팅인가

### 3.1 기능별 전용 UI 의 함정 (Shotgun Surgery)

전형적 대시보드 설계는 다음과 같다:

```
[종목 스크리너 페이지]    [백테스트 페이지]     [리포트 페이지]
   ├ 필터 폼 컴포넌트       ├ 룰 빌더 컴포넌트     ├ 종목 선택 폼
   ├ 결과 테이블           ├ 차트 컴포넌트         ├ 차트
   ├ CSV 다운로드 버튼      ├ 편향 패널            ├ 재무 표
   └ 사유 표시 모달         └ 신뢰구간 음영         └ PDF 내보내기

  → 새 기능 추가:
    1. 새 페이지 라우트 추가
    2. 새 컴포넌트 N개 작성
    3. 네비게이션 갱신
    4. 상태 관리 코드 갱신
    5. 회귀 테스트
```

이것이 shotgun surgery 다. 기능 N개당 UI 코드가 N배. 새 기능 = N+1 수정.

### 3.2 StockSage-Local 의 선택 — 범용 채팅 + 고정 버튼 3개

```
[고정 컨트롤 — 영구 3개]
  ▶ Start/Stop  📊 데이터 상태  ⚖ 디스클레이머/트랙

[메인 영역]
  ┌──────────────────────────┐  ┌────────────────┐
  │ 범용 채팅 인터페이스       │  │ 모드 리스트     │
  │  사용자 입력 → LLM 의도    │  │ (10개, 클릭 시  │
  │  파싱 → 도구 호출 →       │  │  채팅 시드 입력)│
  │  결과 차트/테이블 임베드   │  │                │
  └──────────────────────────┘  └────────────────┘

새 기능 추가 시: UI 코드 0줄 변경.
필요한 작업: 1) 도구 함수 추가 2) 의도 분류 프롬프트 1줄 추가 3) 결과 렌더러 (선택)
```

### 3.3 왜 그래도 버튼 3개를 남겼는가

| 버튼 | 채팅으로 안 되는 이유 |
|------|---------------------|
| ▶ Start/Stop | LLM 의도 파싱 = 1~3초. 워크플로우 실행 토글은 즉각 응답 필요. 결정론 라우터가 직접 처리 (`is_start_command` 가 매치되면 LLM 우회) |
| 📊 데이터 상태 | F6.1 — 화면 상단에 **항상** 표시되어야 함. 채팅에 묻기 전에도 보여야 함 |
| ⚖ 디스클레이머/트랙 레코드 | F22, F23 — 컴플라이언스 강제 노출. 사용자가 안 보겠다고 안 보이지 않음 |

이 3개 외 모든 기능은 채팅으로 통합. 결과: 새 기능 N개를 추가해도 대시보드 코드는 0줄 증가.

### 3.4 채팅 → 도구 호출 라우팅

```
사용자: "PER<10 ROE>15 스크리닝"
  ↓
①  start_router.is_start_command()  →  False (시작 트리거 아님)
②  대시보드: /api/chat 으로 메시지 전달
③  대시보드: ack 반환 (얇은 UI 책임 종료)
④  Claude Code 워크플로우: 의도 분류 → tool: screener
⑤  screener tool: ②층 결정론 함수 호출 → 결과 반환
⑥  결과는 JSON → 대시보드 차트/테이블 렌더
⑦  ④층 강제: 디스클레이머 + 데이터 시점 자동 첨부
```

**왜 대시보드가 LLM 을 직접 부르지 않는가**: 대시보드는 얇은 UI 계층. LLM 호출·도구 호출·결정론 계산은 워크플로우(Claude Code) 의 책임. 분리하지 않으면 대시보드 코드가 비대해지고 절대 기준 2(SOT) 도 약해진다.

---

## 4. 보안·로컬성 (P1, F5.3)

### 4.1 외부 노출 차단

`dashboard/server.py` 는 `--host 0.0.0.0` 을 명시적으로 거부한다:

```python
if host not in {"127.0.0.1", "localhost", "::1"}:
    raise SystemExit(f"refusing to bind to non-loopback host {host!r}")
```

이는 의도하지 않은 LAN/외부 노출을 코드 레벨에서 차단한다. PRD P1(로컬 전용)의 직접 발현.

### 4.2 사용자 데이터 외부 미전송

| 데이터 | 처리 |
|--------|------|
| 사용자 입력 (보유 종목, 룰, 채팅) | 로컬 SQLite + JSONL 만 |
| 외부 API 호출 (KRX, DART, FRED) | 데이터 조회만. 사용자 데이터 송신 X |
| 시크릿 (API 키) | Windows Credential Manager (F21.1) |
| 시크릿 노출 차단 | `output_secret_filter.py` 가 PostToolUse 에서 25+ 패턴 검사 |

### 4.3 파괴적 동작 차단 다층 방어

| 계층 | 차단 대상 | 메커니즘 |
|------|---------|---------|
| 1) 부모 Hook | rm -rf, dd, mkfs, network leak | `block_destructive_commands.py` (43 tests) |
| 2) Smart Router | "Infrastructure Build 재실행" | `start_router.py` 의 `INFRA_REBUILD_PATTERNS` (120 tests) |
| 3) SOT 쓰기 안전 | 비-Orchestrator 의 SOT 변경 | `setup_init.py` SOT write safety scan |
| 4) Trust & Compliance 층 | 광고성 표현·자유 생성 LLM | F24 금칙어 사전, P7 템플릿 채움 강제 |

---

## 5. 검증·품질 보증 (4계층)

부모의 L0~L2 4계층 품질 게이트를 자식에 그대로 적용한다 (`docs/protocols/quality-gates.md`).

| 계층 | 자식 도메인 적용 |
|------|---------------|
| **L0 (Anti-Skip Guard)** | PRD F1~F24 의 모든 의무 항목 (다중 소스 교차 검증, 코퍼레이트 액션 처리, append-only 트랙 레코드 등) 의 산출물 존재 + 최소 크기 검증 |
| **L1 (Verification Gate)** | 백테스트 편향 검출 패널의 모든 항목이 PASS/WARN/FAIL 명시 — 미실행 시 결과 차단 |
| **L1.5 (pACS Self-Rating)** | 사실 근거(F)/완전성(C)/논리 일관성(L) 3차원 자체 채점. 60점 미만 시 자동 재시도 |
| **L2 (Calibration)** | 적대적 에이전트(`@reviewer`, `@fact-checker`) 의 사후 검증 — 추천 사유 / 통계 해석 / 디스클레이머 정합성 |

또한 자식 시스템 고유:

- **120개 회귀 테스트** (`_test_start_router.py`) — Infrastructure Build 재실행 누출 방어 + 트리거 감지 정확도
- **파일별 Hook 테스트** (부모 상속) — secret filter 44개, sensitive file guard 44개, destructive 43개

---

## 6. 다른 자식 시스템과의 비교

같은 부모(AgenticWorkflow) 에서 분화 가능한 자식 시스템 예시와 StockSage-Local 의 차별점:

| 자식 시스템 | 도메인 | StockSage-Local 과의 공통 DNA | 고유 발현 |
|------------|------|---------------------------|---------|
| Dissertation-Simulator | 학위 논문 시뮬레이션 | SOT, 4-layer QA, Adversarial Review | doctoral-writing 스킬 주력, 영어 본문 |
| GlobalNews-Crawling | 글로벌 뉴스 NLP | SOT, Safety Hooks, Context Preservation | crawling-skill 주력, 다국어 |
| **StockSage-Local** | 한국 주식 분석 | (전체 부모 게놈) | **로컬 전용 + 정직성 + 사용자 비코딩 가정 + 결정론·LLM 분리** |

같은 부모에서 태어났지만 발현은 도메인에 맞게 다르다. 자식별 README/USER-MANUAL/ARCHITECTURE 가 분리되는 이유다.

---

## 7. 미해결 결정 사항 (Open Questions)

다음은 추후 ADR 로 결정될 사항들. [`DECISION-LOG.md`](DECISION-LOG.md) 에 기록될 예정.

1. **Level 2 진입 시점** — AI 모델 활성화(F13)를 언제 허용할 것인가. MVP(Level 1.5) 안정 운영 N개월 후?
2. **다중 자식 시스템 공존** — 같은 PC 에 StockSage-Local 과 다른 자식 시스템이 공존할 때 부모 hook 충돌 방지 패턴.
3. **백업 폴더 외부 저장 매체 동기화** — F5.4 의 폴더 복사 모델을 자동화할지(예: NAS rsync), 수동만 유지할지. P1·P5 와의 균형.
4. **트랙 레코드 공개 범위** — 같은 사용자의 다른 디바이스 간에는 공유 허용할지. 현재는 단일 PC 한정.

---

## 8. 한 페이지 요약

```
정직성 (P4) + 결정론·LLM 분리 (P7) + 사용자 비코딩 (P2)
       │
       ▼
4-layer (Data → Analysis → UX → Trust)
       │
       ▼
얇은 UI + 범용 채팅 (Shotgun Surgery 회피)
       │
       ▼
SOT (state.yaml) — 단일 파일, RO 다수 / RW 1개
       │
       ▼
부모 게놈 유전 (Safety Hooks + 4계층 QA + Adversarial Review)
       │
       ▼
"Infrastructure Build 재실행" 사용자 메뉴 영구 차단 (검증 120개)
       │
       ▼
"시작하자" → 사용자 안내 모드 → 채팅 인터페이스로 모든 기능
```

이것이 StockSage-Local 이 부모 만능줄기세포로부터 분화하면서 만든 한 가지 약속이다: **더 정직한 도구, 사용자가 코드를 모르더라도, 외부에 데이터를 흘리지 않으면서.**
