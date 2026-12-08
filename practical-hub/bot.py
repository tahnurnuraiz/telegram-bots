"""
Practical Hub - By TahNur Nuraiz — Telegram bot
Python + python-telegram-bot (async, v21+)

Ekta academic service bot — restaurant bot na. Customer Telegram er vitorei
practical khata / assignment / lab report er request pathate parbe.

Run:
    pip install -r requirements.txt
    # set env vars (see .env.example / README.md) — never put the token in code
    export TELEGRAM_BOT_TOKEN="..."
    export ADMIN_CHAT_ID="..."
    python bot.py

Price: kono fixed price list nai. Prottek kaj er price subject / page /
deadline dekhe owner confirm korben — bot e kono ৳ amount lekha nei.
The bot never logs the token.
"""
import json
import logging
import os
import random
import string
from datetime import datetime

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, WebAppInfo
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ---------------------------------------------------------------------------
# Config — all secrets come from environment variables only.
# ---------------------------------------------------------------------------
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
ADMIN_CHAT_ID = os.environ.get("ADMIN_CHAT_ID", "").strip()
# Display fallback only. The Bot API cannot message a user by @username
# alone — it needs a numeric chat id, which the owner gets with /myid.
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "TahNur_Nuraiz").strip()

try:
    OWNER_CHAT_ID = int(ADMIN_CHAT_ID) if ADMIN_CHAT_ID else None
except ValueError:
    OWNER_CHAT_ID = None


def is_owner(user) -> bool:
    """Only the owner (Nurullah) can use owner-only commands like /myid."""
    if user is None:
        return False
    if OWNER_CHAT_ID is not None and user.id == OWNER_CHAT_ID:
        return True
    if user.username and user.username.lower() == ADMIN_USERNAME.lower():
        return True
    return False


# Mini App URL — public HTTPS page opened inside Telegram.
# Ekhono kono live URL nai: MINI_APP_URL env var set na korle Mini App
# button ta dekhano hobe na. mini_app.html host kore (README section 5)
# URL ta env var e bosalei button ta chalu hobe.
MINI_APP_URL = os.environ.get("MINI_APP_URL", "").strip()

PAGE = {
    "name": "Practical Hub - By TahNur Nuraiz",
    "short": "Practical Hub",
    "bio": (
        "Struggling with your assignments or practical work? "
        "Send us your instructions and references — our experts will "
        "professionally handle every task to ensure your academic success! "
        "Insha Allah."
    ),
    "facebook": "https://www.facebook.com/Tahnurnuraiz.practicalhub",
    "page_id": "133423113522569",
    "username": "Tahnurnuraiz.practicalhub",
    # Owner er porichito number — ei page er jonno confirm kora hoyni.
    # README er TODO list dekho. Confirm na howa porjonto "to-confirm" hisebe dekhano hoy.
    "whatsapp": "8801989999898",
    "whatsapp_confirmed": False,
}

# Services — page er 2 ta post ar bio theke neya. Er baire kono subject /
# price / turnaround invent kora hoy ni.
SERVICES = {
    "practical": {
        "title": "📘 Practical Khata",
        "desc": (
            "HSC / Medical / Honours er practical khata — Biology, Physics, "
            "Chemistry ityadi subject er practical sundor kore, poriskar vabe sajano hobe."
        ),
    },
    "assignment": {
        "title": "📝 Assignment",
        "desc": (
            "Assignment lekha — apnar topic ar instruction onujayi, reference "
            "soho, professional vabe toiri kora hobe."
        ),
    },
    "lab": {
        "title": "🔬 Lab Report / Practical",
        "desc": (
            "Lab practical report — experiment, observation ar result soho "
            "sajano report toiri kora hobe."
        ),
    },
    "other": {
        "title": "✨ Onno Kaj",
        "desc": (
            "Uporer konotai na holeo cholbe — apnar kaj ta ki, seta likhe "
            "pathan, owner dekhe janaben kora jabe kina."
        ),
    },
}

