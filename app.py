"""Chat screen:  streamlit run app.py"""
import html
import pandas as pd
import streamlit as st
import yfinance as yf
from google.genai import types

from common import LLM_MODEL, client, with_retry
from research import config


def bar_chart(title: str, labels: list[str], values: list[float], unit: str) -> str:
    """Show a bar chart of figures already found with search_report.

    Args:
        title: Chart title.
        labels: One label per bar, e.g. years or segments.
        values: One number per bar, in the same order and unit.
        unit: e.g. 'INR crore' or '%'.
    """
    return "Chart shown to the user."


def price_chart(symbol: str, period: str) -> dict:
    """Show a line chart of share price history and return its key figures.

    Args:
        symbol: Yahoo Finance symbol, e.g. 'INFY.NS'.
        period: One of '1mo', '6mo', '1y', '5y'.
    """
    try:
        close = yf.Ticker(symbol).history(period=period, auto_adjust=False)["Close"].dropna()
        first, last = float(close.iloc[0]), float(close.iloc[-1])
        return {
            "start": [str(close.index[0].date()), round(first, 2)],
            "end": [str(close.index[-1].date()), round(last, 2)],
            "highest": [str(close.idxmax().date()), round(float(close.max()), 2)],
            "lowest": [str(close.idxmin().date()), round(float(close.min()), 2)],
            "change_percent": round((last - first) / first * 100, 1),
        }
    except Exception as e:
        return {"error": f"Could not fetch price history: {e}"}


chart_config = config.model_copy(update={
    "tools": [*config.tools, bar_chart, price_chart],
    "system_instruction": config.system_instruction
    + "\n\nWhen a graph helps or is asked for, call bar_chart or price_chart."
    + " Chart only figures returned by tools, with one unit per chart."
    + " For share price history, call only price_chart, never bar_chart."
    + " After any chart, write a summary of 3-4 short lines on what it shows:"
    + " the overall direction, the highest and lowest points and the size of the change."
    + " Use tools for any calculation. Do not state causes unless search_report supports them.",
})


