import html
import re

import streamlit as st
from dotenv import load_dotenv

from agent import create_agent_deps, shipping_agent

load_dotenv()

st.set_page_config(
    page_title="مساعد عمليات شركة التوصيل",
    page_icon="🚚",
    layout="wide",
)


# ---------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------
# Palette: harbor ink (#0A2540) + cargo-tape amber (#FFB000) on cool paper.
# Teal = good / low severity, red = high severity.

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@600;800;900&family=IBM+Plex+Sans+Arabic:wght@400;500;600&display=swap');

:root {
    --ink: #0A2540;
    --ink-2: #123B63;
    --paper: #EEF3F7;
    --card: #FFFFFF;
    --line: #DCE5EE;
    --amber: #FFB000;
    --teal: #0E9F8E;
    --red: #D93F3F;
    --text: #14213D;
    --muted: #5B6B7F;
}

/* ---------- Base / RTL ---------- */
.stApp {
    direction: rtl;
    text-align: right;
    background: var(--paper);
    color: var(--text);
}
.stApp, .stApp p, .stApp label, .stApp li, .stApp textarea, .stApp input, .stApp button {
    font-family: "IBM Plex Sans Arabic", "Tahoma", "Arial", sans-serif;
}
.block-container {
    max-width: 1180px;
    padding-top: 1.6rem;
    padding-bottom: 7rem;
}
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

div[data-testid="stCaptionContainer"],
div[data-testid="stMarkdownContainer"],
.stTextInput input,
.stTextArea textarea,
.stChatInput textarea {
    direction: rtl;
    text-align: right;
}

/* ---------- Hero ---------- */
.hero {
    position: relative;
    overflow: hidden;
    border-radius: 22px;
    background: var(--ink);
    color: #fff;
    margin-bottom: 1.8rem;
    box-shadow: 0 22px 44px -22px rgba(10, 37, 64, 0.65);
}
.hero::before {
    content: "";
    display: block;
    height: 12px;
    background: repeating-linear-gradient(135deg, var(--amber) 0 16px, var(--ink) 16px 32px);
}
.hero-body {
    padding: 1.9rem 2.2rem 2.3rem;
    background-image: radial-gradient(rgba(255, 255, 255, 0.08) 1.2px, transparent 1.4px);
    background-size: 22px 22px;
}
.hero-title {
    font-family: "Cairo", "Tahoma", sans-serif;
    font-weight: 900;
    font-size: 2.5rem;
    line-height: 1.35;
    color: #fff;
    margin: 0 0 0.5rem;
}
.hero-sub {
    color: #B9C9DC;
    font-size: 1.05rem;
    line-height: 1.9;
    max-width: 62ch;
    margin: 0;
}
.route {
    position: relative;
    display: flex;
    align-items: center;
    margin: 2.2rem 0 1.4rem;
}
.route-line {
    flex: 1;
    border-top: 3px dashed rgba(255, 255, 255, 0.35);
}
.route-stop {
    position: relative;
    width: 16px;
    height: 16px;
    border-radius: 50%;
    background: var(--amber);
    box-shadow: 0 0 0 4px var(--ink), 0 0 0 6px var(--amber);
}
.route-label {
    position: absolute;
    top: 30px;
    right: 50%;
    transform: translateX(50%);
    white-space: nowrap;
    font-size: 0.85rem;
    color: #B9C9DC;
}
.route-truck {
    position: absolute;
    bottom: 10px;
    right: 0;
    font-size: 1.9rem;
    line-height: 1;
    animation: drive 10s linear infinite;
}
@keyframes drive {
    0%   { right: 0; opacity: 0; }
    8%   { opacity: 1; }
    90%  { opacity: 1; }
    100% { right: calc(100% - 2.2rem); opacity: 0; }
}
@media (prefers-reduced-motion: reduce) {
    .route-truck { animation: none; right: 45%; }
}

