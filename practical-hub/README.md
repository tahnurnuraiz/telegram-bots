# Practical Hub - By TahNur Nuraiz — Telegram Bot + Mini App

Telegram bot diye academic service er request neyar system. Customer Telegram
er vitorei practical khata / assignment / lab report er request pathabe —
alada app download korte hobe na, sudhu Telegram app ta lagbe.

> ⚠️ **Eta restaurant bot NA.** Eta alada service, alada bot, alada token.
> Tahnur Nuraiz restaurant bot (`tahnur-nuraiz-telegram-bot/`) er sathe
> guliye felba na — oi folder e kichu change kora hoyni.

- 📘 Facebook page: https://www.facebook.com/Tahnurnuraiz.practicalhub
  (page_id 133423113522569, username Tahnurnuraiz.practicalhub, followers 206)
- 📚 Services: Practical Khata, Assignment, Lab Report / Practical, Onno Kaj
- 🎓 Level: HSC, Medical, Honours, Onno — Biology, Physics, Chemistry ityadi
- 💰 **Price: kono fixed price nei.** Prottek kaj er price subject / page /
  deadline dekhe owner confirm korben. Bot ba Mini App e kothao ৳ amount
  lekha nei — eta ichcha korei, karon page e kono price list nei.

Page study er details: `PRACTICAL_HUB_STUDY.md` dekho (7 Dec 2026, Facebook
Pages API theke verified).

## Features

- `/start` — welcome + bio, button: Mini App (URL set thakle) / Services dekhun / Request korun / Amar Request / Help
- `/services` — 4 ta service, prottek tar Bangla description
- `/order` — request flow: nam → phone → service (button) → subject →
  level (button: HSC / Medical / Honours / Onno) → topic → page/quantity →
  deadline → instructions (text, chobi ba document o pathano jay) → confirm
- Confirm korle request ID `PH-xxxxxx` (6 digit) toiri hoy, customer ke
  summary jay, ar admin ke formatted notification jay (accept / cancel button soho)
- `/myrequests` — session er request gulo (in-memory) dekhay
- `/myid` — nijer Telegram chat id dekhay, owner-only (public command list e nei)
- `/cancel` — request flow cancel kore
- `/help` — kivabe request korbo
- Mini App (`mini_app.html`) theke request o bot e ase — chat request er motoi
  handle hoy (request ID, customer reply, admin notification)

## Bot ta age theke banano ache?

Na — ei bot ta **notun kore khulte hobe**. BotFather e ekhono kono Practical
Hub bot khola hoyni.

## 1. BotFather e notun bot khola

1. Telegram e `@BotFather` khulo (blue tick wala official ta).
2. `/newbot` pathao → nam dao `Practical Hub` → username dao.
   Username er seshe `bot` thaktei hobe, jemon `practicalhub_bot`.
   ⚠️ Username ta age theke neya thakte pare — tokhon BotFather onno nam
   chaibe. Alternative: `practical_hub_bot`, `practicalhub_bd_bot`,
   `tahnurnuraiz_practicalhub_bot`, `ph_by_tahnurnuraiz_bot`.
   Je username ta pabe, setai bot er asol username hobe.
3. BotFather je token dibe, seta **kauke chat e pathaba na, code e likhba na**.
   Token ta sudhu env var / Secure Vault / hosting er secret hisebe diba.
   ⚠️ **Restaurant bot er token ekhane use korba na** — seta
   `@TahNurNuraiz_bot` er token, ei bot e dile cholbe na.

## 2. Token Secure Vault e save kora

Restaurant bot er token jemon Secure Vault er `custom.telegram-bot-api`
connector e save ache, temni ei **notun bot er token o alada vabe save
korte hobe** — kokhono chat e ba code e likhba na. Token save korar por
`start_bot.py` launcher diye bot chalano jabe (niche section 3 dekho).

## 3. Local e chalano (Muse VM)

```bash
cd practical-hub-telegram-bot
nohup python3 start_bot.py > /tmp/practical-hub-bot.log 2>&1 &
```

