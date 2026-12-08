"""
Tahnur Nuraiz — Telegram ordering bot
Python + python-telegram-bot (async, v21+)

Run:
    pip install -r requirements.txt
    # set env vars (see .env.example / README.md) — never put the token in code
    export TELEGRAM_BOT_TOKEN="..."
    export ADMIN_CHAT_ID="..."
    python bot.py

Menu, prices and billing are copied exactly from
~/workspace/tahnur-nuraiz-foodpanda-clone/app.py (calc_bill).
The bot never logs the token.
"""
import json
import logging
import os
import random
import re
import string
import urllib.parse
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
# For now this is the existing Muse website link. Once mini_app.html is
# hosted (see README section 5), set MINI_APP_URL env var to its HTTPS URL
# and set the same URL in BotFather with /newapp + /setmenubutton.
MINI_APP_URL = os.environ.get(
    "MINI_APP_URL",
    "https://muse.ai/s/tahnur-nuraiz-uxx6x0eyuils0/1Wc2oxEWCg_4Hnek5OtuUOfK2GdowXbxK8KdyWddFds",
).strip()

RESTAURANT = {
    "name": "Tahnur Nuraiz",
    "tagline": "The aura of Diafa — Ghorer swader Bangla khabar",
    "location": "Shonir Akhra, Dhaka",
    "rating": 4.8,
    "delivery_time": "25-35 min",
    "delivery_fee": 40,
    "min_order": 150,
    "whatsapp": "8801989999898",
    "bkash_payment": "01989999898",   # direct bKash payment
    "bkash_send_money": "01638032868",  # personal Send Money
    "bkash_advance": "call e thik kora hobe, kono fixed advance nai",
    "offer": "15% discount on orders of ৳600 or more",
    "closed_since": "6 Dec 2026",
}

# Menu — price in Taka (৳). Loaded from full_menu.json, transcribed from
# the owner's real 14-page printed menu (2026-12-07, 235 items, 16 sections).
# That printed menu is authoritative and REPLACES the old 12-dish menu
# (Kacchi 320, Chicken Biryani 250, Beef Tehari 280, etc. — see the
# conflicts table at the top of FULL_MENU.md; those old names/prices no
# longer exist). Water/Mojo have two sizes on the menu ("19/39 TK"):
# price is the smaller size, price_text keeps the full printed text.
import json as _json

_MENU_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "full_menu.json")

_CATEGORY_EMOJI = {
    "Heavy Food": "🍛", "Meat & Chicken": "🍗", "Fish Item": "🐟",
    "Egg Item": "🥚", "Mashed Item": "🥔", "Fried & Stir-Fry": "🍳",
    "Curry": "🍲", "Shak/Parsley": "🥬", "Rice & Bread": "🍚",
    "Lentils": "🫕", "Snacks": "🍟", "Snacks and Side": "🥟",
    "Desserts": "🍮", "Pickle & Chutney": "🥒", "Water & Drinks": "🥤",
    "Others": "📦",
}


def _load_menu():
    try:
        with open(_MENU_FILE, encoding="utf-8") as f:
            data = _json.load(f)
        menu = []
        for it in data["items"]:
            menu.append({
                "id": int(it["id"]),
                "name": it["name"],
                "bn": "",
                "desc": "",
                "price": int(it["price"]),
                "price_text": it.get("price_text", f"{it['price']} TK"),
                "cat": it["category"],
                "tag": "",
                "emoji": _CATEGORY_EMOJI.get(it["category"], "🍽️"),
            })
        return menu
    except Exception as exc:  # noqa: BLE001 — menu file missing/corrupt
        logging.getLogger(__name__).warning("Could not load full_menu.json: %s", exc)
        return []


MENU = _load_menu()

CATEGORIES = ["All"] + list(dict.fromkeys(m["cat"] for m in MENU))


# ---------------------------------------------------------------------------
# Availability — kon dish off (owner bondho koreche), kon ta on.
# Owner bot e /off, /on diye ba Mini App er Owner Panel theke bodlay.
# Bot er nijer file unavailable.json; Mini App er jonno public copy
# availability.json (GitHub Pages e upload hole customer ra dekhte pay).
# ---------------------------------------------------------------------------
_AVAIL_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "unavailable.json")
_AVAIL_PUBLIC_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "availability.json")


def _load_unavailable():
    try:
        with open(_AVAIL_FILE, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return set(int(x) for x in data.get("unavailable", []))
    except (OSError, ValueError, TypeError):
        return set()


UNAVAILABLE = _load_unavailable()


def is_available(dish_id) -> bool:
    return int(dish_id) not in UNAVAILABLE


def save_unavailable():
    payload = {"unavailable": sorted(UNAVAILABLE)}
    for path in (_AVAIL_FILE, _AVAIL_PUBLIC_FILE):
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2)
        except OSError as exc:
            logger.warning("Could not save availability to %s: %s", path, exc)


def find_dishes_by_text(text):
    """ID number, ba nam er ongsho diye dish khujun. List return kore."""
    text = (text or "").strip()
    if not text:
        return []
    if text.isdigit():
        m = dish_by_id(int(text))
        return [m] if m else []
    low = text.lower()
    return [m for m in MENU
            if low in m["name"].lower() or low in (m.get("bn") or "")]
PAYMENTS = {
    "cod": "Cash on Delivery",
    "bkash": "bKash",
}

