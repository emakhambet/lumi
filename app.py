"""Lumi: an AI learning assistant. Run with: streamlit run app.py"""
import streamlit as st
from google import genai
from google.genai import errors, types

import prompts

DEFAULT_MODEL = "gemini-3.8-flash"
LANGS = {"kk": "Қазақша", "ru": "Русский", "en": "English"}
MODE_IDS = ["interview", "language", "grammar"]
TOPICS = ["Daily life", "Hobbies", "Travel", "School and studies", "Food", "Future plans"]

# All interface texts in three languages
T = {
    "en": {
        "tagline": "Learn at your own pace.",
        "about": "Your AI study partner for admission interviews, English conversation and clearer writing.",
        "modes": [("🎓 University Interview", "Answer one question at a time and get feedback on each answer."),
                  ("💬 Language Practice", "Chat in English at your level, on a topic you choose."),
                  ("✍️ Grammar & Clarity", "Fix mistakes in your writing and learn why they happen.")],
        "topics": TOPICS,
        "open": "Start", "back": "Back to home", "reset": "Reset conversation",
        "field": "What do you want to study? (optional)", "level": "Your English level",
        "topic": "Conversation topic", "start": "Start conversation", "answer": "Type your answer",
        "text": "Your text (or a question about the corrections)", "check": "Check my writing",
        "empty": "Write or paste some text first.", "wait": "Lumi is thinking...", "retry": "Try again",
        "nokey": "Add GEMINI_API_KEY to the secrets to use Lumi.",
        "e429": "Usage limit reached. Wait a little, then try again.",
        "ekey": "Gemini rejected the request. Check your API key.",
        "e404": "Model not found. Check GEMINI_MODEL in the secrets.",
        "eother": "Couldn't get a reply. Try again.",
    },
    "ru": {
        "tagline": "Учись в своём темпе.",
        "about": "ИИ-помощник для интервью в университет, разговорного английского и грамотного письма.",
        "modes": [("🎓 Интервью в университет", "Отвечай на вопросы по одному и получай разбор каждого ответа."),
                  ("💬 Практика английского", "Общайся на английском на своём уровне и на выбранную тему."),
                  ("✍️ Грамматика и ясность", "Исправляй ошибки в тексте и узнавай, почему они возникают.")],
        "topics": ["Повседневная жизнь", "Хобби", "Путешествия", "Учёба", "Еда", "Планы на будущее"],
        "open": "Начать", "back": "На главную", "reset": "Начать заново",
        "field": "Что хочешь изучать? (необязательно)", "level": "Твой уровень английского",
        "topic": "Тема разговора", "start": "Начать разговор", "answer": "Напиши ответ",
        "text": "Твой текст (или вопрос об исправлениях)", "check": "Проверить текст",
        "empty": "Сначала напиши или вставь текст.", "wait": "Lumi думает...", "retry": "Попробовать снова",
        "nokey": "Добавь GEMINI_API_KEY в Secrets, чтобы Lumi заработала.",
        "e429": "Лимит запросов закончился. Подожди немного и попробуй снова.",
        "ekey": "Gemini отклонил запрос. Проверь свой API-ключ.",
        "e404": "Модель не найдена. Проверь GEMINI_MODEL в Secrets.",
        "eother": "Не получилось получить ответ. Попробуй снова.",
    },
    "kk": {
        "tagline": "Өз қарқыныңмен үйрен.",
        "about": "Университет сұхбатына, ағылшынша сөйлесуге және сауатты жазуға көмектесетін ЖИ-көмекші.",
        "modes": [("🎓 Университет сұхбаты", "Сұрақтарға бір-бірлеп жауап беріп, әр жауабыңа пікір ал."),
                  ("💬 Ағылшын тілі практикасы", "Өз деңгейіңде, таңдаған тақырыбыңда ағылшынша сөйлес."),
                  ("✍️ Грамматика және анықтық", "Мәтіндегі қателерді түзетіп, себебін біл.")],
        "topics": ["Күнделікті өмір", "Хобби", "Саяхат", "Оқу", "Тағам", "Болашақ жоспарлар"],
        "open": "Бастау", "back": "Басты бетке", "reset": "Қайта бастау",
        "field": "Қандай мамандықты оқығың келеді? (міндетті емес)", "level": "Ағылшын тілі деңгейің",
        "topic": "Әңгіме тақырыбы", "start": "Әңгімені бастау", "answer": "Жауабыңды жаз",
        "text": "Мәтінің (немесе түзетулер туралы сұрақ)", "check": "Мәтінді тексеру",
        "empty": "Алдымен мәтін жаз немесе қой.", "wait": "Lumi ойланып жатыр...", "retry": "Қайталап көру",
        "nokey": "Lumi жұмыс істеуі үшін Secrets бөліміне GEMINI_API_KEY қос.",
        "e429": "Сұраныс лимиті бітті. Біраз күтіп, қайталап көр.",
        "ekey": "Gemini сұранысты қабылдамады. API кілтіңді тексер.",
        "e404": "Модель табылмады. Secrets ішіндегі GEMINI_MODEL мәнін тексер.",
        "eother": "Жауап алу мүмкін болмады. Қайталап көр.",
    },
}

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


