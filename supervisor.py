#!/usr/bin/env python3
"""Run BOTH Telegram bots in ONE Render free web service.

Why one process manager exists at all:
- Render's free plan gives 750 instance-hours/month. One service running
  24/7 uses ~744h, so it fits. Two separate services would not.
- Render free *web* services must bind 0.0.0.0:$PORT and answer HTTP, or
  Render treats them as failed. (Free *workers* do not need a port, but
  workers are not on the free plan.) So this file runs a tiny health
  server on $PORT and supervises the two bots as subprocesses.
- Render free services sleep after 15 minutes without inbound traffic.
  A keep-alive ping (UptimeRobot, free) hitting / or /health every
  10-14 minutes keeps the service awake. The ping interval is the
  owner's choice — any interval under 15 minutes works.

Bots supervised:
- tahnur-nuraiz  (@TahNurNuraiz_bot)        — token from TN_BOT_TOKEN
- practical-hub  (@practicalhub_bytahnurnuraiz_bot) — token from PH_BOT_TOKEN

Tokens are NEVER in this repo. They are set as secret env vars in the
Render dashboard. If a token env var is missing, that bot is skipped
(with a loud log line) instead of crash-looping; setting the env var
in Render triggers a redeploy, which starts the bot.

Stdlib only — no extra dependencies.
"""

import json
import logging
import os
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PORT = int(os.environ.get("PORT", "10000"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("supervisor")

# Backoff between restarts of a crashed bot (seconds), capped at 60s.
BACKOFF_STEPS = (5, 10, 20, 30, 60)

BOTS = [
    {
        "name": "tahnur-nuraiz",
        "label": "@TahNurNuraiz_bot",
        "dir": os.path.join(HERE, "tahnur-nuraiz"),
        "script": "bot.py",
        "token_env": "TN_BOT_TOKEN",
        "env": {
            "ADMIN_CHAT_ID": os.environ.get("ADMIN_CHAT_ID", "8796333833"),
            "ADMIN_USERNAME": os.environ.get("ADMIN_USERNAME", "TahNur_Nuraiz"),
            "MINI_APP_URL": os.environ.get(
                "MINI_APP_URL", "https://tahnur-nuraiz.vercel.app"
            ),
        },
    },
    {
        "name": "practical-hub",
        "label": "@practicalhub_bytahnurnuraiz_bot",
        "dir": os.path.join(HERE, "practical-hub"),
        "script": "bot.py",
        "token_env": "PH_BOT_TOKEN",
        "env": {
            "ADMIN_CHAT_ID": os.environ.get("ADMIN_CHAT_ID", "8796333833"),
            "ADMIN_USERNAME": os.environ.get("ADMIN_USERNAME", "TahNur_Nuraiz"),
            "MINI_APP_URL": os.environ.get(
                "PH_MINI_APP_URL",
                "https://tahnurnuraiz.github.io/practical-hub-miniapp/",
            ),
        },
    },
]

# Live status, served by the health endpoint.
status = {}
status_lock = threading.Lock()
stopping = threading.Event()


def _set_status(name, **fields):
    with status_lock:
        status.setdefault(name, {}).update(fields)


class _HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):  # noqa: N802 — http.server naming
        if self.path in ("/", "/health"):
            with status_lock:
                payload = {"ok": True, "bots": dict(status)}
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):  # keep the health pings out of the logs
        pass


def run_bot(bot):
    """Spawn one bot; restart it with backoff if it exits. Runs in a thread."""
    name = bot["name"]
    token = os.environ.get(bot["token_env"], "").strip()
    if not token:
        log.error(
            "[%s] %s env var is NOT set — bot will NOT start. "
            "Set it in the Render dashboard (secret) and redeploy.",
            name,
            bot["token_env"],
        )
        _set_status(name, state="disabled", reason=f"{bot['token_env']} not set")
        return

    env = dict(os.environ)
    env["TELEGRAM_BOT_TOKEN"] = token
    # Mirror start_bot.py: a short no_proxy list. Some runtimes export a
    # long no_proxy with bracketed IPv6 entries (e.g. [::1]) that httpx
    # cannot parse as URL patterns, which crashes the bot at startup.
    # The bots only need direct localhost access; api.telegram.org still
    # goes through the proxy when one is configured.
    env["NO_PROXY"] = "localhost,127.0.0.1"
    env["no_proxy"] = "localhost,127.0.0.1"
    env.update(bot["env"])
    # Tokens must never reach the logs; the child prints nothing secret.

    restarts = 0
    while not stopping.is_set():
        log.info("[%s] starting %s ...", name, bot["label"])
        _set_status(name, state="starting", restarts=restarts)
        try:
            proc = subprocess.Popen(
                [sys.executable, bot["script"]],
                cwd=bot["dir"],
                env=env,
                stdout=sys.stdout,
                stderr=sys.stderr,
            )
        except OSError as exc:
            log.error("[%s] could not start: %s", name, exc)
            _set_status(name, state="error", error=str(exc))
            break
        _set_status(name, state="running", pid=proc.pid, restarts=restarts)

        while proc.poll() is None and not stopping.is_set():
            time.sleep(1)

        if stopping.is_set():
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
            _set_status(name, state="stopped")
            return

        code = proc.returncode
        restarts += 1
        delay = BACKOFF_STEPS[min(restarts - 1, len(BACKOFF_STEPS) - 1)]
        log.warning(
            "[%s] exited with code %s — restarting in %ss (restart #%d)",
            name,
            code,
            delay,
            restarts,
        )
        _set_status(name, state="restarting", exit_code=code, restarts=restarts)
        stopping.wait(delay)


def main():
    log.info("supervisor starting — health server on 0.0.0.0:%d", PORT)
    server = ThreadingHTTPServer(("0.0.0.0", PORT), _HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    threads = []
    for bot in BOTS:
        _set_status(bot["name"], state="pending")
        t = threading.Thread(target=run_bot, args=(bot,), daemon=True)
        t.start()
        threads.append(t)

    def _shutdown(signum, _frame):
        log.info("supervisor got signal %s — stopping bots ...", signum)
        stopping.set()

    signal.signal(signal.SIGTERM, _shutdown)
    signal.signal(signal.SIGINT, _shutdown)

    while not stopping.is_set():
        time.sleep(1)

    server.shutdown()
    for t in threads:
        t.join(timeout=15)
    log.info("supervisor stopped")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