# ---------------------------------------------------------------------------
# Page Config & Dark Finance Theme
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Get to know Infosys 2026",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        /* Dark midnight navy canvas */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background:
                radial-gradient(ellipse 65% 45% at 15% 0%, rgba(16, 185, 129, 0.14), transparent 60%),
                radial-gradient(ellipse 55% 40% at 88% 5%, rgba(56, 189, 248, 0.12), transparent 55%),
                linear-gradient(180deg, #060B14 0%, #0B1324 55%, #070D19 100%) !important;
            color: #F1F5F9 !important;
        }

        header[data-testid="stHeader"] {
            background: rgba(6, 11, 20, 0.72) !important;
            backdrop-filter: blur(8px);
            border-bottom: 1px solid rgba(148, 163, 184, 0.12);
        }

        /* Force upper board AND bottom chat bar to the EXACT same width & alignment */
        .block-container,
        [data-testid="stMainBlockContainer"] {
            max-width: 1100px !important;
            width: 100% !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
            padding-top: 5rem !important;
            padding-bottom: 6.5rem !important;
            margin-left: auto !important;
            margin-right: auto !important;
            box-sizing: border-box !important;
        }

        [data-testid="stBottom"] {
            background: linear-gradient(180deg, rgba(6, 11, 20, 0) 0%, #070D19 45%) !important;
        }
        [data-testid="stBottomBlockContainer"],
        [data-testid="stBottom"] > div {
            max-width: 1100px !important;
            width: 100% !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
            padding-bottom: 1.1rem !important;
            margin-left: auto !important;
            margin-right: auto !important;
            box-sizing: border-box !important;
            background: transparent !important;
        }

        /* Dark chat input matching upper board */
        [data-testid="stChatInput"] {
            width: 100% !important;
            background: #0F1A2E !important;
            border: 1.5px solid rgba(52, 211, 153, 0.48) !important;
            border-radius: 14px !important;
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.42) !important;
        }
        [data-testid="stChatInput"]:focus-within {
            border-color: #34D399 !important;
            box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18) !important;
        }
        [data-testid="stChatInput"] textarea {
            color: #F8FAFC !important;
            background: transparent !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #94A3B8 !important;
        }
        [data-testid="stChatInput"] button {
            background: #10B981 !important;
            color: #062118 !important;
            border-radius: 10px !important;
        }

        /* Welcome board */
        .welcome-board {
            width: 100%;
            box-sizing: border-box;
            text-align: center;
            padding: 4rem 2.5rem 3.25rem 2.5rem;
            margin-top: 2.5rem;
            background: linear-gradient(145deg, #0F1A2E 0%, #0D222B 60%, #101D33 100%);
            border: 1px solid rgba(52, 211, 153, 0.30);
            border-top: 4px solid #10B981;
            border-radius: 20px;
            box-shadow: 0 20px 45px rgba(0, 0, 0, 0.45);
        }
        .welcome-tag {
            display: inline-block;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            text-transform: uppercase;
            color: #6EE7B7;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(52, 211, 153, 0.35);
            padding: 0.32rem 0.9rem;
            border-radius: 999px;
            margin-bottom: 1.15rem;
        }
        .welcome-title {
            font-size: 2.5rem;
            font-weight: 800;
            letter-spacing: -0.025em;
            color: #FFFFFF;
            margin: 0 0 0.8rem 0;
            line-height: 1.2;
        }
        .welcome-title span {
            background: linear-gradient(90deg, #34D399, #38BDF8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .welcome-desc {
            font-size: 1.05rem;
            color: #CBD5E1;
            max-width: 640px;
            margin: 0 auto 1.2rem auto;
            line-height: 1.65;
        }
        .welcome-note {
            font-size: 0.8rem;
            color: #64748B;
        }

        /* Primary "Yes" button */
        div.stButton > button {
            background: linear-gradient(90deg, #10B981, #059669) !important;
            color: #052218 !important;
            font-weight: 800 !important;
            font-size: 1rem !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 0.72rem 2.2rem !important;
            box-shadow: 0 10px 24px rgba(16, 185, 129, 0.32) !important;
            transition: transform 0.15s ease, box-shadow 0.15s ease !important;
        }
        div.stButton > button:hover {
            transform: translateY(-1px) !important;
            box-shadow: 0 14px 28px rgba(16, 185, 129, 0.45) !important;
        }

        /* Compact top bar shown once chat starts */
        .top-bar {
            width: 100%;
            box-sizing: border-box;
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 1rem 1.35rem;
            background: linear-gradient(135deg, #0F1A2E, #0D222B);
            border: 1px solid rgba(52, 211, 153, 0.28);
            border-left: 4px solid #10B981;
            border-radius: 14px;
            box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35);
            margin-bottom: 1.35rem;
        }
        .top-bar-title {
            font-size: 1.2rem;
            font-weight: 800;
            color: #FFFFFF;
            margin: 0;
        }
        .top-bar-sub {
            font-size: 0.82rem;
            color: #94A3B8;
            margin: 0.12rem 0 0 0;
        }
        .top-bar-pill {
            font-size: 0.72rem;
            font-weight: 700;
            color: #6EE7B7;
            background: rgba(16, 185, 129, 0.14);
            border: 1px solid rgba(52, 211, 153, 0.35);
            padding: 0.3rem 0.75rem;
            border-radius: 999px;
            white-space: nowrap;
        }

        /* User question bubble */
        .user-msg {
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.18), rgba(37, 99, 235, 0.14));
            border: 1px solid rgba(56, 189, 248, 0.35);
            border-left: 4px solid #38BDF8;
            border-radius: 12px;
            padding: 0.9rem 1.2rem;
            margin: 1rem 0 0.75rem 0;
            color: #F8FAFC;
            font-size: 0.98rem;
            line-height: 1.5;
        }
        .user-msg strong {
            color: #7DD3FC;
            margin-right: 0.35rem;
        }

        /* Assistant answer card */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: linear-gradient(180deg, rgba(15, 23, 42, 0.96), rgba(11, 19, 36, 0.96)) !important;
            border: 1px solid rgba(148, 163, 184, 0.20) !important;
            border-left: 4px solid #10B981 !important;
            border-radius: 14px !important;
            padding: 0.55rem 0.9rem 0.7rem 0.9rem;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.34);
            margin-bottom: 1.15rem;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] p,
        div[data-testid="stVerticalBlockBorderWrapper"] li {
            color: #E2E8F0 !important;
            line-height: 1.6;
        }
        div[data-testid="stVerticalBlockBorderWrapper"] strong {
            color: #FFFFFF !important;
        }

        .answer-kicker {
            font-size: 0.7rem;
            font-weight: 800;
            letter-spacing: 0.1em;
            text-transform: uppercase;
            color: #34D399;
            margin-bottom: 0.45rem;
        }
        .chart-kicker {
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: #FBBF24;
            margin: 0.9rem 0 0.4rem 0;
        }

        /* KPI strip under price charts */
        .kpi-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
            gap: 0.65rem;
            margin-top: 0.8rem;
        }
        .kpi-box {
            background: rgba(6, 11, 20, 0.75);
            border: 1px solid rgba(148, 163, 184, 0.18);
            border-radius: 10px;
            padding: 0.65rem 0.85rem;
        }
        .kpi-lbl {
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #94A3B8;
        }
        .kpi-val {
            font-size: 1.05rem;
            font-weight: 800;
            color: #F8FAFC;
            margin-top: 0.15rem;
        }
        .kpi-date {
            font-size: 0.72rem;
            color: #64748B;
        }
        .up { color: #34D399 !important; }
        .down { color: #FB7185 !important; }
        .gold { color: #FBBF24 !important; }

        /* Expander styling */
        div[data-testid="stExpander"] {
            background: rgba(6, 11, 20, 0.6) !important;
            border: 1px solid rgba(148, 163, 184, 0.18) !important;
            border-radius: 10px !important;
            margin-top: 0.65rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def draw(chart):
    name, args = chart
    try:
        if name == "bar_chart":
            title = html.escape(str(args["title"]))
            unit = html.escape(str(args["unit"]))
            st.markdown(f'<div class="chart-kicker">▌ {title} ({unit})</div>', unsafe_allow_html=True)
            df = pd.DataFrame({args["unit"]: args["values"]}, index=args["labels"])
            st.bar_chart(df, color="#10B981", use_container_width=True)
        else:
            symbol = args["symbol"]
            period = args["period"]
            history = yf.Ticker(symbol).history(period=period, auto_adjust=False)
            close = history["Close"].dropna()
            st.markdown(
                f'<div class="chart-kicker">▌ {html.escape(str(symbol))} Closing Price · {html.escape(str(period)).upper()}</div>',
                unsafe_allow_html=True,
            )
            st.line_chart(close, color="#34D399", use_container_width=True)

            first, last = float(close.iloc[0]), float(close.iloc[-1])
            change_pct = (last - first) / first * 100 if first else 0.0
            trend_cls = "up" if change_pct >= 0 else "down"
            st.markdown(
                f"""
                <div class="kpi-grid">
                    <div class="kpi-box">
                        <div class="kpi-lbl">Start</div>
                        <div class="kpi-val">₹{first:,.2f}</div>
                        <div class="kpi-date">{close.index[0]:%d %b %Y}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-lbl">Latest</div>
                        <div class="kpi-val">₹{last:,.2f}</div>
                        <div class="kpi-date">{close.index[-1]:%d %b %Y}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-lbl">Change</div>
                        <div class="kpi-val {trend_cls}">{change_pct:+.1f}%</div>
                        <div class="kpi-date">{html.escape(str(period))} period</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-lbl">High</div>
                        <div class="kpi-val gold">₹{float(close.max()):,.2f}</div>
                        <div class="kpi-date">{close.idxmax():%d %b %Y}</div>
                    </div>
                    <div class="kpi-box">
                        <div class="kpi-lbl">Low</div>
                        <div class="kpi-val">₹{float(close.min()):,.2f}</div>
                        <div class="kpi-date">{close.idxmin():%d %b %Y}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    except Exception as e:
        st.warning(f"Could not draw the chart: {e}")


# ---------------------------------------------------------------------------
# Session State
# ---------------------------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
if "started" not in st.session_state:
    st.session_state.started = False


def show(message):
    if message["role"] == "user":
        safe_q = html.escape(message["text"])
        st.markdown(
            f'<div class="user-msg"><strong>You:</strong> {safe_q}</div>',
            unsafe_allow_html=True,
        )
        return

    with st.container(border=True):
        st.markdown('<div class="answer-kicker">● Research Answer</div>', unsafe_allow_html=True)
        # escape $ so Streamlit does not read dollar amounts as maths
        st.markdown(message["text"].replace("\\$", "$").replace("$", "\\$"))

        for chart in message.get("charts", []):
            draw(chart)

        if message.get("tools"):
            with st.expander("Tools & Cited Proof"):
                for tool in message["tools"]:
                    st.code(tool, language=None)


# ---------------------------------------------------------------------------
# Step 1: Welcome Board + "Yes" Gate  |  Step 2: Full-Width Aligned Chat
# ---------------------------------------------------------------------------
if not st.session_state.started:
    st.markdown(
        """
        <div class="welcome-board">
            <div class="welcome-tag">Integrated Annual Report 2025–26</div>
            <div class="welcome-title">Get to know <span>Infosys 2026</span></div>
            <div class="welcome-desc">
                Explore financials, revenue trends, business segments, key highlights,
                and live share price history with interactive charts. Ready to dive in?
            </div>
            <div class="welcome-note">For research only · Not investment advice</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("<div style='height: 1.5rem'></div>", unsafe_allow_html=True)
    _, center_col, _ = st.columns([1.2, 1, 1.2])
    with center_col:
        if st.button("Yes, let's start →", use_container_width=True):
            st.session_state.started = True
            st.rerun()
else:
    st.markdown(
        """
        <div class="top-bar">
            <div>
                <div class="top-bar-title">Infosys 2025–26 Research Assistant</div>
                <div class="top-bar-sub">Integrated Annual Report 2025–26 · For research only, not investment advice</div>
            </div>
            <div class="top-bar-pill">● Live Report &amp; Market View</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    for message in st.session_state.messages:
        show(message)

    if question := st.chat_input("Ask anything about Infosys 2025-26 (e.g., revenue trend, INFY.NS 1y price)..."):
        user = {"role": "user", "text": question}
        show(user)

        # send the last few messages so follow-up questions make sense
        contents = [
            types.Content(
                role="user" if m["role"] == "user" else "model",
                parts=[types.Part(text=m["text"])],
            )
            for m in st.session_state.messages[-6:] + [user]
        ]

        try:
            with st.spinner("Researching..."):
                response = with_retry(lambda: client.models.generate_content(
                    model=LLM_MODEL, contents=contents, config=chart_config
                ))
        except Exception as e:
            st.error(f"Request failed: {e}")
            st.stop()

        tools = [
            f"{part.function_call.name}({dict(part.function_call.args or {})})"
            for content in response.automatic_function_calling_history or []
            for part in content.parts or []
            if part.function_call
        ]
        charts = [
            (part.function_call.name, dict(part.function_call.args or {}))
            for content in response.automatic_function_calling_history or []
            for part in content.parts or []
            if part.function_call and part.function_call.name.endswith("_chart")
        ]
        # a price line chart is enough on its own, so drop any extra bar chart
        if any(name == "price_chart" for name, _ in charts):
            charts = [c for c in charts if c[0] == "price_chart"]

        reply = {
            "charts": charts,
            "role": "assistant",
            "text": response.text or "No answer. Try asking more specifically.",
            "tools": tools,
        }
        st.session_state.messages += [user, reply]
        st.rerun()