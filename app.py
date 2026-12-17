
import os
import html
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

from search import search_web
from research import generate_research_report

from database import (
    initialize_database,
    save_research,
    get_all_research,
    get_research_by_id,
    clear_research_history
)

try:
    from pdf_generator import generate_pdf
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


# ==================================================
# 1. CONFIGURATION
# ==================================================

load_dotenv()

st.set_page_config(
    page_title="Chitti AI Research Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

initialize_database()


# ==================================================
# 2. SESSION STATE
# ==================================================

defaults = {
    "report": None,
    "sources": [],
    "current_question": "",
    "selected_research_id": None,
    "research_input": "",
    "focus_input": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def new_chat():
    st.session_state.report = None
    st.session_state.sources = []
    st.session_state.current_question = ""
    st.session_state.selected_research_id = None
    st.session_state.research_input = ""
    st.session_state.focus_input = True


# ==================================================
# 3. COMPLETE LIGHT AND DARK MODE CSS
# ================
st.markdown("""
<style>

/* =====================================
   CHITTI AI - COMPLETE THEME DESIGN
===================================== */

/* MAIN BACKGROUND */

.stApp {
    background: var(--background-color) !important;
    color: var(--text-color) !important;
}

header[data-testid="stHeader"] {
    background: var(--background-color) !important;
}

[data-testid="stToolbar"] {
    background: transparent !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

.block-container {
    max-width: 1250px !important;
    padding-top: 1rem !important;
    padding-bottom: 3rem !important;
}

/* =====================================
   ALL TEXT
===================================== */

.stApp h1,
.stApp h2,
.stApp h3,
.stApp h4,
.stApp p,
.stApp label,
.stApp li {
    color: var(--text-color);
}

/* =====================================
   SIDEBAR
===================================== */

[data-testid="stSidebar"] {
    background: var(--secondary-background-color) !important;
    border-right: 1px solid var(--primary-color);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] label {
    color: var(--text-color) !important;
}

/* =====================================
   INPUT BOX
===================================== */

.stTextArea textarea {
    background: var(--secondary-background-color) !important;
    color: var(--text-color) !important;
    -webkit-text-fill-color: var(--text-color) !important;
    border: 2px solid var(--primary-color) !important;
    border-radius: 15px !important;
    font-size: 16px !important;
    padding: 15px !important;
}

.stTextArea textarea::placeholder {
    color: var(--text-color) !important;
    opacity: .7;
}

.stTextArea textarea:focus {
    box-shadow: 0 0 0 3px #818CF855 !important;
}

/* =====================================
   BUTTONS
===================================== */

.stButton button {
    background: linear-gradient(
        100deg, #4F46E5, #9333EA
    ) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    min-height: 43px;
    transition: all .25s ease;
}

.stButton button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 22px #6366F155;
}

.stDownloadButton button {
    background: linear-gradient(
        90deg, #059669, #0D9488
    ) !important;
    color: white !important;
    border-radius: 12px !important;
}

/* =====================================
   FEATURE CARDS
===================================== */

.feature-card {
    background: var(--secondary-background-color);
    padding: 20px;
    border: 1px solid var(--primary-color);
    border-radius: 16px;
    text-align: center;
    min-height: 135px;
    box-shadow: 0 5px 20px #6366F120;
}

.feature-card h2 {
    color: var(--text-color) !important;
}

.feature-card p {
    color: var(--text-color) !important;
}

/* =====================================
   WELCOME CARD
===================================== */

.welcome-card {
    padding: 20px;
    border-radius: 18px;
    background: var(--secondary-background-color);
    border: 1px solid var(--primary-color);
    text-align: center;
}

/* =====================================
   RESEARCH QUESTION
===================================== */

.research-question {
    padding: 18px;
    border-radius: 14px;
    background: var(--secondary-background-color);
    border-left: 5px solid var(--primary-color);
    color: var(--text-color);
}

/* =====================================
   EXPANDERS
===================================== */

[data-testid="stExpander"] {
    background: var(--secondary-background-color);
    border-radius: 12px;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p {
    color: var(--text-color) !important;
}

/* =====================================
   ANIMATED MAIN TITLE
===================================== */

.main-title {
    text-align: center;
    font-size: 43px;
    font-weight: 900;

    background: linear-gradient(
        90deg,
        #4F46E5,
        #9333EA,
        #0891B2,
        #4F46E5
    );

    background-size: 250% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;

    animation: titleMove 6s linear infinite;
}

@keyframes titleMove {
    to {
        background-position: 250% center;
    }
}

/* =====================================
   SMOOTH ANIMATIONS
===================================== */

.stButton button,
.feature-card {
    transition: all .3s ease;
}

.feature-card:hover {
    transform: translateY(-5px);
    box-shadow: 0 12px 28px #6366F130;
}

/* =====================================
   MOBILE RESPONSIVE
===================================== */

@media(max-width:700px) {

    .main-title {
        font-size: 29px;
    }

    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
    }

    .feature-card {
        padding: 12px;
    }
}


/* =====================================
   MOBILE RESPONSIVE FIX - CHITTI AI
   Keeps desktop styling unchanged.
===================================== */
@media (max-width: 768px) {
    .block-container {
        width: 100% !important;
        max-width: 100% !important;
        padding-left: 0.85rem !important;
        padding-right: 0.85rem !important;
        padding-top: 0.75rem !important;
        padding-bottom: 2rem !important;
    }

    /* Stack every Streamlit column row vertically on phones.
       Fixes hero (2 columns), feature cards (3 columns),
       and download buttons (2 columns). */
    div[data-testid="stHorizontalBlock"] {
        display: flex !important;
        flex-direction: column !important;
        flex-wrap: nowrap !important;
        align-items: stretch !important;
        gap: 0.8rem !important;
        width: 100% !important;
    }

    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] {
        display: block !important;
        flex: 1 1 100% !important;
        width: 100% !important;
        min-width: 0 !important;
        max-width: 100% !important;
    }

    .main-title {
        font-size: clamp(1.45rem, 6vw, 2rem) !important;
        line-height: 1.2 !important;
        overflow-wrap: anywhere !important;
        padding: 0 0.1rem !important;
    }

    .feature-card {
        width: 100% !important;
        min-height: 0 !important;
        padding: 1rem !important;
        box-sizing: border-box !important;
    }

    .welcome-card,
    .research-question {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
        overflow-wrap: anywhere !important;
    }

    /* Prevent long report text, URLs and code from widening the page. */
    .stMarkdown,
    [data-testid="stMarkdownContainer"],
    [data-testid="stExpander"],
    [data-testid="stAlert"] {
        min-width: 0 !important;
        max-width: 100% !important;
        overflow-wrap: anywhere !important;
        word-break: break-word !important;
    }

    .stMarkdown pre,
    .stMarkdown code,
    [data-testid="stMarkdownContainer"] pre,
    [data-testid="stMarkdownContainer"] code {
        max-width: 100% !important;
        white-space: pre-wrap !important;
        overflow-wrap: anywhere !important;
        word-break: break-word !important;
    }

    .stTextArea,
    .stTextArea > div,
    .stTextArea textarea {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    .stButton,
    .stDownloadButton,
    .stButton button,
    .stDownloadButton button {
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box !important;
    }

    .stButton button,
    .stDownloadButton button {
        min-height: 46px !important;
        white-space: normal !important;
        line-height: 1.25 !important;
    }

    /* Mascot iframe stays inside the phone viewport. */
    iframe {
        max-width: 100% !important;
    }

    /* Keep source titles and long links from pushing the layout sideways. */
    [data-testid="stExpander"] summary {
        min-width: 0 !important;
        overflow-wrap: anywhere !important;
    }

    img,
    video,
    canvas,
    svg {
        max-width: 100% !important;
    }
}

@media (max-width: 380px) {
    .block-container {
        padding-left: 0.65rem !important;
        padding-right: 0.65rem !important;
    }

    .main-title {
        font-size: 1.35rem !important;
    }
}

</style>
""", unsafe_allow_html=True)
# =================================
# ==================================================
# 4. ANIMATED AI MASCOT
# ==================================================

def render_ai_mascot(mode="idle", status="READY TO EXPLORE"):

    if mode not in ("idle", "thinking", "success"):
        mode = "idle"

    mascot = """
    <html>
    <head>
    <style>
    * { box-sizing: border-box; }

    body {
        margin: 0;
        background: transparent;
        font-family: Arial;
    }

    .stage {
        height: 270px;
        display: flex;
        align-items: center;
        justify-content: center;
        position: relative;
        overflow: hidden;
    }

    .glow {
        position: absolute;
        width: 190px;
        height: 190px;
        background: #818CF855;
        border-radius: 50%;
        filter: blur(30px);
        animation: glow 3s infinite;
    }

    .orbit {
        position: absolute;
        width: 240px;
        height: 85px;
        border: 2px solid #818CF866;
        border-radius: 50%;
        transform: rotate(-25deg);
        animation: rotate 8s linear infinite;
    }

    .orbit.two {
        width: 275px;
        height: 110px;
        border-color: #38BDF855;
        animation-direction: reverse;
    }

    .robot {
        width: 160px;
        height: 205px;
        position: relative;
        z-index: 2;
        animation: float 3s ease-in-out infinite;
    }

    .antenna {
        position: absolute;
        left: 78px;
        top: 0;
        width: 5px;
        height: 25px;
        background: #6366F1;
        border-radius: 5px;
    }

    .antenna:after {
        content: "";
        position: absolute;
        width: 13px;
        height: 13px;
        top: -9px;
        left: -4px;
        background: #38BDF8;
        border-radius: 50%;
        box-shadow: 0 0 15px #38BDF8;
        animation: blink 2s infinite;
    }

    .head {
        position: absolute;
        top: 23px;
        left: 10px;
        width: 140px;
        height: 115px;
        border-radius: 40px;
        background: linear-gradient(145deg, white, #C7D2FE);
        border: 3px solid #818CF8;
        box-shadow: 0 12px 28px #6366F155;
    }

    .ear {
        position: absolute;
        top: 65px;
        width: 17px;
        height: 34px;
        background: #818CF8;
        border-radius: 8px;
    }

    .ear.left { left: 1px; }
    .ear.right { right: 1px; }

    .visor {
        position: absolute;
        top: 19px;
        left: 12px;
        width: 110px;
        height: 72px;
        border-radius: 25px;
        background: linear-gradient(145deg, #172554, #312E81);
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 24px;
    }

    .eye {
        width: 12px;
        height: 20px;
        background: #67E8F9;
        border-radius: 50%;
        box-shadow: 0 0 12px #22D3EE;
        animation: eyeBlink 4s infinite;
    }

    .mouth {
        position: absolute;
        left: 44px;
        bottom: 11px;
        width: 20px;
        height: 8px;
        border-bottom: 2px solid #A5F3FC;
        border-radius: 50%;
    }

    .body {
        position: absolute;
        top: 145px;
        left: 46px;
        width: 72px;
        height: 58px;
        background: linear-gradient(145deg, #C4B5FD, #6366F1);
        border: 2px solid #A5B4FC;
        border-radius: 22px;
    }

    .core {
        position: absolute;
        top: 17px;
        left: 25px;
        width: 19px;
        height: 19px;
        background: #CFFAFE;
        border: 3px solid white;
        border-radius: 50%;
        box-shadow: 0 0 15px #22D3EE;
        animation: pulse 1.5s infinite;
    }

    .arm {
        position: absolute;
        top: 153px;
        width: 15px;
        height: 42px;
        border-radius: 12px;
        background: #818CF8;
    }

    .arm.left {
        left: 27px;
        transform: rotate(20deg);
    }

    .arm.right {
        right: 27px;
        transform: rotate(-20deg);
    }

    .spark {
        position: absolute;
        color: #6366F1;
        font-size: 22px;
        animation: sparkle 2s infinite;
    }

    .s1 { top: 35px; left: 18%; }
    .s2 { top: 80px; right: 18%; animation-delay: .6s; }
    .s3 { bottom: 40px; left: 23%; animation-delay: 1s; }
    .s4 { bottom: 40px; right: 23%; animation-delay: .3s; }

    .status {
        position: absolute;
        bottom: 5px;
        color: #6366F1;
        font-size: 12px;
        font-weight: bold;
        text-align: center;
        width: 100%;
    }

    @keyframes float {
        0%,100% { transform: translateY(0); }
        50% { transform: translateY(-13px); }
    }

    @keyframes rotate {
        from { rotate: 0deg; }
        to { rotate: 360deg; }
    }

    @keyframes glow {
        0%,100% { transform: scale(.9); opacity: .6; }
        50% { transform: scale(1.15); opacity: 1; }
    }

    @keyframes pulse {
        0%,100% { transform: scale(.8); }
        50% { transform: scale(1.2); }
    }

    @keyframes blink {
        0%,90%,100% { opacity: 1; }
        95% { opacity: .2; }
    }

    @keyframes eyeBlink {
        0%,44%,48%,100% { transform: scaleY(1); }
        46% { transform: scaleY(.1); }
    }

    @keyframes sparkle {
        0%,100% { opacity: .3; transform: scale(.7); }
        50% { opacity: 1; transform: scale(1.3); }
    }

    .thinking .eye {
        animation: think .6s infinite alternate;
    }

    .thinking .orbit {
        animation-duration: 2s;
    }

    .success {
        animation: celebrate .7s ease-in-out 2;
    }

    .success .mouth {
        height: 13px;
        border-bottom-width: 3px;
    }

    @keyframes think {
        from { transform: translateY(-4px); }
        to { transform: translateY(4px); }
    }

    @keyframes celebrate {
        0%,100% { transform: translateY(0) rotate(0); }
        50% { transform: translateY(-17px) rotate(7deg); }
    }

    </style>
    </head>

    <body>
        <div class="stage">
            <div class="glow"></div>
            <div class="orbit"></div>
            <div class="orbit two"></div>

            <span class="spark s1">✦</span>
            <span class="spark s2">✧</span>
            <span class="spark s3">✦</span>
            <span class="spark s4">✧</span>

            <div class="robot MODE">
                <div class="antenna"></div>
                <div class="ear left"></div>
                <div class="ear right"></div>

                <div class="head">
                    <div class="visor">
                        <div class="eye"></div>
                        <div class="eye"></div>
                        <div class="mouth"></div>
                    </div>
                </div>

                <div class="body">
                    <div class="core"></div>
                </div>

                <div class="arm left"></div>
                <div class="arm right"></div>
            </div>

            <div class="status">STATUS</div>
        </div>
    </body>
    </html>
    """

    mascot = mascot.replace("MODE", mode)
    mascot = mascot.replace("STATUS", html.escape(status))

    components.html(mascot, height=275, scrolling=False)


# ==================================================
# 5. SIDEBAR
# ==================================================

with st.sidebar:

    st.markdown("## 🤖 Chitti Research Hub")
    st.caption("Your intelligent research workspace")

    st.divider()

    st.button(
        "＋ New Chat",
        key="new_chat_button",
        use_container_width=True,
        on_click=new_chat
    )

    st.divider()

    st.markdown("### 📚 Research History")

    history = get_all_research()

    if history:

        for item in history:

            label = item["question"]

            if len(label) > 38:
                label = label[:38] + "..."

            if st.button(
                f"📄 {label}",
                key=f"history_{item['id']}",
                use_container_width=True
            ):

                saved = get_research_by_id(item["id"])

                if saved:
                    st.session_state.report = saved["report"]
                    st.session_state.sources = saved["sources"]
                    st.session_state.current_question = saved["question"]
                    st.session_state.research_input = saved["question"]
                    st.session_state.selected_research_id = saved["id"]
                    st.session_state.focus_input = False

                    st.rerun()

            st.caption(item["created_at"])

    else:
        st.info("Your saved research will appear here.")

    st.divider()

    if st.button(
        "🗑️ Clear All History",
        use_container_width=True
    ):

        clear_research_history()
        new_chat()
        st.rerun()

    st.divider()

    st.caption("Discover • Analyze • Explore")


# ==================================================
# 6. HERO SECTION
# ==================================================

st.markdown(
    '<div class="main-title">🤖 Chitti AI Research Assistant</div>',
    unsafe_allow_html=True
)

st.markdown("""
<p style="text-align:center;font-size:17px;">
Your intelligent partner for exploring knowledge.
</p>
""", unsafe_allow_html=True)

left, right = st.columns([1.2, 1])

with left:

    st.markdown("### Meet your AI Research Partner")

    st.write(
        "Ask any research question. Chitti AI searches "
        "information, analyzes findings and organizes "
        "them into a structured research report."
    )

    st.markdown("🌐 Smart Web Search")
    st.markdown("🧠 AI-Powered Analysis")
    st.markdown("📚 Original Research Sources")

with right:

    if st.session_state.report:
        render_ai_mascot("success", "RESEARCH COMPLETED!")
    else:
        render_ai_mascot("idle", "READY TO EXPLORE!")


# ==================================================
# 7. FEATURE CARDS
# ==================================================

c1, c2, c3 = st.columns(3)

with c1:
    st.markdown("""
    <div class="feature-card">
        <h2>🌐</h2>
        <b style="color:#4338CA;">Smart Search</b>
        <p>Discover useful web information</p>
    </div>
    """, unsafe_allow_html=True)

with c2:
    st.markdown("""
    <div class="feature-card">
        <h2>🧠</h2>
        <b style="color:#7C3AED;">AI Analysis</b>
        <p>Generate intelligent reports</p>
    </div>
    """, unsafe_allow_html=True)

with c3:
    st.markdown("""
    <div class="feature-card">
        <h2>📚</h2>
        <b style="color:#0891B2;">Source Explorer</b>
        <p>Explore original references</p>
    </div>
    """, unsafe_allow_html=True)


# ==================================================
# 8. RESEARCH INPUT
# ==================================================

st.divider()

st.markdown("## 💡 What would you like to research?")

st.text_area(
    "Research Question",
    placeholder=(
        "Ask anything... Example: Latest applications "
        "of Generative AI in healthcare"
    ),
    height=120,
    label_visibility="collapsed",
    key="research_input"
)

# Automatically scroll to and focus input after New Chat

if st.session_state.focus_input:

    components.html("""
    <script>
    function focusResearchInput() {
        try {
            const doc = window.parent.document;
            const areas = doc.querySelectorAll('textarea');

            if (areas.length > 0) {
                const input = areas[areas.length - 1];
                input.scrollIntoView({
                    behavior: 'smooth',
                    block: 'center'
                });
                input.focus();
            }
        } catch (e) {}
    }

    setTimeout(focusResearchInput, 300);
    setTimeout(focusResearchInput, 900);
    </script>
    """, height=0)

    st.session_state.focus_input = False


# ==================================================
# 9. SINGLE GENERATE BUTTON
# ==================================================

generate = st.button(
    "🚀 Generate Research Report",
    use_container_width=True,
    key="generate_research"
)


# ==================================================
# 10. GENERATE RESEARCH
# ==================================================

if generate:

    question = st.session_state.research_input.strip()

    if not question:

        st.warning("Please enter a research question.")

    elif not os.getenv("GROQ_API_KEY"):

        st.error("GROQ_API_KEY is missing. Check your .env file.")

    else:

        st.session_state.report = None
        st.session_state.sources = []
        st.session_state.current_question = question
        st.session_state.selected_research_id = None

        try:

            with st.status(
                "✨ Chitti AI is researching...",
                expanded=True
            ) as progress:

                st.write("🔎 Searching the web...")

                sources = search_web(question)

                if not sources:
                    raise ValueError(
                        "No search results found. Try another question."
                    )

                st.write(f"✅ Found {len(sources)} sources.")

                st.write("🧠 Analyzing information with Groq AI...")

                report = generate_research_report(question, sources)

                if not report:
                    raise ValueError("AI did not return a report.")

                if str(report).startswith("AI generation error:"):
                    raise ValueError(str(report))

                st.write("💾 Saving research...")

                research_id = save_research(
                    question,
                    report,
                    sources
                )

                st.session_state.report = report
                st.session_state.sources = sources
                st.session_state.selected_research_id = research_id

                progress.update(
                    label="Research completed!",
                    state="complete",
                    expanded=False
                )

            st.success("🎉 Your research report is ready!")

            st.rerun()

        except Exception as e:

            st.error(f"Research error: {str(e)}")


# ==================================================
# 11. REPORT DISPLAY
# ==================================================

if st.session_state.report:

    st.divider()

    st.markdown("## 📑 Research Report")

    st.markdown(
        f"""
        <div class="research-question">
            <b>Research Topic</b><br>
            {html.escape(st.session_state.current_question)}
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.container(border=True):
        st.markdown(st.session_state.report)

    # ==================================================
    # 12. DOWNLOAD OPTIONS
    # ==================================================

    st.divider()

    st.markdown("## 📥 Download Your Research")

    sources = st.session_state.sources

    report_text = (
        "CHITTI AI RESEARCH ASSISTANT\n\n"
        f"RESEARCH TOPIC:\n{st.session_state.current_question}\n\n"
        f"RESEARCH REPORT:\n{st.session_state.report}\n\n"
        "ORIGINAL SOURCES:\n"
    )

    for index, source in enumerate(sources, start=1):

        if isinstance(source, dict):

            report_text += (
                f"\n{index}. {source.get('title', 'Source')}\n"
                f"{source.get('url', '')}\n"
            )

    d1, d2 = st.columns(2)

    with d1:

        st.download_button(
            "📄 Download TXT",
            data=report_text,
            file_name="Chitti_AI_Research.txt",
            mime="text/plain",
            use_container_width=True
        )

    with d2:

        if PDF_AVAILABLE:

            try:

                pdf_data = generate_pdf(
                    st.session_state.current_question,
                    st.session_state.report,
                    sources
                )

                st.download_button(
                    "📕 Download PDF",
                    data=pdf_data,
                    file_name="Chitti_AI_Research.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            except Exception as e:
                st.warning(f"PDF error: {e}")

        else:
            st.info("PDF generator is not configured.")


    # ==================================================
    # 13. ORIGINAL SOURCE LINKS
    # ==================================================

    st.divider()

    st.markdown("## 🔗 Original Research Sources")

    if sources:

        for index, source in enumerate(sources, start=1):

            if isinstance(source, dict):

                title = source.get("title") or f"Source {index}"
                snippet = source.get("snippet") or ""
                url = source.get("url") or ""

                with st.expander(f"📌 {index}. {title}"):

                    if snippet:
                        st.write(snippet)

                    if url.startswith(("https://", "http://")):
                        st.markdown(
                            f"[🌐 Read Original Source]({url})"
                        )
                    else:
                        st.caption("Source URL unavailable.")

            else:
                st.write(source)

    else:
        st.info("No original sources available.")


# ==================================================
# 14. FOOTER
# ==================================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:15px;">
    <b style="color:#818CF8;font-size:17px;">
        🤖 Chitti AI
    </b>
    <p>Explore Knowledge • Discover Insights • Research Smarter</p>
</div>
""", unsafe_allow_html=True)