`start_bot.py` age `TELEGRAM_BOT_TOKEN` env var khuje — set kora thakle
setai use kore. Na thakle Secure Vault er connector theke surrogate neyar
chesta kore, kintu mone rakho: oi connector e ekhon **restaurant bot er
token** ache, tai notun bot er token env var e dite hobe:

```bash
cd practical-hub-telegram-bot
export TELEGRAM_BOT_TOKEN="notun-bot-er-token"
nohup python3 start_bot.py > /tmp/practical-hub-bot.log 2>&1 &
```

VM restart hole bot bondho hoye jabe — tokhon abar launcher diye chalu koro,
notun token lagbe na (env var / Vault theke asbe).

```bash
tail -f /tmp/practical-hub-bot.log   # "Practical Hub bot cholche..." dekhle bot cholche
```

## 3b. Onno computer / hosting e chalano (token nije bosate hobe)

```bash
cd practical-hub-telegram-bot
pip install -r requirements.txt

# Linux / macOS
export TELEGRAM_BOT_TOKEN="tomar-token-ekhane"
export ADMIN_CHAT_ID="tomar-chat-id"
export ADMIN_USERNAME="TahNur_Nuraiz"
export MINI_APP_URL="https://tomar-miniapp-url/"

# Windows (PowerShell)
# $env:TELEGRAM_BOT_TOKEN="tomar-token-ekhane"
# $env:ADMIN_CHAT_ID="tomar-chat-id"

python bot.py
```

Bot cholle Telegram e bot er username khule `/start` dao.

> Token chara `python bot.py` chalale error dibe:
> `ERROR: TELEGRAM_BOT_TOKEN env var set kora hoyni.`
> Eta ichcha korei — token code e hardcode kora nisedh.

## 4. ADMIN_CHAT_ID kivabe pabo? (request notification er jonno)

Bot API sudhu `@username` diye message pathate pare na — numeric chat id lage.

1. Bot ta local / hosting e chalu koro.
2. Owner (Nurullah) Telegram e bot ke `/start` diye tarpor `/myid` pathabe.
3. Bot je Chat ID dibe (jemon `123456789`), seta `ADMIN_CHAT_ID` env var e bosao,
   tarpor bot ta restart koro.
4. Tarpor theke prottek notun request er notification oi chat e jabe.

`ADMIN_CHAT_ID` set na thakle request hariye jabe na — request save hobe,
customer ke request ID deya hobe, ar customer ke janano hobe je admin
notification ekhono set kora hoyni. `ADMIN_USERNAME` (default `TahNur_Nuraiz`)
sudhu display er jonno fallback.

## 5. Free hosting — Render / Railway (bot 24/7 cholbe)

Local PC bondho korle bot o bondho hoye jabe. Tai hosting e dite hoy.
Free tier e Render sobcheye soja:

**Render (free Web Service na — Background Worker):**
1. Ei folder ta GitHub e push koro (token chara — `.env` push korba na).
2. Render → New → Background Worker → repo connect koro.
3. Build Command: `pip install -r requirements.txt`
4. Start Command: `python bot.py`
5. Environment → `TELEGRAM_BOT_TOKEN`, `ADMIN_CHAT_ID`, `ADMIN_USERNAME`,
   `MINI_APP_URL` add koro.
6. Deploy. Log e `Practical Hub bot cholche...` dekhlei bujhba cholche.

> Render free tier e inactivity te worker ghumate pare. Bot er jonno
> Railway / ekta choto VPS o use kora jay — same env var, same `python bot.py`.

**Railway:**
1. Railway → New Project → Deploy from GitHub repo.
2. Variables e `TELEGRAM_BOT_TOKEN`, `ADMIN_CHAT_ID`, `MINI_APP_URL` add koro.
3. Start command `python bot.py` set koro (Railway nijei `requirements.txt` dekhe install kore).

