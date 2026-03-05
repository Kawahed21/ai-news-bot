"""
AI News Telegram Bot
Fetches the latest AI news and delivers it to your Telegram.

Commands:
  /start      — Welcome + subscribe to daily digests
  /news       — Get the latest AI news right now
  /digest     — Full digest from all sources
  /sources    — List all news sources
  /subscribe  — Subscribe to morning & evening digests
  /unsubscribe— Stop automatic digests
  /help       — Show help
"""

import json
import logging
import os
from pathlib import Path

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from telegram import Update
from telegram.constants import ParseMode
from telegram.ext import Application, CommandHandler, ContextTypes

from news import FEEDS, fetch_all, format_article

# ── Config ────────────────────────────────────────────────────────────────────

BOT_TOKEN = os.environ["BOT_TOKEN"]
TIMEZONE   = os.getenv("TIMEZONE", "Europe/London")  # change to your timezone

DATA_FILE  = Path("data.json")   # persists subscribers + seen article IDs

logging.basicConfig(
    format="%(asctime)s [%(levelname)s] %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)

# ── Persistence ───────────────────────────────────────────────────────────────

def load_data() -> dict:
    if DATA_FILE.exists():
        try:
            return json.loads(DATA_FILE.read_text())
        except Exception:
            pass
    return {"subscribers": [], "seen_ids": []}


def save_data(data: dict):
    # Keep seen_ids bounded to last 2000 entries to avoid unbounded growth
    data["seen_ids"] = data["seen_ids"][-2000:]
    DATA_FILE.write_text(json.dumps(data, indent=2))


# ── Helpers ───────────────────────────────────────────────────────────────────

async def send_news(app: Application, chat_id: int, limit: int = 5):
    data = load_data()
    seen = set(data["seen_ids"])

    articles = fetch_all(seen, per_feed=2)

    if not articles:
        await app.bot.send_message(
            chat_id=chat_id,
            text="No new AI news right now. Check back soon! 🤖",
        )
        return

    articles = articles[:limit]

    # Mark as seen
    data["seen_ids"].extend(a["id"] for a in articles)
    save_data(data)

    header = f"🤖 *AI News Update* — {len(articles)} fresh articles\n\n"
    await app.bot.send_message(
        chat_id=chat_id,
        text=header,
        parse_mode=ParseMode.MARKDOWN_V2,
    )

    for article in articles:
        try:
            await app.bot.send_message(
                chat_id=chat_id,
                text=format_article(article),
                parse_mode=ParseMode.MARKDOWN_V2,
                disable_web_page_preview=False,
            )
        except Exception as e:
            log.warning(f"Failed to send article: {e}")


# ── Command Handlers ──────────────────────────────────────────────────────────

async def cmd_start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    uid = update.effective_chat.id

    if uid not in data["subscribers"]:
        data["subscribers"].append(uid)
        save_data(data)

    await update.message.reply_text(
        "👋 *Welcome to AI News Bot!*\n\n"
        "I'll keep you up to date with the latest in AI — models, research, tools, and industry news.\n\n"
        "📬 You're now subscribed to *morning (8 AM) and evening (6 PM)* digests\\.\n\n"
        "Commands:\n"
        "/news — Get latest news now\n"
        "/digest — Full digest from all sources\n"
        "/sources — List my news sources\n"
        "/unsubscribe — Stop automatic digests\n"
        "/help — Show all commands",
        parse_mode=ParseMode.MARKDOWN_V2,
    )


async def cmd_news(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Fetching latest AI news…")
    await send_news(ctx.application, update.effective_chat.id, limit=5)


async def cmd_digest(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Fetching full AI digest…")
    await send_news(ctx.application, update.effective_chat.id, limit=10)


async def cmd_sources(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    lines = "\n".join(f"• {name}" for name in FEEDS)
    await update.message.reply_text(
        f"📡 *My news sources:*\n\n{lines}",
        parse_mode=ParseMode.MARKDOWN_V2,
    )


async def cmd_subscribe(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    uid = update.effective_chat.id
    if uid not in data["subscribers"]:
        data["subscribers"].append(uid)
        save_data(data)
        await update.message.reply_text("✅ Subscribed! You'll get digests at 8 AM and 6 PM.")
    else:
        await update.message.reply_text("You're already subscribed. 👍")


async def cmd_unsubscribe(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    data = load_data()
    uid = update.effective_chat.id
    if uid in data["subscribers"]:
        data["subscribers"].remove(uid)
        save_data(data)
        await update.message.reply_text("👋 Unsubscribed. Use /subscribe to turn digests back on.")
    else:
        await update.message.reply_text("You're not subscribed.")


async def cmd_help(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 *AI News Bot — Commands*\n\n"
        "/news — Latest AI news \\(5 articles\\)\n"
        "/digest — Full digest \\(10 articles\\)\n"
        "/sources — List all news sources\n"
        "/subscribe — Get morning \\+ evening digests\n"
        "/unsubscribe — Stop auto\\-digests\n"
        "/help — Show this message",
        parse_mode=ParseMode.MARKDOWN_V2,
    )


# ── Scheduled Jobs ────────────────────────────────────────────────────────────

async def scheduled_digest(app: Application):
    data = load_data()
    if not data["subscribers"]:
        return
    log.info(f"Sending scheduled digest to {len(data['subscribers'])} subscribers")
    for chat_id in data["subscribers"]:
        try:
            await send_news(app, chat_id, limit=5)
        except Exception as e:
            log.warning(f"Failed to send digest to {chat_id}: {e}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    # Register commands
    app.add_handler(CommandHandler("start",       cmd_start))
    app.add_handler(CommandHandler("news",        cmd_news))
    app.add_handler(CommandHandler("digest",      cmd_digest))
    app.add_handler(CommandHandler("sources",     cmd_sources))
    app.add_handler(CommandHandler("subscribe",   cmd_subscribe))
    app.add_handler(CommandHandler("unsubscribe", cmd_unsubscribe))
    app.add_handler(CommandHandler("help",        cmd_help))

    # Scheduler — morning 8 AM + evening 6 PM
    scheduler = AsyncIOScheduler(timezone=TIMEZONE)
    scheduler.add_job(
        scheduled_digest,
        CronTrigger(hour=8, minute=0, timezone=TIMEZONE),
        args=[app],
        id="morning_digest",
    )
    scheduler.add_job(
        scheduled_digest,
        CronTrigger(hour=18, minute=0, timezone=TIMEZONE),
        args=[app],
        id="evening_digest",
    )
    scheduler.start()
    log.info(f"Scheduler started — digests at 08:00 and 18:00 ({TIMEZONE})")

    log.info("Bot polling started…")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
