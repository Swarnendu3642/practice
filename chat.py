import streamlit as st
import requests
import pyttsx3
import speech_recognition as sr
import re

# --- Configuration ---
TOGETHER_API_KEY = " "  # 🔑 Replace with your Together API key
MODEL_NAME = "deepseek-ai/DeepSeek-V3"


# ========== STYLING ==========
st.set_page_config(page_title="ChatGPT Clone", layout="centered", page_icon="🤖")
st.markdown("""
    <style>
    .chat-container {
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        max-width: 90%;
        word-wrap: break-word;
        font-size: 16px;
        line-height: 1.5;
    }
    .user-msg {
        background-color: #DCF8C6;
        text-align: right;
        margin-left: auto;
    }
    .assistant-msg {
        background-color: #F1F0F0;
        text-align: left;
        margin-right: auto;
    }
    .chat-scrollbox {
        max-height: 500px;
        overflow-y: auto;
    }
    </style>
""", unsafe_allow_html=True)

st.title("🤖 ChatGPT Clone")

# ========== SESSION STATE ==========
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ========== FUNCTIONS ==========
def query_together(prompt, history):
    messages = [{"role": "system", "content": "You are a helpful assistant."}]
    messages += history
    messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "temperature": 0.7,
        "max_tokens": 512,
        "top_p": 0.9,
    }

    response = requests.post(
        "https://api.together.xyz/v1/chat/completions",
        headers={"Authorization": f"Bearer {TOGETHER_API_KEY}"},
        json=payload
    )

    if response.status_code == 200:
        return response.json()['choices'][0]['message']['content']
    else:
        return f"⚠️ Error: {response.status_code} - {response.text}"

def listen_voice():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        st.info("🎙️ Listening... Please speak.")
        audio = r.listen(source)
    try:
        return r.recognize_google(audio)
    except sr.UnknownValueError:
        return "Sorry, I couldn't understand that."
    except sr.RequestError:
        return "Could not request results."

def render_markdown(text):
    return re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', re.sub(r'\*(.*?)\*', r'<i>\1</i>', text))

def clean_for_speech(text):
    return re.sub(r'[#*`>~_]', '', text)

# ========== CHAT UI ==========
with st.container():
    st.markdown("### 💬 Chat History")
    st.markdown('<div class="chat-scrollbox">', unsafe_allow_html=True)
    for chat in st.session_state.chat_history:
        msg_html = render_markdown(chat["content"])
        css_class = "user-msg" if chat["role"] == "user" else "assistant-msg"
        st.markdown(f'<div class="chat-container {css_class}">{msg_html}</div>', unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ========== INPUT BAR ==========
col1, col2, col3 = st.columns([6, 1, 1])
with col1:
    user_input = st.text_input("Type your message here", key="input_text")
with col2:
    if st.button("🎤"):
        user_input = listen_voice()
        st.success(f"You said: {user_input}")
with col3:
    if st.button("🧹"):
        st.session_state.chat_history = []
        st.rerun()

# ========== SUBMIT AND RESPONSE ==========
if user_input:
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    with st.spinner("🤖 Thinking..."):
        reply = query_together(user_input, st.session_state.chat_history)
    st.session_state.chat_history.append({"role": "assistant", "content": reply})
    st.rerun()