ORDERS = {}  # order_id -> order dict (in-memory, same idea as app.py)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Billing — identical to app.py calc_bill()
# ---------------------------------------------------------------------------
def calc_bill(items):
    """items: [{'id': 1, 'qty': 2}, ...] -> bill dict with 15% off on 600+"""
    subtotal = 0
    lines = []
    by_id = {m["id"]: m for m in MENU}
    for it in items:
        m = by_id.get(int(it.get("id", 0)))
        if not m:
            continue
        qty = max(1, int(it.get("qty", 1)))
        line_total = m["price"] * qty
        subtotal += line_total
        lines.append({"id": m["id"], "name": m["name"], "price": m["price"], "qty": qty, "total": line_total})
    discount = round(subtotal * 0.15) if subtotal >= 600 else 0
    delivery = 0 if subtotal - discount >= 1000 else RESTAURANT["delivery_fee"]
    if subtotal == 0:
        delivery = 0
    total = subtotal - discount + delivery
    return {"lines": lines, "subtotal": subtotal, "discount": discount, "delivery": delivery, "total": total}


def get_cart(context: ContextTypes.DEFAULT_TYPE) -> dict:
    return context.user_data.setdefault("cart", {})  # dish_id (str) -> qty


def cart_items(context: ContextTypes.DEFAULT_TYPE):
    cart = get_cart(context)
    return [{"id": int(dish_id), "qty": qty} for dish_id, qty in cart.items() if qty > 0]


def bill_text(bill: dict) -> str:
    lines = [f"• {ln['name']} x{ln['qty']} — ৳{ln['total']}" for ln in bill["lines"]]
    text = "\n".join(lines)
    text += f"\n\nSubtotal: ৳{bill['subtotal']}"
    text += f"\nDiscount (15% on 600+): -৳{bill['discount']}" if bill["discount"] else "\nDiscount: ৳0 (600+ hole 15% off)"
    if bill["delivery"] == 0 and bill["subtotal"] > 0:
        text += "\nDelivery: FREE (1000+ order)"
    else:
        text += f"\nDelivery fee: ৳{bill['delivery']}"
    text += f"\n\n*Total: ৳{bill['total']}*"
    return text


# ---------------------------------------------------------------------------
# Shared order logic — used by both the chat checkout (confirm_order) and
# the Mini App (handle_web_app_data), so both flows bill and notify alike.
# ---------------------------------------------------------------------------
def build_admin_text(order: dict) -> str:
    bill = order["bill"]
    admin_lines = "\n".join(f"• {ln['name']} x{ln['qty']} — ৳{ln['total']}" for ln in bill["lines"])
    text = (
        f"🔔 *NOTUN ORDER — {order['id']}* (test/demo)\n"
        f"⏳ Status: *Pending confirmation* — ekhono confirm hoyni.\n"
        f"📞 Customer ke call kore confirm korun, tarpor nicher Confirm button e tap korun.\n\n"
        f"{admin_lines}\n\n"
        f"Subtotal: ৳{bill['subtotal']}\n"
        f"Discount: -৳{bill['discount']}\n"
        f"Delivery: ৳{bill['delivery']}\n"
        f"*Total: ৳{bill['total']}*\n\n"
        f"👤 {order['name']}\n"
        f"📱 {order['phone']}\n"
        f"📍 {order['address']}\n"
        f"💳 {order['payment']}\n"
        f"🕐 {order['time']}\n"
        f"Telegram: @{order['username'] or '—'} (id: {order['user_id']})"
    )
    # Mini App profile (Telegram identity from initData, if the app sent it).
    tg_profile = order.get("tg_profile") or {}
    if isinstance(tg_profile, dict) and tg_profile.get("id"):
        profile_name = f"{tg_profile.get('first_name', '')} {tg_profile.get('last_name', '')}".strip()
        text += f"\n👤 Telegram profile: {profile_name or '—'}"
        if tg_profile.get("username"):
            text += f" (@{tg_profile['username']})"
        text += f" — tg id: {tg_profile['id']}"
    return text


def build_whatsapp_link(order: dict) -> str:
    wa_text = urllib.parse.quote(
        f"Hello Tahnur Nuraiz! Order {order['id']}\n"
        f"Nam: {order['name']}\nPhone: {order['phone']}\nAddress: {order['address']}\n"
        f"Payment: {order['payment']}\nTotal: ৳{order['bill']['total']}"
    )
    return f"https://wa.me/{RESTAURANT['whatsapp']}?text={wa_text}"


def create_order_record(context, update, name: str, phone: str, address: str,
                        payment: str, items):
    """Validate items against MENU, bill them, save the order.

    Returns (order, bill) or (None, bill) when the cart has no valid dish.
    """
    bill = calc_bill(items)
    if not bill["lines"]:
        return None, bill
    order_id = "TN-" + "".join(random.choices(string.digits, k=6))
    order = {
        "id": order_id,
        "name": name,
        "phone": phone,
        "address": address,
        "payment": payment,
        "bill": bill,
        "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "user_id": update.effective_user.id if update.effective_user else None,
        "username": update.effective_user.username if update.effective_user else None,
        "status": "Pending confirmation — call kore confirm korte hobe",
        "customer_chat_id": update.effective_chat.id if update.effective_chat else None,
        "trxid": None,
    }
    ORDERS[order_id] = order
    context.user_data.setdefault("orders", []).append(order_id)
    return order, bill