LEVELS = ["HSC", "Medical", "Honours", "Onno"]
PRICE_NOTE = (
    "💰 Price: kaj ta dekhe owner confirm korben — subject, page ar "
    "deadline er upor nirvor kore. Bot e kono fixed price nei."
)

REQUESTS = {}  # request_id -> request dict (in-memory, restaurant bot er ORDERS er moto)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Shared request logic — chat flow (confirm_request) ar Mini App
# (handle_web_app_data) — duitai eki vabe request save kore, notify kore.
# ---------------------------------------------------------------------------
def build_admin_text(req: dict) -> str:
    text = (
        f"🔔 *NOTUN REQUEST — {req['id']}*\n"
        f"⏳ Status: *Price confirm kora baki* — kaj ta dekhe price janate hobe.\n\n"
        f"📌 Service: {req['service_title']}\n"
        f"📚 Subject: {req['subject']}\n"
        f"🎓 Level: {req['level']}\n"
        f"📝 Topic/Title: {req['topic']}\n"
        f"📄 Page/Quantity: {req['pages']}\n"
        f"📅 Deadline: {req['deadline']}\n"
        f"📎 Reference file: {req.get('attachments_note') or 'kono file pathano hoyni'}\n\n"
        f"🗒️ Instructions:\n{req['instructions']}\n\n"
        f"👤 {req['name']}\n"
        f"📱 {req['phone']}\n"
        f"🕐 {req['time']}\n"
        f"Telegram: @{req['username'] or '—'} (id: {req['user_id']})"
    )
    tg_profile = req.get("tg_profile") or {}
    if isinstance(tg_profile, dict) and tg_profile.get("id"):
        profile_name = f"{tg_profile.get('first_name', '')} {tg_profile.get('last_name', '')}".strip()
        text += f"\n👤 Telegram profile: {profile_name or '—'}"
        if tg_profile.get("username"):
            text += f" (@{tg_profile['username']})"
        text += f" — tg id: {tg_profile['id']}"
    return text


def create_request_record(context, update, data: dict):
    """Request save kore, PH-xxxxxx ID dey. Returns request dict."""
    request_id = "PH-" + "".join(random.choices(string.digits, k=6))
    req = {
        "id": request_id,
        "name": data.get("name", ""),
        "phone": data.get("phone", ""),
        "service": data.get("service", "other"),
        "service_title": SERVICES.get(data.get("service", "other"), SERVICES["other"])["title"],
        "subject": data.get("subject", ""),
        "level": data.get("level", ""),
        "topic": data.get("topic", ""),
        "pages": data.get("pages", ""),
        "deadline": data.get("deadline", ""),
        "instructions": data.get("instructions", ""),
        "attachments_note": data.get("attachments_note", ""),
        "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "user_id": update.effective_user.id if update.effective_user else None,
        "username": update.effective_user.username if update.effective_user else None,
        "status": "Price confirm kora baki",
        "customer_chat_id": update.effective_chat.id if update.effective_chat else None,
    }
    if isinstance(data.get("tg_profile"), dict):
        req["tg_profile"] = data["tg_profile"]
    REQUESTS[request_id] = req
    context.user_data.setdefault("requests", []).append(request_id)
    return req


def request_summary_text(req: dict) -> str:
    return (
        f"📌 Service: {req['service_title']}\n"
        f"📚 Subject: {req['subject']}\n"
        f"🎓 Level: {req['level']}\n"
        f"📝 Topic/Title: {req['topic']}\n"
        f"📄 Page/Quantity: {req['pages']}\n"
        f"📅 Deadline: {req['deadline']}\n"
        f"📎 Reference file: {req.get('attachments_note') or 'kono file pathano hoyni'}\n"
        f"🗒️ Instructions: {req['instructions']}\n\n"
        f"👤 {req['name']}  •  📱 {req['phone']}"
    )


