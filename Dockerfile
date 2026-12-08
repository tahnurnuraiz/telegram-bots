# Tahnur Nuraiz Telegram bots — Hugging Face Docker Space
# Build: HF builds this automatically when the Space repo is pushed.
# Run: supervisor.py listens on 0.0.0.0:$PORT (HF sets PORT=7860) and
# supervises both bots. Tokens come from Space Secrets (TN_BOT_TOKEN,
# PH_BOT_TOKEN) — never put them in files.
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["python", "supervisor.py"]