async def notify_admin(context, order: dict, fallback_chat_id) -> bool:
    """Send the formatted order notification to the admin.

    Returns True when sent. When ADMIN_CHAT_ID is not set, tells the
    customer (via fallback_chat_id) instead — the order is still saved.
    """
    if ADMIN_CHAT_ID:
        try:
            from telegram import InlineKeyboardButton as _B, InlineKeyboardMarkup as _M
            kb = _M([
                [_B("✅ Call kore Confirm", callback_data=f"admin_confirm:{order['id']}")],
                [_B("❌ Cancel order", callback_data=f"admin_cancel:{order['id']}")],
            ])
            await context.bot.send_message(
                chat_id=int(ADMIN_CHAT_ID),
                text=build_admin_text(order),
                parse_mode="Markdown",
                reply_markup=kb,
            )
            logger.info("Order %s notified to admin chat id", order["id"])
            return True
        except Exception as exc:  # noqa: BLE001 — admin id may be wrong / bot blocked
            logger.warning("Could not notify admin for order %s: %s", order["id"], exc)
            if fallback_chat_id:
                await context.bot.send_message(
                    chat_id=fallback_chat_id,
                    text="⚠️ Admin ke notify korte parini (ADMIN_CHAT_ID vul hote pare). "
                         "Owner ke janaben — WhatsApp e order ta pathalei hobe.",
                )
            return False
    logger.info("Order %s saved; ADMIN_CHAT_ID not set, admin notification skipped", order["id"])
    if fallback_chat_id:
        await context.bot.send_message(
            chat_id=fallback_chat_id,
            text=(
                "ℹ️ Admin notification ekhono set kora hoyni.\n"
                f"Owner (@{ADMIN_USERNAME}) bot e /myid pathiye je Chat ID pabe, "
                "seta `ADMIN_CHAT_ID` hisebe set korlei porer order gulo admin er kache jabe."
            ),
        )
    return False


def home_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton("📱 Mini App — Menu khulun", web_app=WebAppInfo(url=MINI_APP_URL))],
        [InlineKeyboardButton("🍽️ Menu dekhun", callback_data="menu")],
        [InlineKeyboardButton("🛒 Amar Cart", callback_data="cart")],
        [InlineKeyboardButton("📦 Order status / Help", callback_data="help")],
    ]
    return InlineKeyboardMarkup(keyboard)


def dish_by_id(dish_id: int):
    for m in MENU:
        if m["id"] == dish_id:
            return m
    return None


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.pop("checkout_step", None)
    context.user_data.pop("checkout", None)
    text = (
        f"👋 Assalamu Alaikum! *{RESTAURANT['name']}* e welcome.\n"
        f"{RESTAURANT['tagline']}\n"
        f"📍 {RESTAURANT['location']}  •  ⭐ {RESTAURANT['rating']}  •  ⏱️ {RESTAURANT['delivery_time']}\n"
        f"🎁 Offer: {RESTAURANT['offer']}\n\n"
        f"⚠️ *Ekhon restaurant bondho ache* (temporarily closed since {RESTAURANT['closed_since']}).\n"
        "Ekhon order nibo na, kintu apni menu dekhe *test / demo order* korte parben — "
        "khullei asol order neya jabe.\n\n"
        "Niche theke Menu dekhun, cart e add korun, tarpor checkout korun.\n"
        "📱 Mini App diyeo order korte parben — uporer 'Mini App — Menu khulun' button e tap korun."
    )
    if update.message:
        await update.message.reply_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "❓ *Help — kivabe order korbo?*\n\n"
        "1️⃣ Menu dekhun → category beche nin\n"
        "2️⃣ Dish e tap kore ➕ Add to Cart korun\n"
        "3️⃣ Amar Cart → Checkout\n"
        "4️⃣ Nam, phone, address din, payment beche nin\n"
        "5️⃣ Confirm korlei order ID paben (TN-xxxxxx)\n\n"
        "⚠️ Ekhon restaurant bondho, tai eta test/demo order.\n\n"
        f"📍 {RESTAURANT['location']}\n"
        f"📱 WhatsApp: +{RESTAURANT['whatsapp']}\n"
        f"🎁 {RESTAURANT['offer']}\n\n"
        "Commands: /start  /menu  /cart  /cancel"
    )
    if update.message:
        await update.message.reply_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")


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
        "notun order er notification ei chat e asbe."
    )
    await update.message.reply_text(text)


# ---------------------------------------------------------------------------
# Availability commands — owner-only. Public command list e nei (myid er
# moto), owner nije likhe chalaben: /off 45, /off ilish, /on 45, /unavailable
# ---------------------------------------------------------------------------
def _resolve_dish_arg(update):
    """Command er porer ongsho theke dish ber korun: id ba nam er ongsho."""
    arg = " ".join(update.message.text.split()[1:]) if update.message and update.message.text else ""
    matches = find_dishes_by_text(arg)
    return arg, matches


async def off_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user):
        await update.message.reply_text("Ei command ta sudhu owner er jonno.")
        return
    arg, matches = _resolve_dish_arg(update)
    if not arg:
        await update.message.reply_text("Likhte hobe: /off <id ba nam> — jemon: /off 45 ba /off ilish")
        return
    if len(matches) != 1:
        if not matches:
            await update.message.reply_text(f"'{arg}' — emon kono dish pawa jayni.")
        else:
            lines = "\n".join(f"• {m['id']} — {m['name']} (৳{m['price']})" for m in matches[:10])
            await update.message.reply_text(
                f"'{arg}' diye {len(matches)} ta dish milche — id diye bolun:\n{lines}"
            )
        return
    m = matches[0]
    UNAVAILABLE.add(m["id"])
    save_unavailable()
    await update.message.reply_text(
        f"⛔ *{m['name']}* (id {m['id']}) off kora hoyeche.\n"
        "Customer ra menu te ar eta dekhbe na, order o korte parbe na.\n"
        "Abar on korte: /on " + str(m["id"]),
        parse_mode="Markdown",
    )


async def on_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user):
        await update.message.reply_text("Ei command ta sudhu owner er jonno.")
        return
    arg, matches = _resolve_dish_arg(update)
    if not arg:
        await update.message.reply_text("Likhte hobe: /on <id ba nam> — jemon: /on 45 ba /on ilish")
        return
    if len(matches) != 1:
        if not matches:
            await update.message.reply_text(f"'{arg}' — emon kono dish pawa jayni.")
        else:
            lines = "\n".join(f"• {m['id']} — {m['name']} (৳{m['price']})" for m in matches[:10])
            await update.message.reply_text(
                f"'{arg}' diye {len(matches)} ta dish milche — id diye bolun:\n{lines}"
            )
        return
    m = matches[0]
    UNAVAILABLE.discard(m["id"])
    save_unavailable()
    await update.message.reply_text(
        f"✅ *{m['name']}* (id {m['id']}) abar available.\nCustomer ra menu te abar dekhte pabe.",
        parse_mode="Markdown",
    )


