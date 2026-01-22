import streamlit as st
from market_bot import MarketBot
from datetime import datetime
import time


st.set_page_config(
    page_title="Market Intelligence Bot",
    page_icon="📈",
    layout="centered"
)


with st.sidebar:
    st.title("⚙️ Controls")

    auto_refresh = st.toggle("Auto refresh data", value=False)
    refresh_interval = st.slider(
        "Refresh interval (minutes)",
        min_value=1,
        max_value=15,
        value=5,
        disabled=not auto_refresh
    )

   


st.title("📈 Market Intelligence Bot")
st.caption(
    "Ask questions about NSE & BSE stocks. "
    "Answers are generated from live data stored in PostgreSQL."
)


if "bot" not in st.session_state:
    st.session_state.bot = MarketBot()

if "messages" not in st.session_state:
    st.session_state.messages = []

if "last_refresh" not in st.session_state:
    st.session_state.last_refresh = datetime.now()


if auto_refresh:
    elapsed = (datetime.now() - st.session_state.last_refresh).seconds
    if elapsed > refresh_interval * 60:
        st.session_state.last_refresh = datetime.now()
        st.rerun()


col1, col2 = st.columns(2)
with col1:
    st.success("🟢 Bot status: Online")
with col2:
    st.info(
        f"🕒 Data last refreshed at "
        f"{st.session_state.last_refresh.strftime('%H:%M:%S')}"
    )

st.markdown("---")


for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


user_input = st.chat_input("Ask about stocks, indices, prices...")

if user_input:
    # User message
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )
    with st.chat_message("user"):
        st.markdown(user_input)

    # Bot response
    with st.chat_message("assistant"):
        with st.spinner("Fetching answer from database..."):
            response = st.session_state.bot.answer(user_input)
            time.sleep(0.3)

        st.markdown(response)

    st.session_state.messages.append(
        {"role": "assistant", "content": response}
    )


st.markdown("---")
st.caption(
    "📊 Powered by PostgreSQL | "
    "Data fetched from NSE & BSE | "
    "Demo-ready market assistant"
)
