"""
drishti_assistant_ui.py
Fast, chat-style UI for the DRISHTI Assistant (layout inspired by Safety Branch AI,
DRISHTI blue colours).  drishti_assistant.py (engine) is only touched for AI timeouts.

Main app:  from drishti_assistant_ui import render_assistant_tab
Why it is fast: the whole tab is a Streamlit *fragment*, so sending a chat message
re-runs ONLY the assistant - not the dashboard (PDF / PPTX / PNG builders, charts, map).
"""
import pandas as pd
import streamlit as st

from drishti_assistant import (
    AssistantEngine, Reply, _AST_CSS, _get_llm, _tod_greeting, log_interaction,
)

# st.fragment (Streamlit >= 1.37); older versions had experimental_fragment; else run normally.
_fragment = getattr(st, "fragment", None) or getattr(st, "experimental_fragment", None) or (lambda f: f)

_UI_CSS = """
<style>
/* ---------- hero ---------- */
.ast-hero{text-align:center;padding:4px 0 10px;}
.ast-hero h1{font-family:'Orbitron',sans-serif;font-size:1.9rem;font-weight:800;margin:0;letter-spacing:2px;
  background:linear-gradient(90deg,#01579b,#0277bd,#0288d1);-webkit-background-clip:text;-webkit-text-fill-color:transparent;}
.ast-hero p{color:#546e7a;margin:4px 0 0;font-size:.98rem;font-weight:600;}
.ast-pills{text-align:center;margin:6px 0 10px;}
.ast-pill{display:inline-block;padding:3px 12px;border-radius:999px;font-size:.8rem;font-weight:700;margin:3px 3px 0;
  border:1px solid #81d4fa;background:#e1f5fe;color:#01579b;}
.ast-pill.ok{background:#e8f5e9;border-color:#a5d6a7;color:#1b5e20;}
.ast-pill.warn{background:#fff8e1;border-color:#ffe082;color:#6d4c00;}
.ast-pill.off{background:#eceff1;border-color:#b0bec5;color:#37474f;}

/* ---------- mode badge on each answer ---------- */
.ast-badge{font-size:.72rem;font-weight:700;padding:2px 10px;border-radius:999px;margin-bottom:6px;display:inline-block;border:1px solid;}
.ast-badge.data{color:#01579b;background:#e1f5fe;border-color:#81d4fa;}
.ast-badge.ai{color:#6a1b9a;background:#f3e5f5;border-color:#ce93d8;}
.ast-badge.chat{color:#00695c;background:#e0f2f1;border-color:#80cbc4;}
.ast-badge.err{color:#b71c1c;background:#ffebee;border-color:#ef9a9a;}

/* ---------- rounded chat bubbles, compact ---------- */
div[data-testid="stChatMessage"]{border-radius:18px !important;padding:10px 14px !important;margin-bottom:8px !important;}
div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] *{font-size:.98rem !important;line-height:1.5 !important;}

/* ---------- "Try one" suggestion cards ---------- */
.ast-try{font-weight:700;color:#01579b;margin:6px 0 4px;}
div[class*="st-key-astsug_"] button{background:#ffffff !important;border:1px solid #81d4fa !important;border-radius:14px !important;
  padding:.6rem .8rem !important;box-shadow:none !important;width:100%;transition:all .2s ease;}
div[class*="st-key-astsug_"] button *{color:#01579b !important;font-family:'Rajdhani',sans-serif !important;font-weight:700 !important;
  font-size:1.02rem !important;white-space:normal !important;}
div[class*="st-key-astsug_"] button:hover{border-color:#0288d1 !important;background:#e1f5fe !important;
  transform:translateY(-2px) !important;box-shadow:0 6px 16px rgba(2,136,209,.2) !important;}

.ast-foot{text-align:center;color:#78909c;font-size:.75rem;margin-top:6px;}
</style>
"""

_CHAT_INTENTS = {"greet", "smalltalk", "reset", "welcome", "teach", "help"}
_SUGGESTIONS = ["📊 Top 5 stations", "📅 Summary of last month", "🎯 Which stations are at risk?",
                "🔮 Forecast next 3 months", "📈 Monthly trend", "📄 PDF health report"]


def _strip_emoji(s):
    return s.split(" ", 1)[1] if s and not s[0].isalnum() and " " in s else s


# ---- callbacks (they run BEFORE the rerun, so no extra st.rerun() is needed) ----
def _ask(text):
    st.session_state.ast_pending = text


