# Telegram Bots — Tahnur Nuraiz + Practical Hub (24/7 on Render, free)

Both Telegram bots in **one** free Render web service, so they stay online
24/7 without a local computer running.

- **Tahnur Nuraiz** — `@TahNurNuraiz_bot` (restaurant orders, 235-dish menu)
- **Practical Hub** — `@practicalhub_bytahnurnuraiz_bot` (assignment/practical-work requests)

## Why one service, not two

Render's free plan gives **750 instance-hours/month**. One service running
24/7 uses ~744h — it fits. Two services would not. Free *workers* do not
need a web port, but workers are **not** on the free plan, so this repo
uses one free **web** service: `supervisor.py` runs a tiny health server
on `0.0.0.0:$PORT` (`/` and `/health` answer 200 with bot status) and
supervises both bots as subprocesses, restarting any bot that crashes
(with backoff).

## Keep-alive (Render sleeps free services)

A free Render web service sleeps after **15 minutes without inbound
traffic**. A free UptimeRobot monitor pinging the service URL (`/` or
`/health`) every **10–14 minutes** keeps it awake around the clock.
(The 10–14 minute random interval is the owner's choice.)

## Layout

```
supervisor.py            # health server + restarts both bots (stdlib only)
render.yaml              # one free web service; secrets have no values here
requirements.txt         # python-telegram-bot>=21.0,<22 (same as both bots)
tahnur-nuraiz/           # restaurant bot (bot.py, full_menu.json, img/, ...)
practical-hub/           # Practical Hub bot (bot.py, mini_app.html, ...)
```

## Env vars (Render dashboard → Environment)

| Variable | Value / how to fill | Secret? |
|---|---|---|
| `TN_BOT_TOKEN` | Tahnur Nuraiz bot token — **owner types it in Render himself** | Yes |
| `PH_BOT_TOKEN` | Practical Hub bot token — **owner types it in Render himself** | Yes |
| `ADMIN_CHAT_ID` | `8796333833` (already in render.yaml) | No |
| `ADMIN_USERNAME` | `TahNur_Nuraiz` (already in render.yaml) | No |
| `MINI_APP_URL` | `https://tahnur-nuraiz.vercel.app` (already in render.yaml) | No |
| `PH_MINI_APP_URL` | `https://tahnurnuraiz.github.io/practical-hub-miniapp/` (already in render.yaml) | No |

**Tokens are NEVER in this repo.** If a token env var is missing, the
supervisor logs an error and runs the other bot (or just the health
server) instead of crash-looping. Setting the env var in Render triggers
a redeploy, which starts the bot.

## Deploy (Render dashboard — done by the owner)

1. Render → New → Web Service → connect this repo (or use the Blueprint
   from `render.yaml`).
2. Plan: **Free**. Build: `pip install -r requirements.txt`. Start:
   `python supervisor.py` (already in render.yaml).
3. Add `TN_BOT_TOKEN` and `PH_BOT_TOKEN` as secret env vars.
4. Deploy. Check the logs: both bots log `... bot cholche...` and
   `Application started`, and the health endpoint answers 200.
5. Set up the free UptimeRobot monitor (10–14 min interval) on the
   service URL so it never sleeps.
6. Only **after** Render is verified working, stop the local bots
   (they poll with the same tokens — two pollers with one token fight
   each other and updates get lost).

## Things that do NOT persist on Render

Render's filesystem is ephemeral: any file a bot writes is lost on
redeploy/restart.

- Tahnur Nuraiz `unavailable.json` / `availability.json` (changed by the
  owner's `/off` and `/on` commands) reset to the committed copy on each
  deploy. The website database is the source of truth for item
  availability; if a dish is turned off in the bot and Render restarts,
  the bot will show it available again until the owner turns it off
  again. (A future improvement: store availability in the website DB
  or a small hosted database.)

## Local test (maintainer only)

```bash
export TN_BOT_TOKEN=... PH_BOT_TOKEN=...   # real tokens, never committed
export PORT=18099
python supervisor.py
curl http://127.0.0.1:18099/health          # expect 200 + both bots running
```

Do NOT run this test while the live local bots are polling with the same
tokens — stop the test quickly, or the two pollers will conflict.