async def unavailable_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_owner(update.effective_user):
        await update.message.reply_text("Ei command ta sudhu owner er jonno.")
        return
    if not UNAVAILABLE:
        await update.message.reply_text("✅ Sob item e available ache — kono item off nei.")
        return
    lines = []
    for i in sorted(UNAVAILABLE):
        m = dish_by_id(i)
        lines.append(f"• {i} — {m['name'] if m else '?'} (৳{m['price'] if m else '?'})")
    await update.message.reply_text(
        f"⛔ Off ache ({len(UNAVAILABLE)} ta):\n" + "\n".join(lines) +
        "\n\nOn korte: /on <id>\nOff korte: /off <id ba nam>",
    )


async def cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    had_checkout = context.user_data.pop("checkout_step", None) is not None
    context.user_data.pop("checkout", None)
    if had_checkout:
        text = "❌ Checkout cancel kora hoyeche. Cart ta roye geche, chaile abar checkout korte parben."
    else:
        text = "Cancel korar moto kichu cholche na. /start diye menu dekhte paren."
    if update.message:
        await update.message.reply_text(text, reply_markup=home_keyboard())
    elif update.callback_query:
        await update.callback_query.edit_message_text(text, reply_markup=home_keyboard())


async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_categories(update, context)


async def cart_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await show_cart(update, context)


# ---------------------------------------------------------------------------
# Menu / dish / cart views (callback queries)
# ---------------------------------------------------------------------------
async def show_categories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f"🍽️ *Menu — Category beche nin:*\n\n{len(MENU)} ta item, {len(CATEGORIES) - 1} ta category.\n🎁 600+ takar order e 15% discount!"
    if UNAVAILABLE and is_owner(update.effective_user):
        text += f"\n⛔ {len(UNAVAILABLE)} ta item off ache — /unavailable diye dekhun."
    keyboard = [[InlineKeyboardButton("📱 Mini App — Menu khulun", web_app=WebAppInfo(url=MINI_APP_URL))]]
    keyboard += [[InlineKeyboardButton(cat, callback_data=f"cat:{cat}")] for cat in CATEGORIES]
    keyboard.append([InlineKeyboardButton("🛒 Amar Cart", callback_data="cart")])
    keyboard.append([InlineKeyboardButton("🏠 Home", callback_data="home")])
    markup = InlineKeyboardMarkup(keyboard)
    q = update.callback_query
    if q:
        await q.answer()
        await q.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")


_MENU_PAGE_SIZE = 20  # Telegram allows at most 100 inline buttons per message


async def show_category(update: Update, context: ContextTypes.DEFAULT_TYPE, category: str, page: int = 0):
    q = update.callback_query
    await q.answer()
    viewer_owner = is_owner(q.from_user)
    all_dishes = MENU if category == "All" else [m for m in MENU if m["cat"] == category]
    # Customer ra off item dekhbe na; owner sob dekhbe (off gulo ⛔ chinho soho).
    dishes = [m for m in all_dishes if viewer_owner or is_available(m["id"])]
    total_pages = max(1, (len(dishes) + _MENU_PAGE_SIZE - 1) // _MENU_PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))
    page_dishes = dishes[page * _MENU_PAGE_SIZE:(page + 1) * _MENU_PAGE_SIZE]
    text = f"🍽️ *{category}* — {len(dishes)} ta item"
    if total_pages > 1:
        text += f" (page {page + 1}/{total_pages})"
    text += "\n\n"
    keyboard = []
    for m in page_dishes:
        tag = f" • {m['tag']}" if m["tag"] else ""
        off = "⛔ " if not is_available(m["id"]) else ""
        text += f"{off}{m['emoji']} {m['name']} — ৳{m['price']}{tag}\n"
        keyboard.append([InlineKeyboardButton(f"{off}{m['emoji']} {m['name']} — ৳{m['price']}", callback_data=f"dish:{m['id']}")])
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("⬅️ Ager page", callback_data=f"cat:{category}:{page - 1}"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton("Porer page ➡️", callback_data=f"cat:{category}:{page + 1}"))
    if nav:
        keyboard.append(nav)
    keyboard.append([InlineKeyboardButton("📱 Mini App — Menu khulun", web_app=WebAppInfo(url=MINI_APP_URL))])
    keyboard.append([InlineKeyboardButton("⬅️ Category", callback_data="menu")])
    keyboard.append([InlineKeyboardButton("🛒 Amar Cart", callback_data="cart")])
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def show_dish(update: Update, context: ContextTypes.DEFAULT_TYPE, dish_id: int):
    q = update.callback_query
    await q.answer()
    m = dish_by_id(dish_id)
    if not m:
        await q.edit_message_text("Dish ta pawa jayni.", reply_markup=home_keyboard())
        return
    if not is_available(dish_id) and not is_owner(q.from_user):
        await q.edit_message_text(
            f"⛔ *{m['name']}* ekhon available na.\n\nOnno dish beche nin, please.",
            reply_markup=home_keyboard(), parse_mode="Markdown",
        )
        return
    cart = get_cart(context)
    qty = cart.get(str(dish_id), 0)
    tag = f"\n🏷️ {m['tag']}" if m["tag"] else ""
    off_line = "\n⛔ Ekhon OFF ache (sudhu owner dekhche)" if not is_available(dish_id) else ""
    text = (
        f"{m['emoji']} *{m['name']}*\n"
        f"{m['bn']}{tag}{off_line}\n\n"
        f"{m['desc']}\n\n"
        f"💰 Price: ৳{m['price']}\n"
        f"🛒 Cart e ache: {qty} ta\n"
        f"📂 Category: {m['cat']}"
    )
    keyboard = [
        [
            InlineKeyboardButton("➖", callback_data=f"minus:{dish_id}"),
            InlineKeyboardButton(f"Qty: {qty}", callback_data="noop"),
            InlineKeyboardButton("➕ Add", callback_data=f"add:{dish_id}"),
        ],
        [InlineKeyboardButton("🛒 Cart dekhun", callback_data="cart")],
        [InlineKeyboardButton(f"⬅️ {m['cat']}", callback_data=f"cat:{m['cat']}")],
        [InlineKeyboardButton("🏠 Home", callback_data="home")],
    ]
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def show_cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    items = cart_items(context)
    if not items:
        text = "🛒 Apnar cart khali.\n\nMenu theke dish add korun."
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("🍽️ Menu dekhun", callback_data="menu")],
            [InlineKeyboardButton("🏠 Home", callback_data="home")],
        ])
    else:
        bill = calc_bill(items)
        text = "🛒 *Amar Cart*\n\n" + bill_text(bill)
        if bill["subtotal"] < RESTAURANT["min_order"]:
            text += f"\n\n⚠️ Minimum order ৳{RESTAURANT['min_order']} — aro ৳{RESTAURANT['min_order'] - bill['subtotal']} add korun."
        text += "\n\n⚠️ Ekhon restaurant bondho — eta test/demo order hobe."
        markup = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ Checkout", callback_data="checkout")],
            [InlineKeyboardButton("🗑️ Cart clear korun", callback_data="clear")],
            [InlineKeyboardButton("🍽️ Aro add korun", callback_data="menu")],
            [InlineKeyboardButton("🏠 Home", callback_data="home")],
        ])
    if q:
        await q.answer()
        await q.edit_message_text(text, reply_markup=markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=markup, parse_mode="Markdown")