Telegram er Dec 2026 update e free Serverless hosting er kotha bola hoyeche
(BotFather diye deploy), kintu launch date ekhono deyni, service chalu hoyni
— tai ekhon Render / Railway-i vorosa. (Mini App er profile er jonno
Serverless lagbe na — CloudStorage use kora hoyeche, section 6 dekho.)

## 6. Mini App (`mini_app.html`) — set koro

`mini_app.html` ekta standalone, mobile-first Mini App: Telegram WebApp SDK,
**deep teal / green + warm cream + gold** academic theme (restaurant er
cream/pink food theme theke alada), hero, services cards (Practical Khata /
Assignment / Lab Report / Onno Kaj), 3-step "Kivabe kaj korbe", 7-prompts
lead magnet card (Facebook post er link — kono fake prompt list nei),
request form (nam / phone / service / subject / level / topic / page /
deadline / instruction), profile (CloudStorage), ar contact footer
(Facebook page, WhatsApp, Telegram owner). Confirm korle request ta
`Telegram.WebApp.sendData()` diye bot ke JSON hisebe jay, ar bot seta chat
request er motoi handle kore (request ID, customer reply, admin notification).
Telegram er baire khulle WhatsApp / Facebook fallback dekhay. File e kono
token nai, kono server lagbe na — ekta matro static HTML file.

### Mini App host kora — free static hosting (public HTTPS URL lagbei)

Mini App Telegram er vitore khulbe — tai `mini_app.html` er ekta public
HTTPS link lagbe. BotFather e oi link tai Web App URL hisebe dite hoy.
Local file (`file://`) ba `http://` link Mini App hisebe cholbe na.

**Option A — GitHub Pages (soja, free):**
1. GitHub e ekta public repo khulo (jemon `practical-hub-miniapp`).
2. `mini_app.html` ke repo te `index.html` nam e upload koro (root e).
3. Repo → Settings → Pages → Source: Deploy from a branch → branch `main`, folder `/ (root)` → Save.
4. URL hobe: `https://<tomar-github-username>.github.io/practical-hub-miniapp/`

**Option B — Cloudflare Pages (free):**
1. Cloudflare dashboard → Workers & Pages → Create → Pages → Upload assets.
2. Project nam dao (jemon `practical-hub`), `mini_app.html` ke `index.html` nam e upload koro.
3. URL hobe: `https://practical-hub.pages.dev/`

**Option C — Netlify Drop (sobcheye soja, kono account setup charai pray):**
1. `app.netlify.com/drop` khulo, `mini_app.html` ke `index.html` nam e
   ekta folder e rekhe folder ta drag-and-drop koro.
2. URL hobe: `https://<random-name>.netlify.app/` (nam bodle neya jay).

URL peye gele:
1. `MINI_APP_URL` env var e oi URL ta bosiye bot ta restart koro
   (bot.py te default khali — env var na dile bot e Mini App button
   dekhanoi hobe na).
2. BotFather e:
   ```
   /setdomain → bot select koro (notun Practical Hub bot) → hosting er domain dao
   (jemon: practical-hub.pages.dev — sudhu domain, https:// chara)
   /newapp → bot select koro → title: Practical Hub
   → description: Practical khata, assignment ar lab report — instruction pathan
   → photo: logo (logo toiri hole, 640x640)
   → Web App URL: hosting er URL → Short Name: request
   /setmenubutton → bot select koro → Web App URL dao → button text: Open Request
   ```
   Bot er `/start` e "📱 Mini App — Request korun" button o ache — oi button o
   `MINI_APP_URL` tai khole.

Mini App sudhu Telegram user der jonnoi — jader Telegram nai, tader Facebook
page / WhatsApp link dite hobe.

### Sign-up / Profile — Telegram sign-up, alada sign-up na

Mini App e **alada kore sign-up korte hoy na.**
Kivabe kaj kore:

- **Identity = Telegram identity.** Mini App Telegram er vitore khulle
  `Telegram.WebApp.initData` theke user er Telegram id, first name,
  username auto pawa jay — etai tar porichoy. Kono password, email, OTP nai.
