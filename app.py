"""Lumi: an AI learning assistant. Run with: streamlit run app.py"""
import streamlit as st
from google import genai
from google.genai import errors, types

import prompts

DEFAULT_MODEL = "gemini-3.8-flash"
MODES = {
    "interview": ("🎓 University Interview", "Answer one question at a time and get feedback on each answer."),
    "language": ("💬 Language Practice", "Chat in English at your level, on a topic you choose."),
    "grammar": ("✍️ Grammar & Clarity", "Fix mistakes in your writing and learn why they happen."),
}
TOPICS = ["Daily life", "Hobbies", "Travel", "School and studies", "Food", "Future plans"]

st.set_page_config(page_title="Lumi", page_icon="✨", layout="wide")

# Small style additions. Main colours live in .streamlit/config.toml
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;800&display=swap');
h1, h2, h3, p, button, textarea, input {font-family: 'Nunito', sans-serif;}
h1, h2, h3, p, label {color: #45316C;}
.stApp {background: #F5F1FF;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 1040px; padding-top: 3.5rem;}
.stButton button[kind="primary"] p, .stFormSubmitButton button p {color: #FFFFFF;}
.hero {text-align: center; margin-bottom: 2rem;}
.hero h1 {font-size: 3.5rem; margin: 0; color: #7957C8;}
.hero h3 {margin: 0 0 .5rem;}
[class*="st-key-card_"] {background: #FFFFFF; border-radius: 20px;
    border-color: #BBA4EE; padding: 1.25rem;
    box-shadow: 0 4px 18px rgba(69,49,108,.10);}
[class*="st-key-card_"] [data-testid="stMarkdownContainer"] > p {min-height: 3.2rem;}
.stButton button, .stFormSubmitButton button {border-radius: 12px;}
</style>""", unsafe_allow_html=True)


# ---------- Gemini API ----------
def read_secret(name, default=None):
    """Read a value from .streamlit/secrets.toml (or the Cloud secrets box)."""
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


@st.cache_resource  # create the client once and reuse it
def get_client(api_key):
    return genai.Client(api_key=api_key)


def ask_gemini(chat):
    """Send the instructions plus the whole history, and return the reply text."""
    history = [
        types.Content(role=m["role"], parts=[types.Part(text=m["text"])])
        for m in chat["messages"]
    ]
    response = get_client(read_secret("GEMINI_API_KEY")).models.generate_content(
        model=read_secret("GEMINI_MODEL", DEFAULT_MODEL),
        contents=history,
        config=types.GenerateContentConfig(system_instruction=chat["system"]),
    )
    if not response.text:
        raise ValueError("Empty reply")
    return response.text


def error_message(error):
    """Turn a technical error into advice the user can act on."""
    code = getattr(error, "code", None) if isinstance(error, errors.APIError) else None
    if code == 429:
        return "Usage limit reached. Wait a little, then try again."
    if code in (400, 401, 403):
        return "Gemini rejected the request. Check your API key in the secrets."
    if code == 404:
        return "Model not found. Set GEMINI_MODEL in the secrets to an available model."
    return "Couldn't get a reply. Check your connection and try again."


# ---------- Session state and navigation ----------
if "page" not in st.session_state:
    st.session_state.page = "home"
    st.session_state.chats = {}  # one separate conversation per mode


def go_to(page):
    st.session_state.page = page


def reset_chat(mode):
    st.session_state.chats.pop(mode, None)


def new_chat(mode, system, first_message=None):
    chat = {"system": system, "messages": [], "label": ""}
    if first_message:  # hidden message that makes the AI speak first
        chat["messages"].append({"role": "user", "text": first_message, "hidden": True})
    st.session_state.chats[mode] = chat
    return chat


def add_user_message(chat, text):
    messages = chat["messages"]
    # If the last request failed, replace the unanswered message
    if messages and messages[-1]["role"] == "user":
        messages.pop()
    messages.append({"role": "user", "text": text})


def show_chat(chat):
    """Show the history, then answer if a user message is waiting."""
    for message in chat["messages"]:
        if not message.get("hidden"):
            role = "user" if message["role"] == "user" else "assistant"
            with st.chat_message(role):
                st.markdown(message["text"])

    if chat["messages"] and chat["messages"][-1]["role"] == "user":
        try:
            with st.spinner("Lumi is thinking..."):
                reply = ask_gemini(chat)
        except Exception as error:  # keeps the app running if the API fails
            st.error(error_message(error))
            st.button("Try again")  # any click reruns the script
        else:
            chat["messages"].append({"role": "model", "text": reply})
            st.rerun()


# ---------- Pages ----------
def home_page():
    st.markdown("""<div class="hero"><h1>✨ Lumi</h1><h3>Learn at your own pace.</h3>
<p>Your AI study partner for admission interviews, English conversation and clearer writing.</p></div>""",
                unsafe_allow_html=True)
    # Three cards side by side; on a phone they stack automatically
    for column, (mode, (title, description)) in zip(st.columns(3), MODES.items()):
        with column, st.container(border=True, key=f"card_{mode}"):
            st.subheader(title)
            st.write(description)
            st.button("Start", key=f"open_{mode}", type="primary",
                      use_container_width=True, on_click=go_to, args=(mode,))


def mode_page(mode):
    left, right = st.columns(2)
    left.button("Back to home", on_click=go_to, args=("home",))
    right.button("Reset conversation", on_click=reset_chat, args=(mode,))
    title, description = MODES[mode]
    st.header(title)
    st.caption(description)

    if not read_secret("GEMINI_API_KEY"):
        st.warning("Add GEMINI_API_KEY to .streamlit/secrets.toml to use Lumi (see README).")
        return

    chat = st.session_state.chats.get(mode)

    if mode == "grammar":
        chat = chat or new_chat(mode, prompts.GRAMMAR)
        show_chat(chat)
        with st.form("writing", clear_on_submit=False):
            text = st.text_area("Your text (or a question about the corrections)",
                                height=180, max_chars=5000)
            submitted = st.form_submit_button("Check my writing", type="primary")
        if submitted and text.strip():
            add_user_message(chat, text.strip())
            st.rerun()
        elif submitted:
            st.info("Write or paste some text first.")
        return

    if chat is None:  # setup screen before the conversation starts
        if mode == "interview":
            field = st.text_input("What do you want to study? (optional)", max_chars=100)
            system, label = prompts.interview(field), field
        else:
            level = st.selectbox("Your English level", ["A1", "A2", "B1", "B2"])
            topic = st.selectbox("Conversation topic", TOPICS)
            system, label = prompts.language(level, topic), f"{level}, {topic}"
        if st.button("Start conversation", type="primary"):
            new_chat(mode, system, "Please start the session.")["label"] = label
            st.rerun()
        return

    if chat["label"]:
        st.caption(f"Session: {chat['label']}. Reset to change it.")
    answer = st.chat_input("Type your answer in English")
    if answer:
        add_user_message(chat, answer)
    show_chat(chat)


if st.session_state.page == "home":
    home_page()
else:
    mode_page(st.session_state.page)
