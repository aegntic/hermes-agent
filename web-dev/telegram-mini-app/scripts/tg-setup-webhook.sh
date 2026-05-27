#!/bin/bash
# Telegram Bot Webhook Registration
# Usage: ./tg-setup-webhook.sh https://your-domain.com/api/tg/webhook

BOT_TOKEN="${TELEGRAM_BOT_TOKEN:-8797513938:AAHFLeW-8nQu8qtekAKibriifcIKmL1B2yE}"
WEBHOOK_URL="${1:-https://your-domain.com/api/tg/webhook}"

echo "Setting Telegram webhook to: $WEBHOOK_URL"

RESPONSE=$(curl -s -X POST "https://api.telegram.org/bot${BOT_TOKEN}/setWebhook" \
  -H "Content-Type: application/json" \
  -d "{\"url\": \"${WEBHOOK_URL}\", \"allowed_updates\": [\"message\", \"callback_query\"]}")

echo "Response: $RESPONSE"
echo ""
echo "Verifying..."
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getWebhookInfo" | python3 -m json.tool 2>/dev/null || \
curl -s "https://api.telegram.org/bot${BOT_TOKEN}/getWebhookInfo"