async def notify_admin(context, req: dict, fallback_chat_id) -> bool:
    """Formatted request notification owner ke pathay.

    Returns True when sent. ADMIN_CHAT_ID set na thakle customer ke janay —
    request ta tobuo save thake.
    """
    if ADMIN_CHAT_ID:
        try:
            kb = InlineKeyboardMarkup([
                [InlineKeyboardButton("✅ Price janano hoyeche / Accept", callback_data=f"admin_confirm:{req['id']}")],
                [InlineKeyboardButton("❌ Cancel request", callback_data=f"admin_cancel:{req['id']}")],
            ])
            await context.bot.send_message(
                chat_id=int(ADMIN_CHAT_ID),
                text=build_admin_text(req),
                parse_mode="Markdown",
                reply_markup=kb,
            )
            logger.info("Request %s notified to admin chat id", req["id"])
            return True
        except Exception as exc:  # noqa: BLE001 — admin id may be wrong / bot blocked
            logger.warning("Could not notify admin for request %s: %s", req["id"], exc)
            if fallback_chat_id:
                await context.bot.send_message(
                    chat_id=fallback_chat_id,
                    text="⚠️ Admin ke notify korte parini (ADMIN_CHAT_ID vul hote pare). "
                         "Owner ke Facebook page e message diye janaben.",
                )
            return False
    logger.info("Request %s saved; ADMIN_CHAT_ID not set, admin notification skipped", req["id"])
    if fallback_chat_id:
        await context.bot.send_message(
            chat_id=fallback_chat_id,
            text=(
                "ℹ️ Admin notification ekhono set kora hoyni.\n"
                f"Owner (@{ADMIN_USERNAME}) bot e /myid pathiye je Chat ID pabe, "
                "seta `ADMIN_CHAT_ID` hisebe set korlei porer request gulo admin er kache jabe."
            ),
        )
    return False


def home_keyboard() -> InlineKeyboardMarkup:
    keyboard = []
    if MINI_APP_URL:
        keyboard.append([InlineKeyboardButton("📱 Mini App — Request korun", web_app=WebAppInfo(url=MINI_APP_URL))])
    keyboard += [
        [InlineKeyboardButton("📚 Services dekhun", callback_data="services")],
        [InlineKeyboardButton("📝 Request korun", callback_data="order")],
        [InlineKeyboardButton("📦 Amar Request", callback_data="myrequests")],
        [InlineKeyboardButton("❓ Help", callback_data="help")],
    ]
    return InlineKeyboardMarkup(keyboard)


def services_keyboard() -> InlineKeyboardMarkup:
    keyboard = [[InlineKeyboardButton(s["title"], callback_data=f"svc:{key}")]
                for key, s in SERVICES.items()]
    keyboard.append([InlineKeyboardButton("📝 Request korun", callback_data="order")])
    keyboard.append([InlineKeyboardButton("🏠 Home", callback_data="home")])
    return InlineKeyboardMarkup(keyboard)


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("req_step", None)
    context.user_data.pop("request", None)
    text = (
        f"👋 Assalamu Alaikum! *{PAGE['name']}* e welcome.\n\n"
        f"{PAGE['bio']}\n\n"
        "📘 Practical khata, 📝 assignment ar 🔬 lab report — apnar instruction "
        "ar reference pathale amader expert ra professional vabe kore dibe, Insha Allah.\n\n"
        f"{PRICE_NOTE}\n\n"
        "Niche theke Services dekhun, ba 'Request korun' e tap kore apnar kaj ta pathan.\n"
        f"📘 Facebook page: {PAGE['facebook']}"
    )
    if update.message:
        await update.message.reply_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "❓ *Help — kivabe request korbo?*\n\n"
        "1️⃣ 'Request korun' e tap korun (ba /order likhun)\n"
        "2️⃣ Nam ar phone number din\n"
        "3️⃣ Service beche nin — Practical Khata / Assignment / Lab Report / Onno Kaj\n"
        "4️⃣ Subject, level (HSC / Medical / Honours), topic, page ar deadline likhun\n"
        "5️⃣ Instruction ar reference (chobi / file) pathan\n"
        "6️⃣ Confirm korlei request ID paben (PH-xxxxxx)\n\n"
        f"{PRICE_NOTE}\n"
        "Owner kaj ta dekhe price ar delivery somporke apnake janaben.\n\n"
        f"📘 Facebook page: {PAGE['facebook']}\n"
        "Commands: /start  /services  /order  /myrequests  /cancel  /help"
    )
    if update.message:
        await update.message.reply_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")


