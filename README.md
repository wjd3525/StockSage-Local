# StockSage-Local

**한국 주식시장(KOSPI ~900 + KOSDAQ ~1,600 ≈ 2,500 종목)의 공식 데이터를 자동 수집·정제하고, 사용자 룰을 과거 데이터로 백테스트하며, 모든 추천의 사후 결과를 자동 누적하는 — 내 컴퓨터에서만 돌아가는 정직한 분석 도구.**

> 이 저장소는 자식 시스템 **StockSage-Local** 입니다.
> 부모 만능줄기세포(Pluripotent Stem Cell) 프레임워크인 [**AgenticWorkflow**](https://github.com/idoforgod/AgenticWorkflow) 에서 분화하여, 그 게놈(절대 기준·SOT·4계층 QA·Safety Hooks·Adversarial Review·Decision Log·Context Preservation·Cross-Step Traceability·Domain Knowledge) 을 구조적으로 내장합니다. 부모 시스템은 별도 저장소에 그대로 보존되며, 본 저장소는 **도메인 고유 자식 시스템**으로 독립적으로 이해·운영됩니다.

---

## 가장 빠른 사용법 — "시작하자"

설치 직후 알아야 할 단 한 마디:

```
시작하자
```

(또는 "시작", "start", "워크플로우를 시작하자", "작업 시작" 등 — 어느 표현이라도)

이 한마디로:
1. **Smart Router** 가 자연어 의도를 인식 → `/start` 슬래시 커맨드 호출
2. **Product Execution Mode** 진입점 도달, 메뉴 표시
3. **사용자 안내 모드 (★)** 가 가장 먼저 노출 — 데이터 상태·디스클레이머·4대 핵심 기능 안내
4. 그 뒤로는 **범용 채팅 인터페이스** 로 모든 기능을 자연어로 사용

> ⚠ **개발자 전용 경로 차단**: "Infrastructure Build 재실행" 옵션은 **사용자 메뉴에 절대 노출되지 않습니다** (`.claude/hooks/scripts/start_router.py` `INFRA_REBUILD_PATTERNS`, 회귀 테스트 120개로 보장).

---

## 자식 시스템 문서 (StockSage-Local 전용)

| # | 문서 | 용도 |
|---|------|------|
| 1 | **이 README** | 첫 인상 — 무엇인지·어떻게 시작하는지 |
| 2 | [`StockSage-Local-USER-MANUAL.md`](StockSage-Local-USER-MANUAL.md) | "시작하자" 부터 4대 핵심 기능까지 — 일상 사용법 |
| 3 | [`StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md`](StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md) | "왜 이렇게 설계했는가" — 4-layer, 얇은 UI, 범용 채팅 근거 |
| 4 | [`prompt/prd.md`](prompt/prd.md) | 가장 상세한 제품 요구사항 (F1~F24) |
| 5 | [`DECISION-LOG.md`](DECISION-LOG.md) | 모든 설계 결정의 시간순 기록 (ADR) |

---

## 프로젝트 구조

```
StockSage-Local/   (이 저장소; 부모 게놈을 내장한 자식 시스템)
│
├── StockSage-Local-README.md                     # 자식 README (역시 이 README의 발췌본)
├── StockSage-Local-USER-MANUAL.md                # 자식 사용자 매뉴얼 — "시작하자" 사용법 우선
├── StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md# 자식 아키텍처·철학
│
├── README.md                                     # 이 파일 (자식 식별 + 부모 게놈 안내)
├── CLAUDE.md                                     # Claude Code 지시서 (부모 + 자식 라우팅 추가)
├── AGENTS.md                                     # AI 에이전트 공통 지시서 (부모 — 방법론 SOT)
├── soul.md                                       # 부모 영혼 — DNA 유전 정의
├── DECISION-LOG.md                               # 부모·자식 통합 ADR
├── AGENTICWORKFLOW-ARCHITECTURE-AND-PHILOSOPHY.md# 부모 아키텍처 (재사용 가능 프레임워크)
├── AGENTICWORKFLOW-USER-MANUAL.md                # 부모 사용자 매뉴얼 (다른 자식을 만들 때)
│
├── prompt/                                       # PRD + 프롬프트 자료
│   ├── prd.md                                    # StockSage-Local PRD (F1~F24)
│   └── prd-research/                             # 백데이터
├── prompt-runner/                                # 110단계 프롬프트 시퀀스 (빌드 자동화)
│
├── dashboard/                                    # 자식 시스템 — 로컬 웹 대시보드
│   ├── server.py                                 # FastAPI-호환 stdlib HTTP, loopback only
│   ├── state.py                                  # SOT (state.yaml) RO 어댑터
│   ├── __init__.py
│   └── static/                                   # index.html / app.js / style.css (얇은 UI)
│
├── .claude/
│   ├── settings.json                             # Hook 설정 (부모 게놈)
│   ├── commands/                                 # 슬래시 커맨드
│   │   ├── start.md                              # /start — 자식 진입점
│   │   └── ...                                   # /install /maintenance /run-prompts ...
│   ├── hooks/scripts/
│   │   ├── start_router.py                       # 자식 — Smart Router (Infra Build 재실행 차단)
│   │   ├── _test_start_router.py                 # 회귀 테스트 120개
│   │   └── ...                                   # 부모 hook 22종 + Setup 2 + Test 3
│   └── skills/
│       ├── workflow-generator/                   # 부모 — 또 다른 자식을 만들 때
│       └── doctoral-writing/                     # 부모 — 학술 글쓰기
│
├── translations/glossary.yaml                    # 번역 용어 사전 (부모)
└── coding-resource/                              # 이론적 기반 (RLM 논문 등)
```

---

## 4대 핵심 기능 (StockSage-Local 자체)

| # | 기능 | PRD 참조 | 한 줄 |
|---|------|---------|-------|
| 1 | **종목 스크리너** | F15 | 재무·기술적·퀀트 팩터로 2,500 종목 필터링 + "왜 통과했는가" 자동 사유 |
| 2 | **백테스트 시뮬레이터** | F16 | 코딩 없이 GUI로 룰 정의 → 5~10년 시뮬레이션 + 편향 자동 검증 |
| 3 | **종목 리포트 카드** | F17 | 1종목 1페이지 자동 생성 — 가격·재무·기술·공시·리스크 통합. PDF 워터마크 |
| 4 | **포트폴리오 트래커** | F18 | 보유 종목 손익·세후 수익률·집중도·상관행렬 |

지원 기능: 알림 센터(F19) / 트랙 레코드 append-only(F23) / 데이터 상태(F6) / 설정(F21) / 교육 콘텐츠(F20).

---

## 인터페이스 — 얇은 UI + 범용 채팅

```
[고정 컨트롤 — 영구 3개]
  ▶ Start/Stop  📊 데이터 상태  ⚖ 디스클레이머/트랙 레코드

[메인 영역]
  ┌──────────────────────────┐  ┌────────────────┐
  │ 범용 채팅 인터페이스       │  │ 모드 리스트     │
  │  사용자 입력 → LLM 의도    │  │ (10개, 클릭 시  │
  │  파싱 → 도구 호출 →       │  │  채팅 시드 입력)│
  │  결과 차트/테이블 임베드   │  │                │
  └──────────────────────────┘  └────────────────┘
```

**왜 범용 채팅인가**: 기능별 전용 UI는 shotgun surgery — 새 기능 N개당 UI 코드도 N배. 채팅 1개로 통합 시 UI 코드는 *0줄 증가*. 자세한 근거: [`StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md`](StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md) §3.

**왜 그래도 버튼 3개를 남겼나**:
- ▶ Start/Stop — 워크플로우 토글은 즉각 응답 필요 (LLM 우회)
- 📊 데이터 상태 — F6.1, 항상 보여야 함
- ⚖ 디스클레이머/트랙 레코드 — F22, F23 컴플라이언스 강제 노출

---

## 절대 전제 (StockSage-Local 도메인 — P1~P8)

| # | 전제 | 위반 시 |
|---|------|---------|
| **P1** | 로컬 전용 (SaaS·클라우드 호스팅 금지) | 즉시 폐기 |
| **P2** | 사용자 비코딩 (모든 구현·복구는 Claude Code 자동) | 즉시 폐기 |
| **P3** | 품질 우선 (속도·토큰·분량 무시) | 부모 절대 기준 1 |
| **P4** | 정직성 우선 ("최고 수익 보장" 금지) | 마케팅·UI·알고리즘 전체 |
| **P5** | 단일 사용자 | 멀티유저 가정 폐기 |
| **P6** | 목적 고정 (정직한 종목 추천 도구) | 무관 기능 Out-of-Scope |
| **P7** | 결정론·LLM 분리 (②층 결정론, ③층 템플릿 채움) | 환각·재현불가 결과 폐기 |
| **P8** | 개인 사용 한정 명시 의무 | 유사투자자문업 위반 위험 |

상세: [`prompt/prd.md`](prompt/prd.md) §1.3.

---

## 부모 시스템 안내 (AgenticWorkflow — 만능줄기세포 프레임워크)

이 저장소는 **AgenticWorkflow** 라는 부모 프레임워크에서 분화한 자식 시스템입니다. 부모 자체의 사용·재사용은 다음을 참조:

| 부모 문서 | 용도 |
|---------|------|
| [`AGENTICWORKFLOW-USER-MANUAL.md`](AGENTICWORKFLOW-USER-MANUAL.md) | 부모 프레임워크로 또 다른 자식 시스템을 만들고 싶을 때 |
| [`AGENTICWORKFLOW-ARCHITECTURE-AND-PHILOSOPHY.md`](AGENTICWORKFLOW-ARCHITECTURE-AND-PHILOSOPHY.md) | 부모의 설계 철학과 아키텍처 — RLM 이론적 기반 포함 |
| [`soul.md`](soul.md) | "분화된 모든 세포는 부모의 전체 게놈을 그대로 갖는다" — DNA 유전 철학 |
| [`AGENTS.md`](AGENTS.md) | 모든 AI CLI 도구 공통 지시서 (Hub) |
| [`CLAUDE.md`](CLAUDE.md) | Claude Code 전용 지시서 (Spoke) |

> 줄기세포가 어떤 세포로든 분화하듯, 같은 부모 코드베이스에서 다른 자식 시스템(예: `Dissertation-Simulator`, `GlobalNews-Crawling`) 도 분화될 수 있습니다. 자식별 README/USER-MANUAL/ARCHITECTURE 가 분리되어 독립 운영됩니다.

---

## 부모로부터 유전된 인프라 (요약)

| DNA | 부모 위치 | StockSage-Local 발현 |
|-----|----------|--------------------|
| 절대 기준 1 (품질) | CLAUDE.md | PRD §1.3 P3 |
| 절대 기준 2 (SOT) | CLAUDE.md | `state.yaml` 단일 SOT, 대시보드 RO |
| 절대 기준 3 (CCP) | CLAUDE.md | 모든 코드 변경 의도-영향-설계 |
| 4계층 품질 보장 (L0~L2) | docs/protocols/quality-gates.md | 백테스트 편향 자동 검증, pACS 점수 |
| Safety Hooks | .claude/settings.json | 시크릿 필터·민감 파일 가드·파괴 명령 차단 |
| Adversarial Review | .claude/agents/reviewer.md, fact-checker.md | 추천·시그널 사후 검증 |
| Context Preservation | .claude/hooks/scripts/restore_context.py 등 | `/clear`/압축 후 사용자 입력 맥락 자동 복원 |
| Cross-Step Traceability | validate_traceability.py | 종목 선정 → 백테스트 → 트랙 레코드 추적 |
| Adversarial Domain Knowledge | validate_domain_knowledge.py | 한국 시장 캘린더·계좌·세제 도메인 강제 |

상세 매핑: [`StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md`](StockSage-Local-ARCHITECTURE-AND-PHILOSOPHY.md) §0.

---

## 빠른 동작 확인

자식 시스템이 정상 작동하는지 30초 안에 확인:

```bash
# 1) Smart Router 회귀 테스트 (Infra Build 재실행 차단 등 120 checks)
python3 .claude/hooks/scripts/_test_start_router.py

# 2) 메뉴 출력 — Infra Build 재실행이 보이지 않아야 함
python3 .claude/hooks/scripts/start_router.py --format human

# 3) 대시보드 기동 → 브라우저 접속
python3 dashboard/server.py --port 8765
# 브라우저에서 http://localhost:8765
```

또는 Claude Code 에서 그냥:

```
시작하자
```

---

## AI 도구 호환성 (Hub-and-Spoke — 부모 게놈)

| AI CLI | 시스템 프롬프트 | 자동 적용 |
|-------|---------------|----------|
| Claude Code | `CLAUDE.md` | Yes (자식 라우팅 포함) |
| Gemini CLI | `GEMINI.md` + `.gemini/settings.json` | Yes |
| Codex CLI | `AGENTS.md` (직접 읽음) | Yes |
| Copilot CLI | `.github/copilot-instructions.md` | Yes |
| Cursor | `.cursor/rules/agenticworkflow.mdc` | Yes |

---

## 라이선스 / 면책

본 도구는 투자 참고용이며 매매를 권유하지 않습니다. 투자 결정과 그 결과는 전적으로 사용자 본인의 책임입니다. **본 도구는 개인 사용 한정** — 외부 공유·재배포·영업 사용을 금지합니다 (P8). 부모 코드베이스 라이선스는 [`COPYRIGHT.md`](COPYRIGHT.md) 참조.

---

## 한 줄 요약

> **"시작하자"** 한마디로 사용자 안내 모드에 진입하고, 그 뒤는 채팅창으로 모든 것을 한다.
> 차트·테이블은 브라우저, 의도 파싱과 도구 호출은 Claude Code, 데이터·계산은 결정론 코드.
> Infrastructure Build 재실행은 절대 메뉴에 나타나지 않는다.
