import streamlit as st
import requests
from datetime import datetime

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Enterprise AI Support Agent",
    page_icon="🤖",
    layout="centered"
)

# -------------------------
# Custom CSS
# -------------------------
st.markdown("""
<style>
.chat-user {
    background-color: #DCF8C6;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 8px;
}
.chat-ai {
    background-color: #F1F0F0;
    padding: 10px;
    border-radius: 10px;
    margin-bottom: 8px;
}
.small {
    color: gray;
    font-size: 12px;
}
</style>
""", unsafe_allow_html=True)

# -------------------------
# Session State
# -------------------------
if "token" not in st.session_state:
    st.session_state.token = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# -------------------------
# Sidebar Auth
# -------------------------
with st.sidebar:
    st.title("🔐 Account")

    if not st.session_state.token:
        mode = st.radio("Mode", ["Login", "Register"])

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button(mode):
            if mode == "Login":
                res = requests.post(
                    f"{BACKEND_URL}/login",
                    data={"username": email, "password": password}
                )
                if res.status_code == 200:
                    st.session_state.token = res.json()["access_token"]
                    st.success("Logged in!")
                    st.rerun()
                else:
                    st.error("Invalid credentials")

            else:
                res = requests.post(
                    f"{BACKEND_URL}/register",
                    params={"email": email, "password": password}
                )
                if res.status_code == 200:
                    st.success("Registered! Now login.")
                else:
                    st.error("User already exists")

    else:
        st.success("Authenticated")
        if st.button("Logout"):
            st.session_state.token = None
            st.session_state.messages = []
            st.rerun()

# -------------------------
# Main UI
# -------------------------
st.title("🤖 Enterprise AI Support Agent")
st.caption("Agentic RAG Customer Support System")

if not st.session_state.token:
    st.info("Please login from sidebar to start chatting.")
    st.stop()

# Display chat history
for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(f"<div class='chat-user'><b>You:</b> {msg['content']}</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='chat-ai'><b>AI:</b> {msg['content']}</div>", unsafe_allow_html=True)

# Input box
question = st.chat_input("Ask your support question...")

if question:
    st.session_state.messages.append({"role": "user", "content": question})

    headers = {
        "Authorization": f"Bearer {st.session_state.token}"
    }

    with st.spinner("AI is thinking..."):
        res = requests.post(
            f"{BACKEND_URL}/chat",
            params={"question": question},
            headers=headers
        )

    if res.status_code == 200:
        answer = res.json()["answer"]
    else:
        answer = "Session expired. Please login again."

    st.session_state.messages.append({"role": "ai", "content": answer})
    st.rerun()

st.markdown(
    "<p class='small'>Powered by FastAPI + LangGraph + RAG + HuggingFace</p>",
    unsafe_allow_html=True
)