async def services_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_services(update, context)


async def show_services(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "📚 *Amader Services:*\n\n"
    for s in SERVICES.values():
        text += f"{s['title']}\n{s['desc']}\n\n"
    text += PRICE_NOTE
    q = update.callback_query
    if q:
        await q.answer()
        await q.edit_message_text(text, reply_markup=services_keyboard(), parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=services_keyboard(), parse_mode="Markdown")


async def myrequests_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_my_requests(update, context)


async def show_my_requests(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    my_reqs = context.user_data.get("requests", [])
    if not my_reqs:
        text = "📦 Apnar ekhono kono request nai.\n\n'Request korun' e tap kore apnar kaj ta pathan."
    else:
        text = "📦 *Apnar request gulo:*\n\n"
        for rid in my_reqs[-5:]:
            r = REQUESTS.get(rid)
            if r:
                text += f"• {rid} — {r['service_title']} ({r['subject']}) — {r.get('status', '')}\n"
        text += f"\n{PRICE_NOTE}"
    if q:
        await q.answer()
        await q.edit_message_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")


async def myid_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    # Owner-only: onno keu /myid diye kono ID ba access pabe na.
    if not is_owner(user):
        await update.message.reply_text("Ei command ta sudhu owner er jonno.")
        return
    chat = update.effective_chat
    # Plain text only - no Markdown, so Telegram never fails to parse it.
    text = (
        "Apnar Telegram ID\n\n"
        f"Chat ID: {chat.id}\n"
        f"Username: @{user.username if user and user.username else '-'}\n"
        f"Name: {user.full_name if user else '-'}\n\n"
        "Owner er jonno: ei Chat ID ta ADMIN_CHAT_ID hisebe set korle "
        "notun request er notification ei chat e asbe."
    )
    await update.message.reply_text(text)


async def cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    had_req = context.user_data.pop("req_step", None) is not None
    context.user_data.pop("request", None)
    if had_req:
        text = "❌ Request cancel kora hoyeche. Chaile /order diye abar shuru korte parben."
    else:
        text = "Cancel korar moto kichu cholche na. /start diye services dekhte paren."
    if update.message:
        await update.message.reply_text(text, reply_markup=home_keyboard())
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=home_keyboard())


# ---------------------------------------------------------------------------
# Request flow — driven by context.user_data["req_step"] (no ConversationHandler,
# so services/myrequests callbacks keep working outside the flow)
# Steps: name -> phone -> service -> subject -> level -> topic -> pages
#        -> deadline -> instructions (text, photo ba document) -> confirm
# ---------------------------------------------------------------------------
async def order_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["request"] = {"attachments": 0}
    context.user_data["req_step"] = "name"
    text = (
        "📝 *Notun Request*\n\n"
        "Apnar kaj ta pathate koyekta jinish lagbe. Prothome apnar *nam* ta likhun:\n"
        "(_/cancel likhle request bondho hobe_)"
    )
    q = update.callback_query
    if q:
        await q.answer()
        await q.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="cancel_req")]]),
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(text, parse_mode="Markdown")