def _clear():
    ss = st.session_state
    ss.ast_msgs, ss.ast_ctx, ss.ast_pending = [], {}, None


def _feedback(idx, val, user_name):
    ss = st.session_state
    try:
        m = ss.ast_msgs[idx]
    except Exception:
        return
    m["fb"] = val
    log_interaction(user_name, m.get("q", ""),
                    Reply(m["text"], intent=m.get("intent", ""), understood=m.get("understood", True)), val)


def _badge(m):
    intent = m.get("intent", "")
    if intent == "ai":
        return '<span class="ast-badge ai">🤖 AI answer</span>'
    if intent in ("ai_error", "error"):
        return '<span class="ast-badge err">⚠️ could not answer</span>'
    if intent in _CHAT_INTENTS:
        return '<span class="ast-badge chat">💬 chat</span>'
    return '<span class="ast-badge data">📊 from your data</span>'


def _render_msg(m, i, user_name, extras):
    """Render one chat message. `extras` = show feedback + follow-up chips (only for the newest answer)."""
    if m["role"] == "user":
        st.markdown(m["text"])
        return
    if m.get("intent") != "welcome":
        st.markdown(_badge(m), unsafe_allow_html=True)
    st.markdown(m["text"])
    if m.get("fig") is not None:
        st.plotly_chart(m["fig"], use_container_width=True, key=f"ast_fig_{i}")
    if m.get("table") is not None and len(m["table"]):
        with st.expander(f"📋 Table ({len(m['table'])} rows)", expanded=extras):
            st.dataframe(m["table"], use_container_width=True, hide_index=True, height=260)
    if m.get("file"):
        f = m["file"]
        st.download_button(f"⬇️ Download {f['name']}", data=f["data"], file_name=f["name"],
                           mime=f["mime"], key=f"ast_dl_{i}", type="primary")
    if not extras:
        return
    if m.get("fb"):
        st.caption("Thanks for the feedback 🙏")
    else:
        cols = st.columns([1, 1, 8])
        cols[0].button("👍", key=f"ast_up_{i}", on_click=_feedback, args=(i, "up", user_name))
        cols[1].button("👎", key=f"ast_dn_{i}", on_click=_feedback, args=(i, "down", user_name))
    chips = (m.get("chips") or [])[:3]
    if chips:
        cols = st.columns(len(chips))
        for j, chip in enumerate(chips):
            cols[j].button(chip, key=f"ast_chip_{i}_{j}", use_container_width=True,
                           on_click=_ask, args=(chip,))


