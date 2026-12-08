# Tahnur Nuraiz — Telegram Ordering Bot

Telegram bot diye order neyar system. Customer Telegram er vitorei menu dekhbe,
cart e add korbe, checkout korbe. Alada app download korte hobe na — sudhu
Telegram app ta lagbe. Jader Telegram nai, tader jonno website / WhatsApp link
tai best (README er seshe dekho).

> ⚠️ **Ekhon restaurant bondho** (temporarily closed since 6 Dec 2026).
> Bot e ei notice ta dekhano hoy, kintu test/demo order flow ta khola thake —
> khullei asol order neya jabe. Kono code change lagbe na, sudhu bot er
> `/start` message er closed-notice line ta tokhon soriye nilei hobe.

- 📍 Shonir Akhra, Dhaka
- 📱 WhatsApp: +8801989999898
- 🎁 Offer: 15% discount on orders of ৳600 or more
- 🚚 Delivery fee ৳40, free delivery when (subtotal − discount) ≥ ৳1000
- 💰 Minimum order ৳150

Menu, price ar billing — sob asol printed menu theke neya (2026-12-07):
`full_menu.json` e **235 ta item, 16 ta category** (Heavy Food, Meat &
Chicken, Fish Item, Egg Item, Mashed Item, Fried & Stir-Fry, Curry,
Shak/Parsley, Rice & Bread, Lentils, Snacks, Snacks and Side, Desserts,
Pickle & Chutney, Water & Drinks, Others). `FULL_MENU.md` te sob item er
readable list ache, ar upore purono 12-dish menu er sathe conflicts er table
ache — purono dam (Kacchi 320, Chicken Biryani 250, Beef Tehari 280 ityadi)
ar nei, printed menu er dam tai ekhon authoritative. Billing rule ager
motoi: 15% discount 600+ e, delivery ৳40, subtotal minus discount 1000+
hole delivery FREE, minimum order ৳150.

## Features

- `/start` — welcome + closed notice, button: Mini App / Menu dekhun / Amar Cart / Order status / Help
- Menu by category (235 ta item, 16 ta category — boro category gulo 20 ta kore page e dekha jay, Telegram er 100-button limit er jonno), prottek dish e nam, dam (৳), ➕/➖ quantity
- Cart — subtotal, 15% discount (600+), delivery fee, total (app.py er moto)
- Checkout — nam → phone → address → payment (Cash on Delivery / bKash / Nagad) → confirm
- Confirm korle order ID `TN-xxxxxx` (6 digit) toiri hoy, customer ke summary
  jay, ar admin ke formatted notification jay
- `/myid` — nijer Telegram chat id dekhay (admin set korte lagbe)
- `/cancel` — checkout cancel kore (cart thake)
- `/menu`, `/cart`, `/help`

## Bot ta age theke banano ache?

Ha — BotFather e bot ta age thekei khola ache, username `@TahNurNuraiz_bot`
(owner er personal username `@TahNur_Nuraiz` — bot ar owner alada).
Ei code ta oi bot er pichone chalate hobe. Token ta ekhane kothao likha nai.

## 1. BotFather e bot khola (jodi notun kore khulte hoy)

1. Telegram e `@BotFather` khulo (blue tick wala official ta).
2. `/newbot` pathao → nam dao `Tahnur Nuraiz` → username dao (jemon `tahnurnuraiz_bot`, seshe `bot` thaktei hobe).
3. BotFather je token dibe, seta **kauke chat e pathaba na, code e likhba na**.
   Token ta sudhu env var / hosting er secret hisebe diba.

## 2. Local e chalano (Muse VM)

Token ekhon Secure Vault er `custom.telegram-bot-api` connector e save ache — kono file e token nei. Bot shudhu launcher diye chalu koro, `bot.py` direct chalabe na:

```bash
cd tahnur-nuraiz-telegram-bot
nohup python3 start_bot.py > /tmp/tahnur-bot.log 2>&1 &
```

`start_bot.py` authd theke ekta surrogate niye `TELEGRAM_BOT_TOKEN` env var hishebe `bot.py` ke dey (surrogate shudhu oi process er memory te thake). VM restart hole bot bondho hoye jabe — tokhon abar launcher diye chalu koro, notun token lagbe na.

```bash
tail -f /tmp/tahnur-bot.log   # "Tahnur Nuraiz bot cholche..." + getUpdates 200 dekhle bot cholche
```

## 2b. Onno computer / hosting e chalano (token nije bosate hobe)

```bash
cd tahnur-nuraiz-telegram-bot
pip install -r requirements.txt

# Linux / macOS
export TELEGRAM_BOT_TOKEN="tomar-token-ekhane"
export ADMIN_CHAT_ID="tomar-chat-id"
export ADMIN_USERNAME="TahNur_Nuraiz"

# Windows (PowerShell)
# $env:TELEGRAM_BOT_TOKEN="tomar-token-ekhane"
# $env:ADMIN_CHAT_ID="tomar-chat-id"

python bot.py
```