async def show_my_orders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    my_orders = context.user_data.get("orders", [])
    if not my_orders:
        text = "📦 Apnar ekhono kono order nai.\n\nMenu theke order korun."
    else:
        text = "📦 *Apnar order gulo:*\n\n"
        for oid in my_orders[-3:]:
            o = ORDERS.get(oid)
            if o:
                text += f"• {oid} — ৳{o['bill']['total']} — {o.get('status', 'Received (test/demo)')}\n"
        text += "\n⚠️ Ekhon restaurant bondho, tai order gulo demo hisebe thakbe."
    await q.edit_message_text(text, reply_markup=home_keyboard(), parse_mode="Markdown")


# ---------------------------------------------------------------------------
# Checkout — driven by context.user_data["checkout_step"] (no ConversationHandler,
# so menu/cart callbacks keep working outside checkout)
# ---------------------------------------------------------------------------
async def checkout_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    # Off hoye jawa item cart e thakle soriye din, customer ke janiye.
    cart = get_cart(context)
    dropped = [dish_by_id(int(k)) for k in list(cart) if not is_available(int(k))]
    for k in list(cart):
        if not is_available(int(k)):
            cart.pop(k, None)
    if dropped:
        names = ", ".join(m["name"] for m in dropped if m)
        await q.answer(f"⛔ {names} ekhon available na — cart theke sorano hoyeche.", show_alert=True)
    items = cart_items(context)
    if not items:
        await q.edit_message_text("🛒 Cart khali — age menu theke kichu add korun.", reply_markup=home_keyboard())
        return
    bill = calc_bill(items)
    if bill["subtotal"] < RESTAURANT["min_order"]:
        await q.edit_message_text(
            f"⚠️ Minimum order ৳{RESTAURANT['min_order']}. Apnar subtotal ৳{bill['subtotal']} — "
            f"aro ৳{RESTAURANT['min_order'] - bill['subtotal']} add korun.",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("🍽️ Menu", callback_data="menu")]]),
        )
        return
    context.user_data["checkout"] = {}
    context.user_data["checkout_step"] = "name"
    await q.edit_message_text(
        "✅ *Checkout*\n\n"
        "⚠️ Ekhon restaurant bondho — eta *test/demo order* hobe.\n\n"
        "Apnar *nam* ta likhun:\n"
        "(_/cancel likhle checkout bondho hobe_)",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("❌ Cancel", callback_data="cancel_checkout")]]),
        parse_mode="Markdown",
    )


