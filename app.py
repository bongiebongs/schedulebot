import os
import logging
from datetime import timedelta

from fastapi import FastAPI, Request, Header, HTTPException
from telegram import Update, Bot
from telegram.ext import Application, CommandHandler, MessageHandler, PollAnswerHandler, ContextTypes, filters

import db
from config import CLASSES
from schedule_utils import (
    current_week_start,
    classes_on_day,
    week_start_for,
    find_day_and_date_in_text,
)

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
OWNER_CHAT_ID = int(os.environ["OWNER_CHAT_ID"])
WEBHOOK_URL = os.environ["WEBHOOK_URL"]          # e.g. https://your-service.onrender.com (no trailing slash)
WEBHOOK_SECRET = os.environ["WEBHOOK_SECRET"]     # any random string you make up
TRIGGER_SECRET = os.environ["TRIGGER_SECRET"]     # any random string you make up (can be the same one)

application = Application.builder().token(BOT_TOKEN).build()


def owner_only(func):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if update.effective_chat is None or update.effective_chat.id != OWNER_CHAT_ID:
            return
        return await func(update, context)
    return wrapper


@owner_only
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hi! I track your weekly class schedule.\n\n"
        "/schedule — see this week's confirmed classes\n"
        "Or just ask me things like \"can I go out with friends on Wednesday?\""
    )


@owner_only
async def schedule_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    week_start = current_week_start()
    attendance = db.get_attendance_for_week(week_start)

    if not attendance:
        await update.message.reply_text(
            "No confirmed classes on file for this week yet — did you answer this week's poll?"
        )
        return

    lines = [f"Confirmed classes for week of {week_start.isoformat()}:"]
    any_attending = False
    for subject in dict.fromkeys(c["subject"] for c in CLASSES):
        subject_lines = [
            f'  • {c["name"]} — {c["day"]} {c["time"]}'
            for c in CLASSES if c["subject"] == subject and attendance.get(c["id"])
        ]
        if subject_lines:
            lines.append(f"{subject}:")
            lines.extend(subject_lines)
            any_attending = True
    if not any_attending:
        lines.append("(none — you're free all week)")

    await update.message.reply_text("\n".join(lines))


async def poll_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = update.poll_answer
    if answer.user.id != OWNER_CHAT_ID:
        return

    poll = db.get_poll(answer.poll_id)
    if not poll:
        log.warning(f"Got answer for unknown poll {answer.poll_id}")
        return

    week_start = poll["week_start"]
    class_ids = poll["options"]
    selected_indices = set(answer.option_ids)

    for idx, class_id in enumerate(class_ids):
        db.set_attendance(week_start, class_id, idx in selected_indices)

    log.info(f"Recorded attendance for week {week_start}: {selected_indices}")


@owner_only
async def handle_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    day_name, target_date = find_day_and_date_in_text(text)

    if not day_name:
        await update.message.reply_text(
            "I can check for clashes if you mention a day — e.g. \"can I go out on Thursday?\""
        )
        return

    day_classes = classes_on_day(day_name)
    if not day_classes:
        await update.message.reply_text(f"You have no classes on {day_name}s — go for it!")
        return

    relevant_week_start = week_start_for(target_date)
    attendance = db.get_attendance_for_week(relevant_week_start)

    if not attendance:
        names = ", ".join(c["name"] for c in day_classes)
        await update.message.reply_text(
            f"You haven't confirmed classes for that week yet, but on {day_name}s you sometimes have: "
            f"{names}. Worth double-checking once that week's poll is answered."
        )
        return

    clashing = [c for c in day_classes if attendance.get(c["id"])]
    if clashing:
        names = ", ".join(f'{c["name"]} at {c["time"]}' for c in clashing)
        await update.message.reply_text(
            f"That clashes — you're confirmed for {names} on {day_name} ({target_date.isoformat()})."
        )
    else:
        await update.message.reply_text(
            f"You're free on {day_name} ({target_date.isoformat()}) — no confirmed classes that day."
        )


application.add_handler(CommandHandler("start", start))
application.add_handler(CommandHandler("schedule", schedule_cmd))
application.add_handler(PollAnswerHandler(poll_answer))
application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_question))


async def send_weekly_poll():
    """Sends one multi-select poll per subject for next week's classes, and records each in the DB."""
    upcoming_week_start = current_week_start() + timedelta(days=7)

    subjects = list(dict.fromkeys(c["subject"] for c in CLASSES))  # preserves order, dedups

    for subject in subjects:
        subject_classes = [c for c in CLASSES if c["subject"] == subject]
        options = [f'{c["name"]} ({c["day"]} {c["time"]})' for c in subject_classes]
        class_ids_in_order = [c["id"] for c in subject_classes]

        message = await application.bot.send_poll(
            chat_id=OWNER_CHAT_ID,
            question=f"{subject}: which classes are you attending the week of {upcoming_week_start.isoformat()}?",
            options=options,
            is_anonymous=False,
            allows_multiple_answers=True,
        )

        db.save_poll(message.poll.id, upcoming_week_start, class_ids_in_order)
        log.info(f"Sent {subject} poll {message.poll.id} for week {upcoming_week_start}")


# --- FastAPI app -----------------------------------------------------------

app = FastAPI()


@app.on_event("startup")
async def on_startup():
    db.init_db()
    await application.initialize()
    await application.bot.set_webhook(
        url=f"{WEBHOOK_URL}/webhook",
        secret_token=WEBHOOK_SECRET,
    )
    log.info("Webhook registered, bot ready.")


@app.on_event("shutdown")
async def on_shutdown():
    await application.shutdown()


@app.get("/")
async def health():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request, x_telegram_bot_api_secret_token: str | None = Header(None)):
    if x_telegram_bot_api_secret_token != WEBHOOK_SECRET:
        raise HTTPException(status_code=403, detail="bad secret token")

    data = await request.json()
    update = Update.de_json(data, application.bot)
    await application.process_update(update)
    return {"ok": True}


@app.post("/trigger-weekly-poll")
@app.get("/trigger-weekly-poll")
async def trigger_weekly_poll(token: str = ""):
    if token != TRIGGER_SECRET:
        raise HTTPException(status_code=403, detail="bad token")
    await send_weekly_poll()
    return {"ok": True}