Bot cholle Telegram e `@TahNurNuraiz_bot` khule `/start` dao.

> Token chara `python bot.py` chalale error dibe:
> `ERROR: TELEGRAM_BOT_TOKEN env var set kora hoyni.`
> Eta ichcha korei — token code e hardcode kora nisedh.

## 3. ADMIN_CHAT_ID kivabe pabo? (order notification er jonno)

Bot API sudhu `@username` diye message pathate pare na — numeric chat id lage.

1. Bot ta local / hosting e chalu koro.
2. Owner (Nurullah) Telegram e bot ke `/start` diye tarpor `/myid` pathabe.
3. Bot je Chat ID dibe (jemon `123456789`), seta `ADMIN_CHAT_ID` env var e bosao,
   tarpor bot ta restart koro.
4. Tarpor theke prottek confirm order er notification oi chat e jabe.

`ADMIN_CHAT_ID` set na thakle order hariye jabe na — order save hobe, customer
ke order ID ar WhatsApp link deya hobe, ar customer ke janano hobe je admin
notification ekhono set kora hoyni. `ADMIN_USERNAME` (default `TahNur_Nuraiz`)
sudhu display er jonno fallback.

## 4. Free hosting — Render / Railway (bot 24/7 cholbe)

Local PC bondho korle bot o bondho hoye jabe. Tai hosting e dite hoy.
Free tier e Render sobcheye soja:

**Render (free Web Service na — Background Worker):**
1. Ei folder ta GitHub e push koro (token chara — `.env` push korba na).
2. Render → New → Background Worker → repo connect koro.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `python bot.py`
5. Environment → `TELEGRAM_BOT_TOKEN`, `ADMIN_CHAT_ID`, `ADMIN_USERNAME` add koro.
6. Deploy. Log e `Tahnur Nuraiz bot cholche...` dekhlei bujhba cholche.

> Render free tier e inactivity te worker ghumate pare. Bot er jonno
> Railway / ekta choto VPS o use kora jay — same env var, same `python bot.py`.

**Railway:**
1. Railway → New Project → Deploy from GitHub repo.
2. Variables e `TELEGRAM_BOT_TOKEN`, `ADMIN_CHAT_ID` add koro.
3. Start command `python bot.py` set koro (Railway nijei `requirements.txt` dekhe install kore).

Telegram er Dec 2026 update e free Serverless hosting er kotha bola hoyeche
(BotFather diye deploy), kintu launch date ekhono deyni, service chalu hoyni
— tai ekhon Render / Railway-i vorosa. (Mini App er profile er jonno
Serverless lagbe na — CloudStorage use kora hoyeche, section 5 dekho.)

## 5. Mini App (`mini_app.html`) — set koro

`mini_app.html` ekta standalone, mobile-first Mini App: Telegram WebApp SDK,
pink Foodpanda-style header, **asol printed menu er 235 ta dish, 16 ta
category** (bot.py er motoi menu/price/billing), search + category chips,
cart +/-, live total, checkout form (nam / phone / address / Cash on Delivery /
bKash / Nagad). Confirm korle order ta `Telegram.WebApp.sendData()` diye bot ke
JSON hisebe jay, ar bot seta chat order er motoi handle kore (order ID, customer
reply, admin notification). Telegram er baire khulle WhatsApp fallback link
(+8801989999898) dekhay. File e kono token nai, kono server lagbe na — ekta
matro static HTML file.

### ⚠️ Muse link e ar host korbo na — keno

Muse er free link (`muse.ai/s/...`) khulle upore **"Content is user generated
and unverified"** banner ar **"Sign up"** button dekhay. Customer vul bujhbe —
mone korbe site ta verify kora na, ba sign up korte hobe. **Muse er free
link e ei banner sorano jay na** — sorate hole Muse chara hosting lagbe.
Tai Mini App / website ar Muse link e host kora hobe na. `mini_app.html`
hosting-ready standalone file hisebei banano — niche free static hosting e
dile kono Muse banner / sign-up dekhabe na.

### Mini App host kora — free static hosting (public HTTPS URL lagbei)

Mini App Telegram er vitore khulbe — tai `mini_app.html` er ekta public
HTTPS link lagbe. BotFather e oi link tai Web App URL hisebe dite hoy.
Local file (`file://`) ba `http://` link Mini App hisebe cholbe na.

**Option A — GitHub Pages (soja, free):**
1. GitHub e ekta public repo khulo (jemon `tahnur-nuraiz-miniapp`).
2. `mini_app.html` ke repo te `index.html` nam e upload koro (root e).
3. Repo → Settings → Pages → Source: Deploy from a branch → branch `main`, folder `/ (root)` → Save.
4. URL hobe: `https://<tomar-github-username>.github.io/tahnur-nuraiz-miniapp/`

**Option B — Cloudflare Pages (free):**
1. Cloudflare dashboard → Workers & Pages → Create → Pages → Upload assets.
2. Project nam dao (jemon `tahnur-nuraiz`), `mini_app.html` ke `index.html` nam e upload koro.
3. URL hobe: `https://tahnur-nuraiz.pages.dev/`