/* ---------- Section headings ---------- */
.sec {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin: 2.2rem 0 1rem;
}
.sec-ic {
    flex: none;
    width: 40px;
    height: 40px;
    border-radius: 12px;
    background: var(--ink);
    display: grid;
    place-items: center;
    font-size: 1.15rem;
}
.sec-title {
    font-family: "Cairo", "Tahoma", sans-serif;
    font-weight: 800;
    font-size: 1.3rem;
    color: var(--ink);
}
.sec-rule {
    flex: 1;
    height: 2px;
    background: repeating-linear-gradient(90deg, #C3D0DD 0 8px, transparent 8px 14px);
}
.sec-count {
    min-width: 28px;
    padding: 0.1rem 0.55rem;
    border-radius: 999px;
    background: var(--amber);
    color: var(--ink);
    font-weight: 800;
    font-size: 0.9rem;
    text-align: center;
}

/* ---------- User bubble ---------- */
.user-q {
    display: inline-block;
    max-width: 100%;
    background: var(--ink);
    color: #fff;
    font-weight: 500;
    line-height: 1.9;
    padding: 0.7rem 1.2rem;
    border-radius: 18px 18px 4px 18px;
}
div[data-testid="stChatMessage"] {
    background: transparent;
    padding: 0.5rem 0;
}

/* ---------- Answer ---------- */
.answer {
    background: var(--card);
    border: 1px solid var(--line);
    border-right: 8px solid var(--amber);
    border-radius: 18px;
    padding: 1.4rem 1.7rem;
    font-size: 1.12rem;
    line-height: 2;
    color: var(--text);
    box-shadow: 0 14px 30px -24px rgba(10, 37, 64, 0.5);
}

/* ---------- Metrics (parcel labels) ---------- */
.metrics {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
    gap: 14px;
}
.metric {
    background: var(--card);
    border: 2px solid var(--ink);
    border-radius: 8px;
    padding: 1rem 1.15rem 1.05rem;
}
.metric-name {
    font-weight: 600;
    font-size: 0.92rem;
    color: var(--muted);
}
.metric-value {
    font-family: "Cairo", "Tahoma", sans-serif;
    font-weight: 900;
    font-size: 2.2rem;
    line-height: 1.35;
    color: var(--ink);
    margin: 0.15rem 0 0.65rem;
    word-break: break-word;
}
.metric-meaning {
    border-top: 2px dashed #C3D0DD;
    padding-top: 0.65rem;
    font-size: 0.9rem;
    line-height: 1.8;
    color: #41546B;
}

/* ---------- Insights ---------- */
.insight {
    --sev: var(--teal);
    background: var(--card);
    border: 1px solid var(--line);
    border-right: 8px solid var(--sev);
    border-radius: 14px;
    padding: 1.1rem 1.35rem 1.2rem;
    margin-bottom: 14px;
}
.insight.high   { --sev: var(--red); }
.insight.medium { --sev: #F59E0B; }
.insight.low    { --sev: var(--teal); }
.insight-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 0.8rem;
    margin-bottom: 0.9rem;
}
.insight-title {
    font-family: "Cairo", "Tahoma", sans-serif;
    font-weight: 800;
    font-size: 1.15rem;
    color: var(--ink);
}
.badge {
    padding: 0.2rem 0.85rem;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.85rem;
}
.badge.high   { background: #FDE8E8; color: #B42323; }
.badge.medium { background: #FFF0CC; color: #8A5A00; }
.badge.low    { background: #DDF5F1; color: #09695D; }
.insight-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
    gap: 12px;
}
.cell {
    background: #F5F8FB;
    border-radius: 10px;
    padding: 0.75rem 0.95rem;
    font-size: 0.95rem;
    line-height: 1.85;
}
.cell.rec { background: #FFF4D6; }
.cell-label {
    font-weight: 700;
    font-size: 0.82rem;
    color: var(--muted);
    margin-bottom: 0.15rem;
}

/* ---------- Actions ---------- */
.action {
    display: flex;
    align-items: flex-start;
    gap: 0.95rem;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 0.95rem 1.15rem;
    margin-bottom: 10px;
}
.action-ic {
    flex: none;
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: #EAF1F8;
    display: grid;
    place-items: center;
    font-size: 1.25rem;
}
.action-body { flex: 1; }
.action-type {
    font-family: "Cairo", "Tahoma", sans-serif;
    font-weight: 800;
    color: var(--ink);
}
.action-desc {
    color: #33465C;
    line-height: 1.85;
    margin: 0.1rem 0 0.55rem;
}

/* ---------- Chips ---------- */
.chip {
    display: inline-block;
    padding: 0.18rem 0.8rem;
    border-radius: 999px;
    font-size: 0.82rem;
    font-weight: 600;
}
.chip-warn { background: #FFF0CC; color: #8A5A00; }
.chip-ok   { background: #DDF5F1; color: #09695D; }
.chip-src  {
    direction: ltr;
    background: #E6EEF6;
    color: var(--ink-2);
    margin: 0 0 0.4rem 0.4rem;
}

/* ---------- Draft messages (letters) ---------- */
.draft {
    background: var(--card);
    border: 1px solid #CBD7E3;
    border-radius: 6px 6px 16px 16px;
    overflow: hidden;
    margin-bottom: 16px;
    box-shadow: 0 14px 30px -24px rgba(10, 37, 64, 0.5);
}
.draft-head {
    background: var(--ink);
    color: #fff;
    padding: 0.85rem 1.3rem;
}
.draft-to {
    font-family: "Cairo", "Tahoma", sans-serif;
    font-weight: 800;
    font-size: 1.05rem;
}
.draft-reason {
    color: #B9C9DC;
    font-size: 0.9rem;
    margin-top: 0.1rem;
}
.draft-body {
    margin: 1.1rem 1.3rem 0.9rem;
    padding-right: 1rem;
    border-right: 4px solid var(--amber);
    line-height: 2.1;
    color: var(--text);
}
.draft-foot { padding: 0 1.3rem 1.1rem; }

/* ---------- Expander ---------- */
div[data-testid="stExpander"] {
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
}

/* ---------- Chat input ---------- */
div[data-testid="stBottom"] > div { background: var(--paper); }
div[data-testid="stChatInput"] {
    border: 2px solid var(--ink);
    border-radius: 16px;
    background: var(--card);
}
div[data-testid="stChatInput"]:focus-within {
    border-color: var(--amber);
    box-shadow: 0 0 0 4px rgba(255, 176, 0, 0.28);
}

/* ---------- Sidebar ---------- */
section[data-testid="stSidebar"],
section[data-testid="stSidebar"] > div {
    background: var(--ink);
    direction: rtl;
    text-align: right;
}
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    font-family: "Cairo", "Tahoma", sans-serif;
    color: #fff;
}
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #E8EEF5;
}
section[data-testid="stSidebar"] hr { border-color: rgba(255, 255, 255, 0.15); }
section[data-testid="stSidebar"] div[role="radiogroup"] { gap: 0.5rem; }
section[data-testid="stSidebar"] div[role="radiogroup"] > label {
    width: 100%;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 12px;
    padding: 0.65rem 0.85rem;
    transition: border-color 0.15s, background 0.15s;
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:hover {
    border-color: var(--amber);
}
section[data-testid="stSidebar"] div[role="radiogroup"] > label:has(input:checked) {
    border-color: var(--amber);
    background: rgba(255, 176, 0, 0.14);
}
section[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    background: var(--amber);
    border: none;
    border-radius: 12px;
    padding: 0.7rem 1rem;
}
section[data-testid="stSidebar"] .stButton > button p {
    color: var(--ink);
    font-weight: 800;
}
section[data-testid="stSidebar"] .stButton > button:hover { background: #FFC53D; }
section[data-testid="stSidebar"] .stButton > button:focus-visible {
    outline: 3px solid #fff;
    outline-offset: 2px;
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------------
# HTML helpers
# ---------------------------------------------------------------------
# Streamlit's markdown ends an HTML block at the first blank line, and
# treats "$...$" as math. These helpers keep generated HTML on one line,
# escape model text, and neutralize "$".

def esc(value) -> str:
    """Escape short text (names, titles, values) for safe HTML."""
    text = " ".join(str(value).split())
    return html.escape(text).replace("$", "&#36;")


def rich(value) -> str:
    """Escape longer text, keep **bold** and line breaks."""
    text = html.escape(str(value).replace("\r\n", "\n")).replace("$", "&#36;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text.replace("\n", "<br>")


def compact(markup: str) -> str:
    return "".join(line.strip() for line in markup.splitlines())


def show(markup: str) -> None:
    st.markdown(compact(markup), unsafe_allow_html=True)


def section(icon: str, title: str, count: int | None = None) -> None:
    badge = f'<span class="sec-count">{count}</span>' if count is not None else ""
    show(
        f"""
        <div class="sec">
            <span class="sec-ic">{icon}</span>
            <span class="sec-title">{esc(title)}</span>
            <span class="sec-rule"></span>
            {badge}
        </div>
        """
    )


def approval_chip(required: bool, required_text: str, not_required_text: str) -> str:
    if required:
        return f'<span class="chip chip-warn">🔒 {esc(required_text)}</span>'
    return f'<span class="chip chip-ok">✔ {esc(not_required_text)}</span>'


SEVERITY_LABELS = {
    "high": "أهمية عالية",
    "medium": "أهمية متوسطة",
    "low": "أهمية منخفضة",
}

ACTION_LABELS = {
    "follow_up": ("🔔", "متابعة"),
    "message_draft": ("✉️", "مسودة رسالة"),
    "branch_review": ("🏢", "مراجعة فرع"),
    "shipment_check": ("📦", "فحص شحنة"),
    "no_action": ("✅", "لا يلزم إجراء"),
}


# ---------------------------------------------------------------------
# Page header
# ---------------------------------------------------------------------

show(
    """
    <div class="hero">
        <div class="hero-body">
            <div class="hero-title">مساعد عمليات شركة التوصيل</div>
            <p class="hero-sub">وكيل داخلي يساعد الإدارة على متابعة الشحنات، التأخير، المرتجعات، المدفوعات، وأداء الفروع.</p>
            <div class="route">
                <div class="route-stop"><span class="route-label">الفرع</span></div>
                <div class="route-line"></div>
                <div class="route-stop"><span class="route-label">العميل</span></div>
                <span class="route-truck">🚚</span>
            </div>
        </div>
    </div>
    """
)

with st.sidebar:
    st.header("إعدادات الوكيل")

    st.divider()

    st.subheader("أسئلة جاهزة")
    example_questions = [
        "أعطني ملخصًا تنفيذيًا عن وضع الشركة.",
        "كم عدد الشحنات المتأخرة؟ وما الإجراء المقترح؟",
        "ما الفروع التي تحتاج متابعة تشغيلية؟",
        "ما ملخص المدفوعات؟ وهل توجد مشكلة مالية؟",
        "جهز رسالة متابعة للفرع الأكثر تأخيرًا.",
    ]

    selected_example = st.radio(
        "اختر سؤالًا للتجربة",
        options=example_questions,
        index=None,
    )

    if st.button("استخدام السؤال"):
        if selected_example:
            st.session_state.pending_question = selected_example


if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ---------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------

def render_user(question: str) -> None:
    show(f'<div class="user-q">{rich(question)}</div>')


def render_answer(output):
    section("💬", "الإجابة")
    show(f'<div class="answer">{rich(output.answer)}</div>')

    if output.key_metrics:
        section("📊", "المؤشرات المهمة", len(output.key_metrics))
        tiles = "".join(
            f"""
            <div class="metric">
                <div class="metric-name">{esc(metric.name)}</div>
                <div class="metric-value">{esc(metric.value)}</div>
                <div class="metric-meaning">{esc(metric.meaning)}</div>
            </div>
            """
            for metric in output.key_metrics
        )
        show(f'<div class="metrics">{tiles}</div>')

    if output.operational_insights:
        section("🚨", "التنبيهات التشغيلية", len(output.operational_insights))
        for insight in output.operational_insights:
            severity = esc(insight.severity)
            label = SEVERITY_LABELS.get(insight.severity, severity)
            show(
                f"""
                <div class="insight {severity}">
                    <div class="insight-head">
                        <span class="insight-title">{esc(insight.title)}</span>
                        <span class="badge {severity}">{esc(label)}</span>
                    </div>
                    <div class="insight-grid">
                        <div class="cell">
                            <div class="cell-label">الدليل</div>
                            {esc(insight.evidence)}
                        </div>
                        <div class="cell">
                            <div class="cell-label">السبب المحتمل</div>
                            {esc(insight.possible_cause)}
                        </div>
                        <div class="cell rec">
                            <div class="cell-label">الإجراء المقترح</div>
                            {esc(insight.recommended_action)}
                        </div>
                    </div>
                </div>
                """
            )

    if output.proposed_actions:
        section("🧭", "الإجراءات المقترحة", len(output.proposed_actions))
        for action in output.proposed_actions:
            icon, label = ACTION_LABELS.get(
                action.action_type, ("📌", action.action_type)
            )
            chip = approval_chip(
                action.requires_human_approval,
                "يحتاج موافقة بشرية",
                "لا يحتاج موافقة بشرية",
            )
            show(
                f"""
                <div class="action">
                    <div class="action-ic">{icon}</div>
                    <div class="action-body">
                        <div class="action-type">{esc(label)}</div>
                        <div class="action-desc">{rich(action.description)}</div>
                        {chip}
                    </div>
                </div>
                """
            )

    if output.draft_messages:
        section("✉️", "مسودات الرسائل", len(output.draft_messages))
        for draft in output.draft_messages:
            chip = approval_chip(
                draft.requires_human_approval,
                "تحتاج مراجعة بشرية قبل الإرسال",
                "لا تحتاج مراجعة بشرية",
            )
            show(
                f"""
                <div class="draft">
                    <div class="draft-head">
                        <div class="draft-to">إلى: {esc(draft.target)}</div>
                        <div class="draft-reason">سبب المتابعة: {esc(draft.reason)}</div>
                    </div>
                    <div class="draft-body">{rich(draft.message)}</div>
                    <div class="draft-foot">{chip}</div>
                </div>
                """
            )

    if output.used_data_sources:
        with st.expander("مصادر البيانات المستخدمة"):
            chips = "".join(
                f'<span class="chip chip-src">{esc(source)}</span>'
                for source in output.used_data_sources
            )
            show(f"<div>{chips}</div>")


# ---------------------------------------------------------------------
# Conversation
# ---------------------------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "user":
            render_user(message["content"])
        else:
            render_answer(message["content"])


question = st.chat_input("اكتب سؤالك هنا...")

if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None

if question:
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        render_user(question)

    deps = create_agent_deps()

    with st.chat_message("assistant"):
        with st.spinner("الوكيل يحلل البيانات ويتصل بالـ API..."):
            result = shipping_agent.run_sync(question, deps=deps)
            render_answer(result.output)

    st.session_state.messages.append({"role": "assistant", "content": result.output})