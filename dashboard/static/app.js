/* StockSage-Local dashboard client.
 *
 * Thin UI: capture intent (3 fixed buttons + universal chat), display results.
 * Every feature is reachable via natural-language input — adding a new feature
 * does not require touching this file.
 */

const $ = (sel) => document.querySelector(sel);

const els = {
  log: $("#chat-log"),
  form: $("#chat-form"),
  input: $("#chat-input"),
  modeList: $("#mode-list"),
  modeWarn: $("#mode-warn"),
  state: $("#state-summary"),
  btnStart: $("#btn-start"),
  btnData: $("#btn-data"),
  btnTrust: $("#btn-trust"),
};

// ---------- helpers ---------------------------------------------------------

function appendBubble(role, text) {
  const wrap = document.createElement("div");
  wrap.className = `chat-msg ${role}`;
  const body = document.createElement("div");
  body.className = "msg-body";
  body.textContent = text;
  wrap.appendChild(body);
  els.log.appendChild(wrap);
  els.log.scrollTop = els.log.scrollHeight;
}

async function jget(url) {
  const r = await fetch(url, { headers: { Accept: "application/json" } });
  if (!r.ok) throw new Error(`${url} → ${r.status}`);
  return r.json();
}

async function jpost(url, body) {
  const r = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!r.ok) {
    const txt = await r.text();
    throw new Error(`${url} → ${r.status} ${txt}`);
  }
  return r.json();
}

// ---------- menu ------------------------------------------------------------

function renderMenu(menu) {
  els.modeList.innerHTML = "";
  for (const mode of menu.modes) {
    const li = document.createElement("li");
    li.className = "mode-item" + (mode.first_screen ? " first" : "") + (mode.enabled ? "" : " disabled");
    li.dataset.modeId = mode.id;
    li.innerHTML = `
      <div class="mode-title">${escapeHtml(mode.title_ko)} <span style="opacity:0.6">${escapeHtml(mode.title_en)}</span></div>
      <div class="mode-summary">${escapeHtml(mode.summary)}</div>
      <div class="mode-ref">${escapeHtml(mode.feature_ref)}</div>
    `;
    li.addEventListener("click", () => onModeSelect(mode));
    els.modeList.appendChild(li);
  }
  if (menu.excluded_categories && menu.excluded_categories.length) {
    els.modeWarn.textContent =
      "※ Infrastructure Build 재실행은 사용자 모드에서 제외됨 (개발자 전용 경로).";
  }
}

function escapeHtml(s) {
  return String(s ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  })[c]);
}

function onModeSelect(mode) {
  if (!mode.enabled) {
    appendBubble("system", `[${mode.title_ko}]는 현재 비활성화 상태입니다. 데이터 인프라 초기화가 먼저 필요합니다.`);
    return;
  }
  // Mode selection is just a chat seed — keeps the dashboard thin.
  // The chat field tells the workflow what the user picked.
  els.input.value = `[${mode.title_ko}] 시작`;
  els.input.focus();
}

// ---------- chat ------------------------------------------------------------

async function sendMessage(message) {
  appendBubble("user", message);
  try {
    const data = await jpost("/api/chat", { message });
    if (data.assistant) appendBubble("assistant", data.assistant.message);
    if (data.action === "open_menu" && data.menu) renderMenu(data.menu);
  } catch (e) {
    appendBubble("system", `오류: ${e.message}`);
  }
}

els.form.addEventListener("submit", (ev) => {
  ev.preventDefault();
  const msg = els.input.value.trim();
  if (!msg) return;
  els.input.value = "";
  sendMessage(msg);
});

els.input.addEventListener("keydown", (ev) => {
  if ((ev.ctrlKey || ev.metaKey) && ev.key === "Enter") {
    ev.preventDefault();
    els.form.requestSubmit();
  }
});

// ---------- fixed buttons ---------------------------------------------------

els.btnStart.addEventListener("click", async () => {
  appendBubble("system", "[제어] Start/Stop — 워크플로우 실행 토글");
  try {
    await jpost("/api/control", { intent: "start" });
    appendBubble("assistant", "Start 신호를 보냈습니다. 워크플로우가 시작되면 채팅에 결과가 표시됩니다.");
  } catch (e) {
    appendBubble("system", `오류: ${e.message}`);
  }
});

els.btnData.addEventListener("click", async () => {
  appendBubble("system", "[데이터 상태] 최종 갱신 시각 / 소스 / 결측 (F6)");
  try {
    const s = await jget("/api/state");
    const df = s.data_freshness || {};
    const note = df.note ? `\n안내: ${df.note}` : "";
    const lines = [
      `프로젝트: ${s.project} (${s.status})`,
      `현재 단계: ${s.current_step ?? "—"}`,
      `최종 갱신: ${df.last_updated ?? "—"}`,
      `소스: ${df.source ?? "—"}`,
      `결측: ${df.missing ?? "—"}`,
      `오래됨(stale): ${df.stale ?? "—"}${note}`,
    ];
    appendBubble("assistant", lines.join("\n"));
  } catch (e) {
    appendBubble("system", `오류: ${e.message}`);
  }
});

els.btnTrust.addEventListener("click", () => {
  appendBubble("system", "[디스클레이머 · 트랙 레코드]");
  appendBubble(
    "assistant",
    [
      "본 도구는 투자 참고용이며 매매를 권유하지 않습니다 (F22).",
      "투자 결정과 그 결과는 전적으로 사용자 본인의 책임입니다.",
      "본 도구는 개인 사용 한정이며, 외부 공유·재배포·영업 사용을 금지합니다.",
      "",
      "트랙 레코드 보기 → 채팅에 '트랙 레코드 보여줘' 입력 (F23).",
    ].join("\n"),
  );
});

// ---------- bootstrap -------------------------------------------------------

async function bootstrap() {
  appendBubble(
    "assistant",
    [
      "StockSage-Local 사용자 모드에 오신 것을 환영합니다.",
      "오른쪽 [실행 모드] 목록에서 항목을 클릭하거나, 아래 채팅창에 자연어로 입력하세요.",
      "예: '시작', '삼성전자 리포트', 'PER<10 ROE>15 스크리닝'",
    ].join("\n"),
  );
  try {
    const [menu, st, hist] = await Promise.all([
      jget("/api/menu"),
      jget("/api/state"),
      jget("/api/chat"),
    ]);
    renderMenu(menu);
    els.state.textContent =
      `상태: ${st.status} · 단계: ${st.current_step ?? "—"} · 데이터: ${st.data_freshness?.last_updated ?? "초기화 필요"}`;
    // Replay last few messages so refresh doesn't lose context.
    for (const m of (hist.messages || []).slice(-10)) {
      appendBubble(m.role || "assistant", m.message);
    }
  } catch (e) {
    appendBubble("system", `초기 로드 실패: ${e.message}`);
  }
}

bootstrap();