@_fragment
def _assistant_fragment(df_all, df_filtered, user_name, tools, show_training_log):
    ss = st.session_state
    ss.setdefault("ast_msgs", [])
    ss.setdefault("ast_ctx", {})
    ss.setdefault("ast_pending", None)
    st.markdown(_AST_CSS, unsafe_allow_html=True)
    st.markdown(_UI_CSS, unsafe_allow_html=True)

    use_f = bool(ss.get("ast_use_filters", False))
    df = df_filtered if use_f else df_all
    llm = _get_llm(st)
    if df is None or df.empty:
        st.warning("No data available for the assistant.")
        return

    # Engine is rebuilt only when the data (or AI state) really changes.
    sig = (len(df), str(df["DATE"].min()) if "DATE" in df.columns else "",
           str(df["DATE"].max()) if "DATE" in df.columns else "", use_f, user_name, llm.ready())
    if ss.get("ast_engine_sig") != sig:
        ss.ast_engine = AssistantEngine(df, user_name, tools, llm=llm)
        ss.ast_engine_sig = sig
        ss.pop("ast_questions", None)
    engine = ss.ast_engine
    if "ast_questions" not in ss:
        ss.ast_questions = engine.sample_questions()

    # ---------------- hero + status pills ----------------
    kind, html = llm.status()
    ai_pill = {"ok": ("ok", "🟢 AI ready"), "off": ("off", "⚪ Rules only"),
               "warn": ("warn", "🟠 AI limited")}.get(kind, ("off", ""))
    st.markdown(
        '<div class="ast-hero"><h1>DRISHTI Assistant</h1>'
        '<p>ask about stations, errors &amp; months · charts · forecasts · हिंदी / English / मराठी</p></div>'
        f'<div class="ast-pills"><span class="ast-pill {ai_pill[0]}">{ai_pill[1]}</span>'
        f'<span class="ast-pill">📑 {len(df):,} records</span>'
        f'<span class="ast-pill">⚡ {llm.session_calls}/{llm.max_calls} AI answers</span></div>',
        unsafe_allow_html=True)

    # ---------------- toolbar ----------------
    t1, t2, t3 = st.columns(3)
    with t1:
        with st.popover("💡 Questions", use_container_width=True):
            cat = st.selectbox("Category", list(ss.ast_questions.keys()), key="ast_cat", label_visibility="collapsed")
            for qi, qq in enumerate(ss.ast_questions[cat]):
                st.button(qq, key=f"astq_{qi}", use_container_width=True, on_click=_ask, args=(qq,))
    with t2:
        with st.popover("⚙️ Settings", use_container_width=True):
            st.checkbox("Use my dashboard filters", value=False, key="ast_use_filters",
                        help="Off = all records, ignoring the filters above.")
            st.checkbox("🤖 Use AI for open questions", value=True, key="ast_ai_on", disabled=not llm.configured())
            st.checkbox("Gemini as backup", value=True, key="ast_gemini_on", disabled=not llm.gemini_key)
            st.markdown(f'<div class="ast-status {kind}">{html}</div>', unsafe_allow_html=True)
            st.caption("Only summary numbers are sent to the AI, never raw records. "
                       "Tip: `teach: sholapur = SUR` teaches a word; `reset` starts over.")
    with t3:
        st.button("🗑️ Clear chat", use_container_width=True, key="ast_clear", on_click=_clear)

    # ---------------- new question (typed or clicked) ----------------
    q = st.chat_input("say something… e.g. top 5 stations last month")
    if ss.ast_pending:
        q, ss.ast_pending = ss.ast_pending, None

    # ---------------- empty state: "Try one" cards ----------------
    if not ss.ast_msgs and not q:
        st.markdown(f"**{_tod_greeting()}, {engine.first}! 👋** I read your data-logger records and answer with "
                    "text, tables and charts.")
        st.markdown('<div class="ast-try">Try one:</div>', unsafe_allow_html=True)
        cols = st.columns(2)
        for i, sg in enumerate(_SUGGESTIONS):
            cols[i % 2].button(sg, key=f"astsug_{i}", on_click=_ask, args=(_strip_emoji(sg),))

    # ---------------- conversation (single pass, no extra rerun) ----------------
    box = st.container(height=520, border=True) if ss.ast_msgs or q else None
    if box is not None:
        with box:
            busy = bool(q)
            last_idx = len(ss.ast_msgs) - 1
            for i, m in enumerate(ss.ast_msgs):
                with st.chat_message(m["role"], avatar="🧑‍💼" if m["role"] == "user" else "🚄"):
                    _render_msg(m, i, user_name, extras=(i == last_idx and i > 0 and not busy))
            if q:
                with st.chat_message("user", avatar="🧑‍💼"):
                    st.markdown(q)
                with st.chat_message("assistant", avatar="🚄"):
                    with st.spinner("checking your data…"):
                        reply = engine.respond(q, ss.ast_ctx)
                    ss.ast_msgs.append({"role": "user", "text": q})
                    ss.ast_msgs.append({"role": "assistant", "q": q, **reply.__dict__})
                    ss.ast_msgs = ss.ast_msgs[-40:]
                    log_interaction(user_name, q, reply)
                    _render_msg(ss.ast_msgs[-1], len(ss.ast_msgs) - 1, user_name, extras=True)

    st.markdown('<div class="ast-foot">AI answers are built from summary numbers only — verify before official use.</div>',
                unsafe_allow_html=True)

    if show_training_log:
        with st.expander("🛠️ Training log"):
            try:
                from drishti_assistant import LOG_FILE
                log = pd.read_csv(LOG_FILE)
                bad = log[(log["understood"] == False) | (log["feedback"] == "down")]  # noqa: E712
                st.dataframe(bad.tail(100), use_container_width=True, hide_index=True)
                st.download_button("⬇️ Download chat log (CSV)", data=log.to_csv(index=False).encode("utf-8"),
                                   file_name="drishti_assistant_log.csv", mime="text/csv", key="ast_log_dl")
            except Exception:
                st.markdown("Nothing logged yet.")


def render_assistant_tab(df_all, df_filtered, user_name, tools=None, show_training_log=True):
    """Call inside `with tab_assistant:` (same signature as before)."""
    _assistant_fragment(df_all, df_filtered, user_name, tools, show_training_log)
