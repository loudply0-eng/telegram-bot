# Telegram Anonymous Chat Bot

A small Python Telegram bot that pairs waiting users and relays text messages between active pairs.

## Requirements

- Python 3.10+
- Dependencies from `requirements.txt`
- A Telegram bot token configured as the `TELEGRAM_BOT_TOKEN` environment variable.

Never put the bot token in source code, Git history, screenshots, or logs.

## Run

```bash
python -m pip install -r requirements.txt
export TELEGRAM_BOT_TOKEN="your-token"
python bot.py
```

On Windows PowerShell:

```powershell
$env:TELEGRAM_BOT_TOKEN = "your-token"
python bot.py
```

The included `Procfile` starts the worker with `python bot.py`; configure `TELEGRAM_BOT_TOKEN` in the hosting provider's secret/environment settings.

## Commands

- `/start` — join the waiting queue and pair with another waiting user.
- `/skip` — leave the waiting queue or end the active pair.

## Current limitations

- Queue and active-pair state are held in memory and are lost on restart.
- This is a minimal text relay, not a production moderation or safety system.
- Run a single worker unless queue state is moved to shared storage and concurrency is coordinated.
- Add abuse reporting, rate limits, privacy controls, and persistence before public deployment.