**Option C — Netlify Drop (sobcheye soja, kono account setup charai pray):**
1. `app.netlify.com/drop` khulo, `mini_app.html` ke `index.html` nam e
   ekta folder e rekhe folder ta drag-and-drop koro.
2. URL hobe: `https://<random-name>.netlify.app/` (nam bodle neya jay).

URL peye gele:
1. `MINI_APP_URL` env var e oi URL ta bosiye bot ta restart koro
   (bot.py te default ekhono purono Muse link — env var diye override koro).
2. BotFather e:
   ```
   /setdomain → bot select koro (@TahNurNuraiz_bot) → hosting er domain dao
   (jemon: tahnur-nuraiz.pages.dev — sudhu domain, https:// chara)
   /newapp → bot select koro → title: Tahnur Nuraiz Menu
   → description: Digital restaurant menu → photo: tahnur-nuraiz-logo.jpg (640x640)
   → Web App URL: hosting er URL → Short Name: menu
   /setmenubutton → bot select koro → Web App URL dao → button text: Open Menu
   ```
   Bot er `/start` e "📱 Mini App — Menu khulo" button o ache — oi button o
   `MINI_APP_URL` tai khole.

Mini App sudhu Telegram user der jonnoi — jader Telegram nai, tader website /
WhatsApp link dite hobe.

### Sign-up / Profile — Telegram sign-up, Muse sign-up na

Mini App e **alada kore sign-up korte hoy na, ar Muse sign-up o lagbe na.**
Kivabe kaj kore:

- **Identity = Telegram identity.** Mini App Telegram er vitore khulle
  `Telegram.WebApp.initData` theke user er Telegram id, first name,
  username auto pawa jay — etai tar porichoy. Kono password, email, OTP nai.
- **Profile form:** Mini App e "👤 Amar Profile" section ache — nam, phone,
  address. Ekbar dile **Telegram WebApp CloudStorage** e save hoy
  (`Telegram.WebApp.CloudStorage.setItem`, key `tn_profile`). Eta Telegram
  er storage, kono alada server / database lagbe na. Porer bar Mini App
  khulle `getItem` diye auto load hoy — ar likhte hoy na. Telegram er baire
  (normal browser e) khulle browser er localStorage fallback hisebe kaj kore.
- **Order er sathe profile jay:** Confirm korle nam/phone/address + Telegram
  identity (`tg_user`) `sendData` diye bot e jay. Bot er `web_app_data`
  handler order record e profile ta save kore, ar admin notification e
  dekha jay ("Telegram profile: <nam> (@username) — tg id: ...").
- Bot e alada `/profile` ba `/signup` command nai — Mini App er profile tai
  enough, tai dorkar pore ni.

### Telegram Serverless — ekhono use kora jabe na

Telegram 2 Dec 2026 e announce koreche bot ar Mini App er jonno free
Serverless cloud (storage, database, server — BotFather diye deploy). Kintu
**launch date ekhono deyni, service ta ekhono chalu hoyni** — tai ekhon
Serverless use kora jabe na. Ekhon CloudStorage + bot `sendData` diyei
profile/sign-up kora hoyeche, kono server chara. Serverless launch hole pore
oi dike migrate kora jabe — Mini App er profile/order format tokhon o eki
thakbe.

## Jader Telegram nai, tader access

Telegram bot Telegram chara khole na. Tader jonno:

- Browser e `web.telegram.org` e login kore bot khola (account lagbei, app lagbe na), **ba**
- Website link (Muse website) / WhatsApp (+8801989999898) / Foodpanda / Foodi / Pathao diye order neya.

## File gulo

| File | Kaj |
|---|---|
| `bot.py` | Sob code — menu (full_menu.json theke load), cart, billing, checkout, admin notify, Mini App order handler |
| `full_menu.json` | Asol printed menu — 235 ta item, 16 ta category, price TK te (authoritative) |
| `FULL_MENU.md` | Full menu er readable list + purono 12-dish menu er sathe conflicts er table |
| `mini_app.html` | Mini App — standalone static HTML (kono server/Muse lagbe na), Telegram WebApp SDK, 235-item menu, cart + checkout, profile (CloudStorage), `sendData` diye order pathay |
| `tahnur-nuraiz-logo.jpg` | Asol T&N logo — cover theke crop kora (640x640), bot er profile pic hisebe use koro |
| `tahnur-nuraiz-menu-cover.jpg` | Full menu cover page (TAHNUR NURAIZ, T&N logo, cherry blossom) |
| `setup_bot.py` | BotFather kaj API diye — nam, description, commands, settings, profile pic |
| `requirements.txt` | `python-telegram-bot>=21.0,<22` |
| `.env.example` | Env var er nam gulo (kono real token nai) |
| `README.md` | Ei file |

## Test

```bash
python -m py_compile bot.py
```
