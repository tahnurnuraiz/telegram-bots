# Tahnur Nuraiz Bot — BotFather Setup Pack (sajano)

Bot code ready: `bot.py`, `requirements.txt`, `README.md`
Profile pic: `media-generation-tahnur-nuraiz-bot-profile-0-2259579e-16ee-431a-8428-64ef71e088f2.webp`
Cover pic: `media-generation-tahnur-nuraiz-cover-0-bcf93940-79b9-4cc9-9929-4345ba0d0846.webp`

Bot username: @TahNur_Nuraiz
Admin username: @TahNur_Nuraiz (order notification er jonno bot e /myid diye Chat ID nite hobe, README er section 3 dekho)
Restaurant: temporarily closed since 6 Dec 2026 — bot e closed notice ache, test/demo order cholbe.

## 1. Profile pic (cover pic er bodle bot e etai dekhabe)

Telegram bot er kono alada cover pic hoy na, profile pic tai cover er kaj kore.
BotFather e:

```
/setuserpic
```

1. Bot select koro: @TahNur_Nuraiz
2. Ei file ta pathao: `media-generation-tahnur-nuraiz-bot-profile-0-2259579e-16ee-431a-8428-64ef71e088f2.webp`
3. Square 640x640 er jonno eta ready.

Cover pic ta Mini App / Facebook post / website banner hisebe use koro:
`media-generation-tahnur-nuraiz-cover-0-bcf93940-79b9-4cc9-9929-4345ba0d0846.webp`

## 2. Bot er nam

```
/setname
```
Bot select koro, tarpor likho:
```
Tahnur Nuraiz
```

## 3. Description (profile er niche dekhabe, max 512 char)

```
/setdescription
```
Bot select koro, tarpor ei lekha ta copy-paste koro:
```
Tahnur Nuraiz — Ghorer swader Bangla khabar, Shonir Akhra, Dhaka.

Menu dekho, cart e add koro, checkout koro — sob Telegram er vitorei. Kacchi Biryani, Beef Tehari, Shorshe Ilish, Rui Mach, Beef Bhuna ar aro onek kichu.

Offer: 600+ takar order e 15% discount. Delivery fee 40 taka, 1000+ hole free delivery. Payment: Cash on Delivery / bKash / Nagad. WhatsApp: +8801989999898
```

## 4. About text (search e nam er niche dekhabe)

```
/setabouttext
```
```
Bangla khabar order koro Telegram ei — Kacchi, Tehari, Ilish, Beef Bhuna. 600+ e 15% off.
```

## 5. Commands (menu te / likhle dekhabe)

```
/setcommands
```
Bot select koro, tarpor ei list ta copy-paste koro:
```
start - Bot chalu koro, menu dekho
menu - Menu dekho
cart - Amar cart dekho
myid - Amar Telegram Chat ID dekho
cancel - Checkout cancel koro
help - Kivabe order korbo?
```

## 6. Bot permission — ki on/off rakhba

BotFather e `/mybots` → @TahNur_Nuraiz select koro → `Bot Settings`:

- **Group Privacy: ON (default, evabei rakho)**
  Bot sudhu private chat e order nibe, group er onno manusher message porbe na. Eta safe.
- **Allow Groups: ON rakho**
  Tahole pore chaile bot ke kitchen / order group e add korte parba. Add korar somoy bot ke group e Admin banale order notification group e jabe.
- **Inline Mode: OFF rakho**
  Ekhon inline dorkar nai. Pore chaile `/setinline` diye on kora jabe.
- **Payments: ekhon kichu korte hobe na**
  Food er jonno Telegram Stars use kora jay na. Cash on Delivery / bKash / Nagad diyei cholbe, bot e setai ache.

## 7. Menu button / Mini App (pore, ichcha hole)

```
/newapp
```
Title: `Tahnur Nuraiz Menu`
Description: `Digital restaurant menu`
Photo: profile pic ta dao (640x640)
Web App URL: tomar Muse website er link
Short Name: `menu`

Tarpor:
```
/setmenubutton
```
URL: website er link, button text: `Open Menu`

```
/setdomain
```
Domain: `muse.ai`

## 8. Bot chalano (live korar age)

```bash
cd tahnur-nuraiz-telegram-bot
pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="..."
export ADMIN_CHAT_ID="..."
export ADMIN_USERNAME="TahNur_Nuraiz"
python bot.py
```

Tarpor Telegram e @TahNur_Nuraiz khule `/start` dao, tarpor `/myid` dao — je Chat ID asbe seta `ADMIN_CHAT_ID` e bosiye bot restart koro. Tokhon theke order tomar kache asbe.