- **Profile form:** Mini App e "👤 Amar Profile" section ache — nam, phone.
  Ekbar dile **Telegram WebApp CloudStorage** e save hoy
  (`Telegram.WebApp.CloudStorage.setItem`, key `ph_profile`). Eta Telegram
  er storage, kono alada server / database lagbe na. Porer bar Mini App
  khulle `getItem` diye auto load hoy — ar likhte hoy na. Telegram er baire
  (normal browser e) khulle browser er localStorage fallback hisebe kaj kore.
- **Request er sathe profile jay:** Confirm korle nam/phone + Telegram
  identity (`tg_user`) `sendData` diye bot e jay. Bot er `web_app_data`
  handler request record e profile ta save kore, ar admin notification e
  dekha jay ("Telegram profile: <nam> (@username) — tg id: ...").
- Bot e alada `/profile` ba `/signup` command nai — Mini App er profile tai
  enough, tai dorkar pore ni.

### Telegram Serverless — ekhono use kora jabe na

Telegram 2 Dec 2026 e announce koreche bot ar Mini App er jonno free
Serverless cloud (storage, database, server — BotFather diye deploy). Kintu
**launch date ekhono deyni, service ta ekhono chalu hoyni** — tai ekhon
Serverless use kora jabe na. Ekhon CloudStorage + bot `sendData` diyei
profile/request kora hoyeche, kono server chara. Serverless launch hole pore
oi dike migrate kora jabe — Mini App er profile/request format tokhon o eki
thakbe.

## Jader Telegram nai, tader access

Telegram bot Telegram chara khole na. Tader jonno:

- Browser e `web.telegram.org` e login kore bot khola (account lagbei, app lagbe na), **ba**
- Facebook page (https://www.facebook.com/Tahnurnuraiz.practicalhub) e message
  diye request pathano.

## TODO — owner ke confirm korte hobe

Bot / Mini App e ja invent kora hoyni, segulo owner er kache theke janlei
bosano jabe:

1. **WhatsApp number** — ei page er jonno +8801989999898 use kora jabe?
   Page e kono number nei; Mini App e number ta "(confirm kora hoyni)" lekha ache.
2. **Price rule** — price kivabe thik hobe? Per page? Per assignment?
   Kono fixed rate thakle seta janale bot / Mini App e bosano jabe.
   Ekhon niyom: kaj dekhe owner price confirm korben.
3. **Subjects / classes** — HSC, Medical, Honours chara ar kon class /
   subject neya hoy? (Jemon: SSC, Degree, Masters, English version?)
4. **Delivery mode** — kaj ta customer ke kivabe deya hobe? Soft copy
   (PDF / photo), hate lekha khata scan kore, naki hate hate?
   Ar koto dine delivery hobe — kono standard turnaround ache kina?
5. **Logo** — bot er profile pic ar Mini App er jonno ekta logo lagbe
   (setup_bot.py te profile photo step ekhono khali ache).

## File gulo

| File | Kaj |
|---|---|
| `bot.py` | Sob code — services, request flow, admin notify, Mini App request handler |
| `mini_app.html` | Mini App — standalone static HTML (kono server lagbe na), Telegram WebApp SDK, services, 3-step, 7-prompts lead magnet, request form, profile (CloudStorage), `sendData` diye request pathay |
| `mini_app_demo.html` | `mini_app.html` er copy — Telegram er baire preview korar jonno |
| `PRACTICAL_HUB_STUDY.md` | Page study — verified facts, insights, posts, gaps, improvement suggestions |
| `setup_bot.py` | BotFather kaj API diye — nam, description, commands, settings |
| `start_bot.py` | Launcher — token env var / Secure Vault theke niye `bot.py` chalay |
| `requirements.txt` | `python-telegram-bot>=21.0,<22` |
| `.env.example` | Env var er nam gulo (kono real token nai) |
| `README.md` | Ei file |

## Test

```bash
python -m py_compile bot.py
```
