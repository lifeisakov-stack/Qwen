"""Telegram-бот техподдержки Audiotele. Отвечает только по базе знаний kb/.

Режимы:
- без ANTHROPIC_API_KEY — поиск по ключевым словам (бесплатно);
- с ANTHROPIC_API_KEY — Claude понимает вопрос своими словами, но отвечает строго по базе.
"""
import csv
import logging
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

import kb_search

load_dotenv()
TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
ALLOWED = {int(x) for x in os.getenv("ALLOWED_USERS", "").replace(" ", "").split(",") if x}
API_KEY = os.getenv("ANTHROPIC_API_KEY")
MODEL = os.getenv("CLAUDE_MODEL", "claude-haiku-5-5")
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("bot")

NOT_FOUND = ("К сожалению, в базе знаний нет ответа на этот вопрос.\n\n" + kb_search.ESCALATION)

_kb = {"mtime": 0, "articles": []}


def articles():
    """Перечитывает базу, если файлы в kb/ изменились — перезапуск не нужен."""
    mtime = max((p.stat().st_mtime for p in kb_search.KB_DIR.glob("*.md")), default=0)
    if mtime != _kb["mtime"]:
        _kb["articles"] = kb_search.load_kb()
        _kb["mtime"] = mtime
        log.info("База загружена: %d статей", len(_kb["articles"]))
    return _kb["articles"]


def log_question(user, question, article_id):
    path = LOG_DIR / ("unanswered.csv" if article_id is None else "answered.csv")
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["время", "user_id", "имя", "вопрос", "статья"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), user.id, user.full_name, question, article_id or ""])


# ---------- ответ через Claude (если задан ключ) ----------
_client = None
if API_KEY:
    import anthropic
    _client = anthropic.Anthropic(api_key=API_KEY)

SYSTEM = """Ты — бот техподдержки колл-центра Audiotele. Отвечай ТОЛЬКО по базе знаний ниже.
Правила:
- Найди статью, которая подходит к вопросу, и перескажи её шаги по-русски, коротко и вежливо.
- Ничего не добавляй от себя: никаких шагов, сайтов и советов, которых нет в статье.
- Не упоминай Админ24 и заявки.
- В конце всегда: «Если не помогло — сообщите о проблеме старшему или дежурному оператору.» (если в статье сказано иначе — как в статье).
- Если подходящей статьи нет, ответь ровно одним словом: NOT_FOUND
- Первой строкой ответа напиши id статьи в квадратных скобках, например [KB-0201].

База знаний:
{kb}"""


def ask_claude(question, arts):
    msg = _client.messages.create(
        model=MODEL, max_tokens=800,
        system=SYSTEM.format(kb=kb_search.kb_as_text(arts)),
        messages=[{"role": "user", "content": question}],
    )
    text = msg.content[0].text.strip()
    if "NOT_FOUND" in text:
        return None, None
    art_id = None
    if text.startswith("[KB-"):
        art_id, _, text = text.partition("]")
        art_id, text = art_id[1:], text.strip()
    return art_id or "LLM", text.replace("**", "*")


# ---------- обработчики ----------
def allowed(update: Update) -> bool:
    return not ALLOWED or update.effective_user.id in ALLOWED


async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        await update.message.reply_text(f"Нет доступа. Ваш ID: {update.effective_user.id} — передайте его администратору бота.")
        return
    await update.message.reply_text(
        "Здравствуйте! Я бот техподдержки Audiotele.\n\n"
        "Опишите проблему своими словами, например:\n"
        "• не работает микрофон\n• нет звука в наушниках\n\n"
        "/list — список всех инструкций")


async def myid(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Ваш Telegram ID: {update.effective_user.id}")


async def list_cmd(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return
    lines, section = [], None
    for a in articles():
        if a.section != section:
            section = a.section
            lines.append(f"\n*{section}*")
        lines.append(f"• {a.title}")
    await update.message.reply_text("\n".join(lines).strip() or "База пока пуста.", parse_mode=ParseMode.MARKDOWN)


async def on_text(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        await update.message.reply_text(f"Нет доступа. Ваш ID: {update.effective_user.id}")
        return
    question = update.message.text.strip()
    arts = articles()
    answer, art_id = None, None

    if _client:
        try:
            art_id, answer = ask_claude(question, arts)
        except Exception as e:  # если API недоступен — работаем без него
            log.warning("Claude API: %s — переключаюсь на поиск по словам", e)
            art_id = None
    if answer is None and (not _client or art_id is None):
        art, _ = kb_search.search(question, arts)
        if art:
            art_id, answer = art.id, art.text()

    log_question(update.effective_user, question, art_id)
    if not answer:
        await update.message.reply_text(NOT_FOUND)
        return
    try:
        await update.message.reply_text(answer, parse_mode=ParseMode.MARKDOWN, disable_web_page_preview=True)
    except Exception:
        await update.message.reply_text(answer.replace("*", ""), disable_web_page_preview=True)


def main():
    articles()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler(["start", "help"], start))
    app.add_handler(CommandHandler("myid", myid))
    app.add_handler(CommandHandler("list", list_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    log.info("Бот запущен (%s)", "Claude + база" if _client else "поиск по словам")
    app.run_polling()


if __name__ == "__main__":
    main()