async def handle_checkout_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Plain-text replies during checkout (name / phone / address)."""
    step = context.user_data.get("checkout_step")
    if not step:
        return False
    text = (update.message.text or "").strip()
    checkout = context.user_data.setdefault("checkout", {})

    if step == "name":
        if len(text) < 2:
            await update.message.reply_text("Nam ta ektu boro kore likhun, please.")
            return True
        checkout["name"] = text
        context.user_data["checkout_step"] = "phone"
        await update.message.reply_text("📱 Apnar *phone number* ta din (jemon: 01989xxxxxx):", parse_mode="Markdown")
        return True

    if step == "phone":
        digits = "".join(c for c in text if c.isdigit())
        if len(digits) < 11:
            await update.message.reply_text("Phone number ta thik moto din — kompokkhe 11 digit hote hobe.")
            return True
        checkout["phone"] = text
        context.user_data["checkout_step"] = "address"
        await update.message.reply_text("📍 *Delivery address* ta likhun (area, house, road):", parse_mode="Markdown")
        return True

    if step == "address":
        if len(text) < 5:
            await update.message.reply_text("Address ta ektu details e likhun, please.")
            return True
        checkout["address"] = text
        context.user_data["checkout_step"] = "payment"
        keyboard = [
            [InlineKeyboardButton("💵 Cash on Delivery", callback_data="pay:cod")],
            [InlineKeyboardButton("📱 bKash", callback_data="pay:bkash")],
            [InlineKeyboardButton("❌ Cancel", callback_data="cancel_checkout")],
        ]
        await update.message.reply_text(
            "💳 *Payment method* beche nin:\n\n"
            "Order dewar por owner apnake call kore confirm korben.\n"
            "bKash hole 01989999898 e direct payment, ba 01638032868 e Send Money korun — payment kore TrxID ta bot e pathaben.\n"

            "Cash on Delivery hole delivery er somoy taka diben.",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown",
        )
        return True

    return False


async def payment_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE, key: str):
    q = update.callback_query
    await q.answer()
    if context.user_data.get("checkout_step") != "payment":
        await q.edit_message_text("Checkout sesh hoye geche. /start diye abar shuru korun.", reply_markup=home_keyboard())
        return
    checkout = context.user_data.setdefault("checkout", {})
    checkout["payment"] = PAYMENTS.get(key, "Cash on Delivery")
    context.user_data["checkout_step"] = "confirm"
    bill = calc_bill(cart_items(context))
    text = (
        "🧾 *Order confirm korun:*\n\n"
        f"👤 Nam: {checkout.get('name')}\n"
        f"📱 Phone: {checkout.get('phone')}\n"
        f"📍 Address: {checkout.get('address')}\n"
        f"💳 Payment: {checkout.get('payment')}\n\n"
        + bill_text(bill)
        + "\n\n⚠️ Ekhon restaurant bondho — eta test/demo order."
    )
    keyboard = [
        [InlineKeyboardButton("✅ Confirm Order", callback_data="confirm:yes")],
        [InlineKeyboardButton("❌ Cancel", callback_data="cancel_checkout")],
    ]
    await q.edit_message_text(text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")


async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()
    if context.user_data.get("checkout_step") != "confirm":
        await q.edit_message_text("Checkout sesh hoye geche. /start diye abar shuru korun.", reply_markup=home_keyboard())
        return
    checkout = context.user_data.get("checkout", {})
    items = cart_items(context)
    # Safety net: checkout er somoy off hoye gele oi item bad din.
    kept, dropped = [], []
    for it in items:
        (kept if is_available(it["id"]) else dropped).append(it)
    items = kept
    if not items:
        await q.edit_message_text(
            "⛔ Cart er item gulo ekhon available na.\n\nOnno dish diye abar order korun.",
            reply_markup=home_keyboard(),
        )
        return
    order, bill = create_order_record(
        context, update,
        checkout.get("name", ""), checkout.get("phone", ""),
        checkout.get("address", ""), checkout.get("payment", "Cash on Delivery"),
        items,
    )
    if not order:
        await q.edit_message_text("Cart khali hoye geche.", reply_markup=home_keyboard())
        return
    order_id = order["id"]

    # Clear cart + checkout state
    context.user_data["cart"] = {}
    context.user_data.pop("checkout_step", None)
    context.user_data.pop("checkout", None)

    wa_link = build_whatsapp_link(order)

    customer_text = (
        f"🎉 *Order peye gechi! (Test/Demo)*\n\n"
        f"⏳ Ekhono confirm hoyni — owner apnake call kore confirm korben.\n"
        f"Call e confirm holei order ta ready hobe.\n\n"
        f"Order ID: `{order_id}`\n"
        f"🕐 {order['time']}\n\n"
        + bill_text(bill)
    )
    if dropped:
        names = ", ".join(dish_by_id(it["id"])["name"] for it in dropped if dish_by_id(it["id"]))
        customer_text += f"\n\n⛔ {names} ekhon available na bole order e aseni."
    customer_text += (
        f"\n\n👤 {order['name']}  •  📱 {order['phone']}\n"
        f"📍 {order['address']}\n"
        f"💳 {order['payment']}\n\n"
        "⚠️ Ekhon restaurant bondho, tai eta asol order na — demo order hisebe save holo. "
        "Khullei asol order neya jabe.\n\n"
        "💳 bKash hole: 01989999898 e direct payment, ba 01638032868 e Send Money korun. Payment kore TrxID ta ekhane pathaben.\n"
        "💵 Cash on Delivery hole: delivery er somoy taka diben.\n\n"
        f"WhatsApp e order ta pathate chaile: [WhatsApp e pathao]({wa_link})"
    )
    await q.edit_message_text(customer_text, reply_markup=home_keyboard(), parse_mode="Markdown", disable_web_page_preview=True)

    # --- Admin notification (shared helper, same text as Mini App orders) ---
    await notify_admin(context, order, q.message.chat_id)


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
    if data == "menu":
        await show_categories(update, context)
        return
    if data == "help":
        await help_cmd(update, context)
        return
    if data == "myorders":
        await show_my_orders(update, context)
        return
    if data.startswith("cat:"):
        # "cat:Heavy Food" or "cat:Heavy Food:2" (pagination page)
        rest = data[4:]
        page = 0
        if ":" in rest:
            name_part, page_part = rest.rsplit(":", 1)
            if page_part.isdigit():
                rest, page = name_part, int(page_part)
        await show_category(update, context, rest, page)
        return
    if data.startswith("dish:"):
        await show_dish(update, context, int(data[5:]))
        return
    if data.startswith("add:") or data.startswith("minus:"):
        dish_id = int(data.split(":", 1)[1])
        if data.startswith("add:") and not is_available(dish_id) and not is_owner(q.from_user):
            await q.answer("Ei item ta ekhon available na.", show_alert=True)
            await show_dish(update, context, dish_id)
            return
        cart = get_cart(context)
        key = str(dish_id)
        if data.startswith("add:"):
            cart[key] = cart.get(key, 0) + 1
        else:
            cart[key] = max(0, cart.get(key, 0) - 1)
            if cart[key] == 0:
                cart.pop(key, None)
        await show_dish(update, context, dish_id)
        return
    if data == "cart":
        await show_cart(update, context)
        return
    if data == "clear":
        context.user_data["cart"] = {}
        await q.answer("Cart clear kora hoyeche.")
        await show_cart(update, context)
        return
    if data == "checkout":
        await checkout_start(update, context)
        return
    if data.startswith("pay:"):
        await payment_chosen(update, context, data[4:])
        return
    if data == "confirm:yes":
        await confirm_order(update, context)
        return
    if data == "cancel_checkout":
        await q.answer()
        context.user_data.pop("checkout_step", None)
        context.user_data.pop("checkout", None)
        await q.edit_message_text("❌ Checkout cancel kora hoyeche. Cart ta roye geche.", reply_markup=home_keyboard())
        return
    if data.startswith("admin_confirm:") or data.startswith("admin_cancel:"):
        # Owner-only: admin notification er button, sudhu owner tap korte parben.
        if not is_owner(update.effective_user):
            await q.answer("Ei button ta sudhu owner er jonno.")
            return
        oid = data.split(":", 1)[1]
        order = ORDERS.get(oid)
        if not order:
            await q.answer("Order ta pawa jayni.")
            return
        confirmed = data.startswith("admin_confirm:")
        order["status"] = "Confirmed — call e confirm hoyeche" if confirmed else "Cancelled by owner"
        await q.answer("Confirm hoyeche." if confirmed else "Cancel hoyeche.")
        try:
            await q.edit_message_text(
                build_admin_text(order) + f"\n\n{'✅ CONFIRMED' if confirmed else '❌ CANCELLED'} — {order['status']}",
                parse_mode="Markdown",
            )
        except Exception:
            pass
        # Customer ke janano
        cid = order.get("customer_chat_id")
        if cid:
            try:
                if confirmed:
                    msg = (
                        f"✅ *Apnar order confirm hoyeche!*\n\n"
                        f"Order ID: `{oid}`\nTotal: ৳{order['bill']['total']}\n"
                        f"Payment: {order['payment']}\n\n"
                    )
                    if order["payment"] == "bKash":
                        msg += ("bKash number: 01989999898 (direct payment) "
                                "ba 01638032868 (Send Money). "
                                "Payment kore TrxID ta ekhane pathaben — jemon: 9HX7AB2C3D. "
                                "Koto taka age dite hobe, seta call e thik kora hobe.")

                    else:
                        msg += "Cash on Delivery — delivery er somoy taka diben."
                    await context.bot.send_message(chat_id=cid, text=msg, parse_mode="Markdown")
                else:
                    await context.bot.send_message(
                        chat_id=cid,
                        text=(f"❌ Apnar order `{oid}` cancel kora hoyeche.\n"
                              "Kono somossa hole WhatsApp korun: +8801989999898"),
                        parse_mode="Markdown",
                    )
            except Exception as exc:
                logger.warning("Could not notify customer %s for order %s: %s", cid, oid, exc)
        return

    await q.answer()


# ---------------------------------------------------------------------------
# Mini App orders — sent with Telegram.WebApp.sendData(JSON.stringify(...))
# Telegram delivers them as a message with web_app_data, in the same chat.
# ---------------------------------------------------------------------------
async def handle_web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    if not msg or not msg.web_app_data:
        return
    try:
        data = json.loads(msg.web_app_data.data)
    except (ValueError, TypeError):
        await msg.reply_text("Order ta pora jayni — Mini App theke abar try korun.")
        return
    if not isinstance(data, dict):
        await msg.reply_text("Ochena format — Mini App theke abar try korun.")
        return

    # --- Owner Panel theke availability update (sudhu owner) ---
    if data.get("type") == "availability":
        if not is_owner(msg.from_user):
            await msg.reply_text("Ei kaj ta sudhu owner er jonno.")
            return
        raw = data.get("unavailable") or []
        try:
            new_off = set(int(x) for x in raw if str(x).isdigit() or isinstance(x, int))
        except (ValueError, TypeError):
            new_off = set()
        new_off = {i for i in new_off if dish_by_id(i) is not None}
        UNAVAILABLE.clear()
        UNAVAILABLE.update(new_off)
        save_unavailable()
        names = ", ".join(dish_by_id(i)["name"] for i in sorted(new_off)) or "kono item"
        await msg.reply_text(
            f"✅ Availability save hoyeche.\n⛔ Off ache ({len(new_off)} ta): {names}\n\n"
            "Bot er menu te ekhuni kaj korbe. Website (Mini App) e dekhte "
            "availability.json upload korte hobe — ami porer sync e kore dibo."
        )
        return

    if data.get("type") != "order":
        await msg.reply_text("Ochena order format — Mini App theke abar try korun.")
        return

    name = str(data.get("name", "")).strip()
    phone = str(data.get("phone", "")).strip()
    address = str(data.get("address", "")).strip()
    payment = str(data.get("payment", "")).strip()
    raw_items = data.get("items") or []

    # Validate like the chat checkout does.
    if len(name) < 2:
        await msg.reply_text("Nam ta likhun, please — Mini App theke abar checkout korun.")
        return
    if len("".join(c for c in phone if c.isdigit())) < 11:
        await msg.reply_text("Phone number ta thik moto din — Mini App theke abar checkout korun.")
        return
    if len(address) < 5:
        await msg.reply_text("Address ta ektu details e likhun — Mini App theke abar checkout korun.")
        return
    if payment not in PAYMENTS.values():
        # Accept the Mini App's keys too (cod / bkash).
        payment = PAYMENTS.get(payment.lower(), "Cash on Delivery")

    # Validate every item against MENU — unknown ids are dropped.
    # Off item o bad jay — customer off item order korte parbe na.
    items = []
    dropped_names = []
    if isinstance(raw_items, list):
        for it in raw_items:
            if not isinstance(it, dict):
                continue
            try:
                dish_id = int(it.get("id", 0))
                qty = max(1, int(it.get("qty", 1)))
            except (ValueError, TypeError):
                continue
            m = dish_by_id(dish_id)
            if m is None:
                continue
            if not is_available(dish_id):
                dropped_names.append(m["name"])
                continue
            items.append({"id": dish_id, "qty": qty})
    if not items:
        await msg.reply_text(
            "⛔ Cart er item gulo ekhon available na — Mini App theke onno dish add kore abar try korun."
        )
        return

    # Minimum order check BEFORE saving anything.
    bill = calc_bill(items)
    if bill["subtotal"] < RESTAURANT["min_order"]:
        await msg.reply_text(
            f"⚠️ Minimum order ৳{RESTAURANT['min_order']}. Apnar subtotal ৳{bill['subtotal']} — "
            f"aro ৳{RESTAURANT['min_order'] - bill['subtotal']} add korun."
        )
        return

    order, bill = create_order_record(context, update, name, phone, address, payment, items)
    if not order:
        await msg.reply_text("Cart khali — Mini App theke dish add kore abar try korun.")
        return

    # Mini App profile: Telegram identity (initData) + saved name/phone/
    # address — stored on the order record and shown in the admin notice.
    tg_user = data.get("tg_user")
    if isinstance(tg_user, dict) and tg_user.get("id"):
        order["tg_profile"] = {
            "id": tg_user.get("id"),
            "username": tg_user.get("username", ""),
            "first_name": tg_user.get("first_name", ""),
            "last_name": tg_user.get("last_name", ""),
        }

    wa_link = build_whatsapp_link(order)
    customer_text = (
        "🎉 *Order peye gechi! (Test/Demo — Mini App)*\n\n"
        "⏳ Ekhono confirm hoyni — owner apnake call kore confirm korben.\n"
        "Call e confirm holei order ta ready hobe.\n\n"
        f"Order ID: `{order['id']}`\n"
        f"🕐 {order['time']}\n\n"
        + bill_text(bill)
    )
    if dropped_names:
        customer_text += f"\n\n⛔ {', '.join(dropped_names)} ekhon available na bole order e aseni."
    customer_text += (
        f"\n\n👤 {order['name']}  •  📱 {order['phone']}\n"
        f"📍 {order['address']}\n"
        f"💳 {order['payment']}\n\n"
        "⚠️ Ekhon restaurant bondho, tai eta asol order na — demo order hisebe save holo. "
        "Khullei asol order neya jabe.\n\n"
        "💳 bKash hole: 01989999898 e direct payment, ba 01638032868 e Send Money korun. Payment kore TrxID ta ekhane pathaben.\n"
        "💵 Cash on Delivery hole: delivery er somoy taka diben.\n\n"
        f"WhatsApp e order ta pathate chaile: [WhatsApp e pathao]({wa_link})"
    )
    await msg.reply_text(
        customer_text, reply_markup=home_keyboard(),
        parse_mode="Markdown", disable_web_page_preview=True,
    )

    # Same admin notification as chat orders.
    await notify_admin(context, order, msg.chat_id)


# ---------------------------------------------------------------------------
# Plain messages (checkout steps, or fallback)
# ---------------------------------------------------------------------------
async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if await handle_checkout_message(update, context):
        return
    # bKash TrxID: confirmed bKash order thakle, 8-12 digit er
    # alphanumeric lekha ke TrxID hisebe dhora hobe, admin ke pathano hobe.
    _txt = (update.message.text or "").strip()
    if re.fullmatch(r"[A-Za-z0-9]{8,12}", _txt or ""):
        _mine = [o for o in ORDERS.values()
                 if o.get("customer_chat_id") == update.effective_chat.id
                 and o.get("payment") == "bKash"
                 and o.get("status", "").startswith("Confirmed")
                 and not o.get("trxid")]
        if _mine:
            _o = _mine[-1]
            _o["trxid"] = _txt.upper()
            _o["status"] = "Confirmed — TrxID peye gechi"
            await update.message.reply_text(
                f"✅ TrxID peye gechi: `{_txt.upper()}`\nOrder {_o['id']} er payment check kora hobe.",
                parse_mode="Markdown",
            )
            if ADMIN_CHAT_ID:
                try:
                    await context.bot.send_message(
                        chat_id=int(ADMIN_CHAT_ID),
                        text=(f"💳 *Payment TrxID — {_o['id']}*\n"
                              f"TrxID: `{_txt.upper()}`\n"
                              f"Customer: {_o['name']} ({_o['phone']})\n"
                              f"Total: ৳{_o['bill']['total']} ({_o['payment']})"),
                        parse_mode="Markdown",
                    )
                except Exception:
                    pass
            return
    await update.message.reply_text(
        "Menu dekhte /start din, ba niche theke Menu dekhun e tap korun.",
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
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("cart", cart_cmd))
    app.add_handler(CommandHandler("myid", myid_cmd))
    # Owner-only availability commands — public list e nei, owner nije likhben.
    app.add_handler(CommandHandler("off", off_cmd))
    app.add_handler(CommandHandler("on", on_cmd))
    app.add_handler(CommandHandler("unavailable", unavailable_cmd))
    app.add_handler(CommandHandler("cancel", cancel_cmd))
    app.add_handler(CallbackQueryHandler(on_callback))
    # Mini App orders arrive as web_app_data messages — before the generic
    # text handler, so they are never swallowed by on_message().
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, handle_web_app_data))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    logger.info("Tahnur Nuraiz bot cholche... (admin username @%s)", ADMIN_USERNAME)
    app.run_polling()


if __name__ == "__main__":
    main()
