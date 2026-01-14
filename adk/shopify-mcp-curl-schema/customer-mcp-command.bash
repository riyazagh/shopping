# can't call unless you have an access token, which is temporary

# listing a tool
curl -X POST https://YOUR_SHOP_DOMAIN/customer/api/mcp \
-H "Content-Type: application/json" \
-H "Authorization: YOUR_CUSTOMER_ACCESS_TOKEN" \
-d '{
    "jsonrpc": "2.0",
    "method": "tools/list",
    "id": 1,
    "params": {}
}'

# calling a tool
curl -X POST https://YOUR_SHOP_DOMAIN/customer/api/mcp \
-H "Content-Type: application/json" \
-H "Authorization: YOUR_CUSTOMER_ACCESS_TOKEN" \
-d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "id": 1,
    "params": {
        "name": "get_orders",
        "arguments": {
            "first": 5
        }
    }
}'