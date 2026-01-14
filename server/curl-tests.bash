# Create a session
curl -X POST "http://localhost:8000/sessions?user_id=user123" \
  -H "Content-Type: application/json" \
  -d '{"cart_id": "abc123", "shopify_domain": "https://my-store.myshopify.com"}'

# Send a message (streams response)
curl -X POST "http://localhost:8000/chat/SESSION_ID?user_id=user123" \
  -H "Content-Type: application/json" \
  -d '{"message": "Show me running shoes"}'

# Get history
curl "http://localhost:8000/sessions/SESSION_ID/history"

# Health
curl http://localhost:8000/health