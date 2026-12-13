# ✨ Lumi: учись в своём темпе

ИИ-помощник: тренировка интервью в университет, разговорный английский и проверка текста.

## Как сделать сайт (всё в браузере, без установки программ)

GitHub только **хранит** код. Сайт из него делает **Streamlit Community Cloud**.

### 1. Получи ключ Gemini
Открой https://aistudio.google.com/apikey, нажми создать ключ и скопируй его. **Не вставляй ключ в файлы на GitHub.**

### 2. Загрузи файлы на GitHub
1. Распакуй `lumi.zip`.
2. На github.com: **New repository** → название `lumi` → **Create**.
3. Нажми **uploading an existing file**, перетащи всё *содержимое* папки `lumi` и нажми **Commit changes**.
4. Проверь, что есть файл `.streamlit/config.toml` (это цвета). Папки с точкой иногда не видны и не загружаются. Тогда: **Add file → Create new file**, имя `.streamlit/config.toml`, содержимое:
```toml
[theme]
base = "light"
primaryColor = "#7957C8"
backgroundColor = "#F5F1FF"
secondaryBackgroundColor = "#FFFFFF"
textColor = "#45316C"
```

### 3. Запусти сайт
1. Зайди на https://share.streamlit.io через GitHub.
2. Создай приложение: репозиторий `lumi`, ветка `main`, файл `app.py`.
3. В **Advanced settings** выбери Python 3.12 и в поле **Secrets** вставь:
```toml
GEMINI_API_KEY = "твой-ключ"
```
4. Нажми **Deploy**. Ты получишь ссылку на сайт.

## Что делает каждый файл
| Файл | Зачем |
|---|---|
| `app.py` | Страницы, чат, история и запрос к Gemini |
| `prompts.py` | Инструкции для ИИ в каждом режиме |
| `requirements.txt` | Список библиотек |
| `.streamlit/config.toml` | Цвета сайта |
| `.streamlit/secrets.toml.example` | Пример, куда писать ключ |
| `.gitignore` | Не даёт Git отправить настоящий ключ |

## Как работает подключение к ИИ
Ты пишешь сообщение → `ask_gemini` отправляет в Gemini инструкцию режима и всю переписку → ответ появляется в чате. История хранится в `st.session_state` и пропадает после обновления страницы.

## Режимы
- **University Interview:** ИИ задаёт по одному вопросу и разбирает ответы.
- **Language Practice:** выбираешь уровень (A1–B2) и тему, ИИ общается и мягко исправляет.
- **Grammar & Clarity:** вставляешь текст и получаешь исправления с объяснениями.

## Запуск на своём компьютере (не обязательно)
1. Скопируй `.streamlit/secrets.toml.example` в `.streamlit/secrets.toml` и впиши ключ.
2. Выполни в папке проекта:
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Если что-то не так
- **Просит добавить GEMINI_API_KEY:** открой настройки приложения → Secrets.
- **Gemini rejected the request:** проверь ключ.
- **Usage limit reached:** подожди и попробуй снова.
- **Model not found:** добавь в Secrets строку `GEMINI_MODEL = "название доступной модели"`.

Ссылкой делись осторожно: все посетители тратят твой лимит запросов.
