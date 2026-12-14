<div align="center">

# ✨ Lumi

### Learn at your own pace.

An AI learning assistant for university admission interviews, English practice and clearer writing.

![Python](https://img.shields.io/badge/Python-3.12-7957C8)
![Streamlit](https://img.shields.io/badge/Streamlit-app-BBA4EE)
![Gemini](https://img.shields.io/badge/Google-Gemini%20API-45316C)

**[🚀 Open Lumi](https://lumi-emakhambet.streamlit.app)**

</div>

---

## 📖 About

Lumi helps learners practise on their own, at a comfortable pace: answering interview questions, holding a conversation in English and correcting their writing. It explains what to improve and why.

## 🌟 Features

| Mode | What it does |
|---|---|
| 🎓 **University Interview** | Asks one question at a time, highlights strengths and areas to improve, and suggests an answer structure |
| 💬 **Language Practice** | Levels A1–B2, six topics, gentle correction of important mistakes |
| ✍️ **Grammar & Clarity** | Corrected text, a more natural version and separate explanations |

- 🌍 Interface in Kazakh, Russian and English
- 🌙 Dark theme
- 🔁 Chat history during a session, with a reset button
- 🛟 Backup Gemini models if the main one is unavailable
- 🔐 API key stored in secrets, not in the code

## 📸 Screenshots

### Home page
![Home page](screenshots/home.png)

### University Interview
![University Interview](screenshots/interview.png)

### Language Practice
![Language Practice](screenshots/language.png)

### Grammar & Clarity
![Grammar and Clarity](screenshots/grammar.png)

### Dark theme
![Dark theme](screenshots/dark.png)

## 🧭 How to use

1. Choose a language at the top.
2. Open one of the three modes.
3. Enter your field of study (interview), or choose a level and topic (English practice).
4. Reply in the chat. In Grammar mode, paste your text and press the check button.

## 🛠 Tech stack

- **Python**: application logic
- **Streamlit**: web interface
- **Google Gemini API** (`google-genai`): AI responses
- **GitHub**: version control
- **Streamlit Community Cloud**: deployment

## ⚙️ How it works

```mermaid
flowchart LR
    A[User] --> B[Lumi on Streamlit]
    B -->|mode instructions + chat history| C[Gemini API]
    C -->|reply| B
    B --> A
```

- Each mode has its own system instructions in `prompts.py`, which set the AI's role and rules.
- The whole conversation is sent with every request, so the AI keeps the context.
- The instructions tell the AI never to invent the user's achievements or experiences.
- History is kept in `st.session_state` and disappears when the page is refreshed.

## 📁 Project structure

```
lumi/
├── app.py                    # pages, chat, languages, theme, API requests
├── prompts.py                # AI instructions
├── requirements.txt          # libraries
├── README.md                 # project description
├── screenshots/              # images used in this README
├── .gitignore                # files kept off GitHub
└── .streamlit/
    ├── config.toml           # colours
    └── secrets.toml.example  # template for the API key
```

## 💻 Run locally

You need Python 3.10+, Git and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/emakhambet/lumi.git
cd lumi
python -m pip install -r requirements.txt
```

Create `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-key"
```

Start the app:

```bash
python -m streamlit run app.py
```

## ☁️ Deployment

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. Create an app: repository `emakhambet/lumi`, branch `main`, file `app.py`.
3. In Advanced settings, choose Python 3.12 and add the key to Secrets.
4. Press Deploy.

## 🔐 Security and privacy

The real `secrets.toml` is listed in `.gitignore` and must never be uploaded to GitHub. Do not type passwords or private information into the chat: messages are sent to Google Gemini.

## ⚠️ Limitations

- AI can make mistakes, so check important information.
- The free API key has usage limits.
- Chats are not saved between sessions.

## 🗺 Future plans

- [ ] Summary report after an interview
- [ ] Vocabulary list of new words
- [ ] Chat history download

## 👩‍💻 Author

Built by **Yerkenaz Makhambet** ([@emakhambet](https://github.com/emakhambet)) — an aspiring software developer from Kazakhstan building practical EdTech and AI tools for students.
