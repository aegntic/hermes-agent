#!/bin/bash
# Telegram Mini App Menu Button Registration
# Usage: ./tg-setup-miniapp.sh https://your-domain.com/api/tg/serve

BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-8797513938:AAHFLeW-8nQu8qtekAKibriifcIKmL1B2yE}"
MINI_APP_URL="${1:-https://your-domain.com/api/tg/serve}"

echo "Setting menu button to: $MINI_APP_URL"

curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/setChatMenuButton" \
  -H "Content-Type: application/json" \
  -d "{\"menu_button\": {\"type\": \"web_app\", \"text\": \"📊 Dashboard\", \"web_app\": {\"url\": \"${MINI_APP_URL}\"}}}"

echo ""
echo ""
echo "Verifying..."
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getChatMenuButton" | python3 -m json.tool 2>/dev/null || \
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getChatMenuButton"
