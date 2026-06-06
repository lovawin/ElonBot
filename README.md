# Elon Alert Bot

Monitors @elonmusk on X and sends a Telegram message the second he posts.

## Setup

### 1. Get Telegram credentials
- Message @BotFather on Telegram → /newbot → copy your bot token
- Message @userinfobot → copy your chat ID

### 2. Install dependencies
```bash
pip install -r requirements.txt
```
On Termux (Android):
```bash
pkg install python
pip install -r requirements.txt
```

### 3. Run it
```bash
TELEGRAM_BOT_TOKEN="123456:ABC-xxx" \
TELEGRAM_CHAT_ID="987654321" \
python3 elon_alert_bot.py
```

### 4. Run 24/7 with systemd (Linux VPS)
Edit elon-alert-bot.service — replace YOUR_USERNAME, token, and chat ID, then:
```bash
sudo cp elon-alert-bot.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable elon-alert-bot
sudo systemctl start elon-alert-bot
sudo systemctl status elon-alert-bot
```

View live logs:
```bash
journalctl -u elon-alert-bot -f
```

### Termux keep-alive (Android, no VPS)
```bash
termux-wake-lock
python3 elon_alert_bot.py
```