async def ask_service(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["req_step"] = "service"
    text = "📌 *Kon service ta lagbe?* Niche theke beche nin:"
    keyboard = [[InlineKeyboardButton(s["title"], callback_data=f"req_svc:{key}")]
                for key, s in SERVICES.items()]
    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_req")])
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def ask_level(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["req_step"] = "level"
    text = "🎓 *Apnar class / level konta?* Niche theke beche nin:"
    keyboard = [[InlineKeyboardButton(lv, callback_data=f"req_level:{lv}") for lv in LEVELS[:2]]]
    keyboard.append([InlineKeyboardButton(lv, callback_data=f"req_level:{lv}") for lv in LEVELS[2:]])
    keyboard.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_req")])
    await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def handle_request_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Plain-text / photo / document replies during the request flow."""
    step = context.user_data.get("req_step")
    if not step:
        return False
    msg = update.message
    text = (msg.text or "").strip() if msg.text else ""
    req = context.user_data.setdefault("request", {})
    req.setdefault("attachments", 0)

    # Reference file (photo / document) — sudhu instructions step e asha kora hoy.
    if step == "instructions" and (msg.photo or msg.document):
        req["attachments"] = req.get("attachments", 0) + 1
        kind = "chobi" if msg.photo else "file"
        await msg.reply_text(
            f"📎 {kind} ta peye gechi ({req['attachments']} ta). "
            "Aro reference thakle pathan, na thakle instruction ta likhe pathan, "
            "ba 'shesh' likhun."
        )
        return True
    if msg.photo or msg.document:
        await msg.reply_text(
            "File ta ekhono neya hobe na — age nam, phone, service ityadi sesh korun. "
            "Instruction step e giye chobi / file pathate parben."
        )
        return True

    if step == "name":
        if len(text) < 2:
            await msg.reply_text("Nam ta ektu boro kore likhun, please.")
            return True
        req["name"] = text
        context.user_data["req_step"] = "phone"
        await msg.reply_text("📱 Apnar *phone number* ta din (jemon: 01989xxxxxx):", parse_mode="Markdown")
        return True

    if step == "phone":
        digits = "".join(c for c in text if c.isdigit())
        if len(digits) < 11:
            await msg.reply_text("Phone number ta thik moto din — kompokkhe 11 digit hote hobe.")
            return True
        req["phone"] = text
        await ask_service(update, context)
        return True

    if step == "service":
        await msg.reply_text("📌 Uporer button theke service ta beche nin, please.")
        return True

    if step == "subject":
        if len(text) < 2:
            await msg.reply_text("Subject ta likhun, please (jemon: Biology, Physics, Chemistry).")
            return True
        req["subject"] = text
        await ask_level(update, context)
        return True

    if step == "level":
        await msg.reply_text("🎓 Uporer button theke level ta beche nin, please.")
        return True

    if step == "topic":
        if len(text) < 2:
            await msg.reply_text("Topic / title ta likhun, please.")
            return True
        req["topic"] = text
        context.user_data["req_step"] = "pages"
        await msg.reply_text(
            "📄 *Koy page / kotota kaj?* Likhun — jemon: 10 page, 5 ta experiment, 1 ta assignment.",
            parse_mode="Markdown",
        )
        return True

    if step == "pages":
        if len(text) < 1:
            await msg.reply_text("Page / quantity ta likhun, please.")
            return True
        req["pages"] = text
        context.user_data["req_step"] = "deadline"
        await msg.reply_text(
            "📅 *Deadline kobe?* Tarikh ta likhun — jemon: 15 Dec 2026, ba '3 din er moddhe'.",
            parse_mode="Markdown",
        )
        return True

    if step == "deadline":
        if len(text) < 2:
            await msg.reply_text("Deadline ta likhun, please.")
            return True
        req["deadline"] = text
        context.user_data["req_step"] = "instructions"
        await msg.reply_text(
            "🗒️ *Instruction ta likhun* — kaj ta kivabe korte hobe, kono special "
            "niom thakle setao likhun.\n\n"
            "Reference chobi / file thakle ekhanei pathate paren. "
            "Instruction lekha sesh hole 'shesh' likhun, ba instruction tai ekhane likhe din.",
            parse_mode="Markdown",
        )
        return True

    if step == "instructions":
        if text.lower() == "shesh":
            if req.get("instructions"):
                await show_confirm(update, context)
            else:
                await msg.reply_text("Instruction ta ekhono lekha hoyni — kaj ta kivabe korte hobe, seta likhun, please.")
            return True
        if len(text) < 3:
            await msg.reply_text("Instruction ta ektu details e likhun, please — ba 'shesh' likhun.")
            return True
        # Ager instruction er sathe jog kora jay (file pathanor poreo lekha jay).
        req["instructions"] = (req.get("instructions", "") + "\n" + text).strip()
        await show_confirm(update, context)
        return True

    return False


async def show_confirm(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = context.user_data.get("request", {})
    context.user_data["req_step"] = "confirm"
    service_title = SERVICES.get(req.get("service", "other"), SERVICES["other"])["title"]
    attachments = req.get("attachments", 0)
    text = (
        "🧾 *Request confirm korun:*\n\n"
        f"👤 Nam: {req.get('name')}\n"
        f"📱 Phone: {req.get('phone')}\n"
        f"📌 Service: {service_title}\n"
        f"📚 Subject: {req.get('subject')}\n"
        f"🎓 Level: {req.get('level')}\n"
        f"📝 Topic/Title: {req.get('topic')}\n"
        f"📄 Page/Quantity: {req.get('pages')}\n"
        f"📅 Deadline: {req.get('deadline')}\n"
        f"📎 Reference file: {attachments} ta pathano hoyeche\n"
        f"🗒️ Instructions: {req.get('instructions')}\n\n"
        f"{PRICE_NOTE}"
    )
    keyboard = [
        [InlineKeyboardButton("✅ Confirm Request", callback_data="confirm:yes")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_req")],
    ]
    q = update.callback_query
    if q:
        await q.answer()
        await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def confirm_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if context.user_data.get("req_step") != "confirm":
        await q.edit_message_text("Request sesh hoye geche. /start diye abar shuru korun.", reply_markup=home_keyboard())
        return
    req_data = context.user_data.get("request", {})
    req_data["attachments_note"] = (
        f"{req_data.get('attachments', 0)} ta reference file pathano hoyeche"
        if req_data.get("attachments") else ""
    )
    req = create_request_record(context, update, req_data)
    context.user_data.pop("req_step", None)
    context.user_data.pop("request", None)

    customer_text = (
        f"🎉 *Request peye gechi!*\n\n"
        f"Request ID: `{req['id']}`\n"
        f"🕐 {req['time']}\n\n"
        + request_summary_text(req)
        + f"\n\n{PRICE_NOTE}\n"
        "Owner kaj ta dekhe price ar delivery somporke apnake janaben — "
        "ektu opekkha korun, Insha Allah.\n\n"
        f"📘 Facebook page: {PAGE['facebook']}"
    )
    await q.edit_message_text(customer_text, reply_markup=home_keyboard(), parse_mode="Markdown")

    # --- Admin notification (shared helper, same text as Mini App requests) ---
    await notify_admin(context, req, q.message.chat_id)


# ---------------------------------------------------------------------------
# Callback router
# ---------------------------------------------------------------------------
async def on_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    data = q.data or ""

    if data == "noop":
        await q.answer()
        return
    if data in ("home", "start"):
        await start(update, context)
        return
    if data == "services":
        await show_services(update, context)
        return
    if data == "help":
        await help_cmd(update, context)
        return
    if data == "myrequests":
        await show_my_requests(update, context)
        return
    if data == "order":
        await order_start(update, context)
        return
    if data.startswith("svc:"):
        key = data[4:]
        s = SERVICES.get(key)
        if not s:
            await q.answer()
            return
        await q.answer()
        text = (
            f"{s['title']}\n\n{s['desc']}\n\n{PRICE_NOTE}\n\n"
            "Ei service er jonno request korte 'Request korun' e tap korun."
        )
        await q.edit_message_text(
            text,
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("📝 Request korun", callback_data="order")],
                [InlineKeyboardButton("⬅️ Services", callback_data="services")],
                [InlineKeyboardButton("🏠 Home", callback_data="home")],
            ]),
            parse_mode="Markdown",
        )
        return
    if data.startswith("req_svc:"):
        key = data[8:]
        if key not in SERVICES:
            await q.answer()
            return
        context.user_data.setdefault("request", {})["service"] = key
        context.user_data["req_step"] = "subject"
        await q.answer()
        await q.edit_message_text(
            f"📌 Service: *{SERVICES[key]['title']}*\n\n"
            "📚 *Subject* ta likhun (jemon: Biology, Physics, Chemistry):",
            parse_mode="Markdown",
        )
        return
    if data.startswith("req_level:"):
        level = data[10:]
        if level not in LEVELS:
            await q.answer()
            return
        context.user_data.setdefault("request", {})["level"] = level
        context.user_data["req_step"] = "topic"
        await q.answer()
        await q.edit_message_text(
            f"🎓 Level: *{level}*\n\n"
            "📝 *Topic / title* ta likhun (jemon: Photosynthesis practical, Chapter 5 assignment):",
            parse_mode="Markdown",
        )
        return
    if data == "confirm:yes":
        await confirm_request(update, context)
        return
    if data == "cancel_req":
        await q.answer()
        context.user_data.pop("req_step", None)
        context.user_data.pop("request", None)
        await q.edit_message_text("❌ Request cancel kora hoyeche.", reply_markup=home_keyboard())
        return
    if data.startswith("admin_confirm:") or data.startswith("admin_cancel:"):
        # Owner-only: admin notification er button, sudhu owner tap korte parben.
        if not is_owner(update.effective_user):
            await q.answer("Ei button ta sudhu owner er jonno.")
            return
        rid = data.split(":", 1)[1]
        req = REQUESTS.get(rid)
        if not req:
            await q.answer("Request ta pawa jayni.")
            return
        confirmed = data.startswith("admin_confirm:")
        req["status"] = "Accepted — price janano hoyeche" if confirmed else "Cancelled by owner"
        await q.answer("Accept hoyeche." if confirmed else "Cancel hoyeche.")
        try:
            await q.edit_message_text(
                build_admin_text(req) + f"\n\n{'✅ ACCEPTED' if confirmed else '❌ CANCELLED'} — {req['status']}",
                parse_mode="Markdown",
            )
        except Exception:
            pass
        # Customer ke janano
        cid = req.get("customer_chat_id")
        if cid:
            try:
                if confirmed:
                    await context.bot.send_message(
                        chat_id=cid,
                        text=(
                            f"✅ *Apnar request accept hoyeche!*\n\n"
                            f"Request ID: `{rid}`\n"
                            f"Service: {req['service_title']}\n\n"
                            "Owner apnake price ar delivery somporke janaben — "
                            "ektu opekkha korun, Insha Allah."
                        ),
                        parse_mode="Markdown",
                    )
                else:
                    await context.bot.send_message(
                        chat_id=cid,
                        text=(
                            f"❌ Apnar request `{rid}` cancel kora hoyeche.\n"
                            f"Kono somossa hole Facebook page e message din: {PAGE['facebook']}"
                        ),
                        parse_mode="Markdown",
                    )
            except Exception as exc:
                logger.warning("Could not notify customer %s for request %s: %s", cid, rid, exc)
        return

    await q.answer()


# ---------------------------------------------------------------------------
# Mini App requests — sent with Telegram.WebApp.sendData(JSON.stringify(...))
# Telegram delivers them as a message with web_app_data, in the same chat.
# ---------------------------------------------------------------------------
async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.web_app_data:
        return
    try:
        data = json.loads(msg.web_app_data.data)
    except (ValueError, TypeError):
        await msg.reply_text("Request ta pora jayni — Mini App theke abar try korun.")
        return
    if not isinstance(data, dict) or data.get("type") != "request":
        await msg.reply_text("Ochena request format — Mini App theke abar try korun.")
        return

    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    service = str(data.get("service", "other")).strip()
    subject = str(data.get("subject", "")).strip()
    level = str(data.get("level", "")).strip()
    topic = str(data.get("topic", "")).strip()
    pages = str(data.get("pages", "")).strip()
    deadline = str(data.get("deadline", "")).strip()
    instructions = str(data.get("instructions", "")).strip()

    # Validate like the chat flow does.
    if len(name) < 2:
        await msg.reply_text("Nam ta likhun, please — Mini App theke abar try korun.")
        return
    if len("".join(c for c in phone if c.isdigit())) < 11:
        await msg.reply_text("Phone number ta thik moto din — Mini App theke abar try korun.")
        return
    if service not in SERVICES:
        service = "other"
    if len(subject) < 2:
        await msg.reply_text("Subject ta likhun, please — Mini App theke abar try korun.")
        return
    if level not in LEVELS:
        level = "Onno"
    if len(topic) < 2:
        await msg.reply_text("Topic / title ta likhun, please — Mini App theke abar try korun.")
        return
    if len(instructions) < 3:
        await msg.reply_text("Instruction ta ektu details e likhun — Mini App theke abar try korun.")
        return

    req_data = {
        "name": name, "phone": phone, "service": service,
        "subject": subject, "level": level, "topic": topic,
        "pages": pages or "lekha hoyni", "deadline": deadline or "lekha hoyni",
        "instructions": instructions,
        "attachments_note": "Mini App theke pathano — reference file thakle chat e pathaben",
    }
    tg_user = data.get("tg_user")
    if isinstance(tg_user, dict) and tg_user.get("id"):
        req_data["tg_profile"] = {
            "id": tg_user.get("id"),
            "username": tg_user.get("username", ""),
            "first_name": tg_user.get("first_name", ""),
            "last_name": tg_user.get("last_name", ""),
        }

    req = create_request_record(context, update, req_data)

    customer_text = (
        "🎉 *Request peye gechi! (Mini App)*\n\n"
        f"Request ID: `{req['id']}`\n"
        f"🕐 {req['time']}\n\n"
        + request_summary_text(req)
        + f"\n\n{PRICE_NOTE}\n"
        "Owner kaj ta dekhe price ar delivery somporke apnake janaben.\n"
        "Reference file (chobi / document) thakle ei chat e pathiye din.\n\n"
        f"📘 Facebook page: {PAGE['facebook']}"
    )
    await msg.reply_text(customer_text, reply_markup=home_keyboard(), parse_mode="Markdown")

    # Same admin notification as chat requests.
    await notify_admin(context, req, msg.chat_id)


# ---------------------------------------------------------------------------
# Plain messages (request steps, or fallback)
# ---------------------------------------------------------------------------
async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await handle_request_message(update, context):
        return
    await update.message.reply_text(
        "Services dekhte /start din, ba niche theke 'Request korun' e tap korun.",
        reply_markup=home_keyboard(),
    )


def main():
    if not TELEGRAM_BOT_TOKEN:
        # Never print the token (it is empty here by definition).
        print("ERROR: TELEGRAM_BOT_TOKEN env var set kora hoyni. README.md dekhun.")
        raise SystemExit(1)

    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("services", services_cmd))
    app.add_handler(CommandHandler("order", order_start))
    app.add_handler(CommandHandler("myrequests", myrequests_cmd))
    app.add_handler(CommandHandler("myid", myid_cmd))
    app.add_handler(CommandHandler("cancel", cancel_cmd))
    app.add_handler(CallbackQueryHandler(on_callback))
    # Mini App requests arrive as web_app_data messages — before the generic
    # text handler, so they are never swallowed by on_message().
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_web_app_data))
    # Photo/document messages (reference files) + text, during the request flow.
    app.add_handler(MessageHandler(
        (filters.TEXT | filters.PHOTO | filters.ATTACHMENT) & ~filters.COMMAND, on_message
    ))

    logger.info("Practical Hub bot cholche... (admin username @%s)", ADMIN_USERNAME)
    app.run_polling()


if __name__ == "__main__":
    main()
