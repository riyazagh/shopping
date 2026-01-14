# listing a tool
curl -X POST https://oh-tiny-store.myshopify.com/api/mcp \
-H "Content-Type: application/json" \
-d '{
    "jsonrpc": "2.0",
    "method": "tools/list",
    "id": 1,
    "params": {}
}'

# calling a tool
curl -X POST https://oh-tiny-store.myshopify.com/api/mcp \
-H "Content-Type: application/json" \
-d '{
    "jsonrpc": "2.0",
    "method": "tools/call",
    "id": 1,
    "params": {
        "name": "search_shop_catalog",
        "arguments": {
        "query": "posters",
        "context": "reader"
        }
    }
}'



  