# Extra colours used when the dark theme is switched on
DARK_CSS = """<style>
.stApp, [data-testid="stBottom"] > div {background: #1E1830;}
h1, h2, h3, p, label, li, .stApp {color: #EDE7FF;}
.hero h1 {color: #BBA4EE;}
[class*="st-key-card_"], [data-testid="stChatMessage"] {background: #2A2242;}
.stButton button[kind="secondary"] {background: #2A2242; border-color: #7957C8;}
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="textarea"],
[data-baseweb="select"] > div, [data-testid="stChatInput"] > div,
[data-baseweb="popover"] ul {background: #2A2242 !important;}
input, textarea, [data-baseweb="select"] div, [data-baseweb="popover"] li {
    color: #EDE7FF !important; -webkit-text-fill-color: #EDE7FF;}
input::placeholder, textarea::placeholder {-webkit-text-fill-color: #A99BD0;}
header button, header a, header svg {color: #EDE7FF;}
</style>"""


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
    client = get_client(read_secret("GEMINI_API_KEY"))
    config = types.GenerateContentConfig(
        system_instruction=prompts.build(chat, LANGS[st.session_state.lang]))
    # If one model is busy or unavailable, try the next one
    models = list(dict.fromkeys([read_secret("GEMINI_MODEL", DEFAULT_MODEL),
                                 "gemini-3.5-flash-lite", DEFAULT_MODEL]))
    for model in models:
        try:
            response = client.models.generate_content(
                model=model, contents=history, config=config)
            if not response.text:
                raise ValueError("Empty reply")
            return response.text
        except errors.APIError as error:
            if error.code not in (404, 429, 500, 503, 504) or model == models[-1]:
                raise


def error_key(error):
    """Pick the message that matches the technical error."""
    code = getattr(error, "code", None) if isinstance(error, errors.APIError) else None
    if code == 429:
        return "e429"
    if code in (400, 401, 403):
        return "ekey"
    return "e404" if code == 404 else "eother"


# ---------- Session state and navigation ----------
if "page" not in st.session_state:
    st.session_state.lang = "ru"
    st.session_state.page = "home"
    st.session_state.chats = {}  # one separate conversation per mode


def go_to(page):
    st.session_state.page = page


def reset_chat(mode):
    st.session_state.chats.pop(mode, None)


def new_chat(mode, first_message=None, **settings):
    chat = {"mode": mode, "messages": [], "label": "", **settings}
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
            with st.spinner(t["wait"]):
                reply = ask_gemini(chat)
        except Exception as error:  # keeps the app running if the API fails
            st.error(t[error_key(error)])
            st.caption(f"{type(error).__name__}: {getattr(error, 'code', '')}")
            st.button(t["retry"])  # any click reruns the script
        else:
            chat["messages"].append({"role": "model", "text": reply})
            st.rerun()


# ---------- Pages ----------
def home_page():
    st.markdown(f"""<div class="hero"><h1>✨ Lumi</h1><h3>{t["tagline"]}</h3>
<p>{t["about"]}</p></div>""", unsafe_allow_html=True)
    # Three cards side by side; on a phone they stack automatically
    for column, mode, (title, description) in zip(st.columns(3), MODE_IDS, t["modes"]):
        with column, st.container(border=True, key=f"card_{mode}"):
            st.subheader(title)
            st.write(description)
            st.button(t["open"], key=f"open_{mode}", type="primary",
                      use_container_width=True, on_click=go_to, args=(mode,))


def mode_page(mode):
    left, right = st.columns(2)
    left.button(t["back"], key="back", on_click=go_to, args=("home",))
    right.button(t["reset"], key="reset", on_click=reset_chat, args=(mode,))
    title, description = t["modes"][MODE_IDS.index(mode)]
    st.header(title)
    st.caption(description)

    if not read_secret("GEMINI_API_KEY"):
        st.warning(t["nokey"])
        return

    chat = st.session_state.chats.get(mode)

    if mode == "grammar":
        chat = chat or new_chat(mode)
        show_chat(chat)
        with st.form("writing"):
            text = st.text_area(t["text"], height=180, max_chars=5000, key="writing_text")
            submitted = st.form_submit_button(t["check"], type="primary")
        if submitted and text.strip():
            add_user_message(chat, text.strip())
            st.rerun()
        elif submitted:
            st.info(t["empty"])
        return

    if chat is None:  # setup screen before the conversation starts
        if mode == "interview":
            field = st.text_input(t["field"], max_chars=100, key="field")
            settings, label = {"field": field}, field
        else:
            level = st.selectbox(t["level"], ["A1", "A2", "B1", "B2"], key="level")
            index = st.selectbox(t["topic"], range(len(TOPICS)),
                                 format_func=lambda i: t["topics"][i], key="topic")
            settings, label = {"level": level, "topic": TOPICS[index]}, level
        if st.button(t["start"], key="start", type="primary"):
            new_chat(mode, "Please start the session.", label=label, **settings)
            st.rerun()
        return

    if chat["label"]:
        st.caption(chat["label"])
    answer = st.chat_input(t["answer"])
    if answer:
        add_user_message(chat, answer)
    show_chat(chat)


# Language switcher at the top of every page
st.radio("Language", list(LANGS), format_func=LANGS.get, horizontal=True,
         key="lang", label_visibility="collapsed")
t = T[st.session_state.lang]

# Dark theme switch
if st.toggle("🌙", key="dark"):
    st.markdown(DARK_CSS, unsafe_allow_html=True)

if st.session_state.page == "home":
    home_page()
else:
    mode_page(st.session_state.page)
