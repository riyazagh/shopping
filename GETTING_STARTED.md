# Getting Started

A quick guide to run and test the Syntra AI Shopping Assistant.

## Prerequisites

- **Node.js** v18.20+, v20.10+, or v21+
- **Python 3.13+** with [uv](https://docs.astral.sh/uv/) package manager
- **Shopify CLI**: `npm install -g @shopify/cli`
- **Google Cloud CLI**: [Install gcloud](https://cloud.google.com/sdk/docs/install)
- A **Shopify Partner account** with a development store
- A **Google Cloud project** with an Agent Engine deployed

---

## 1. Clone & Install Dependencies

```bash
# Install frontend dependencies
cd frontend
npm install

# Install server dependencies
cd ../server
uv sync
```

---

## 2. Configure Environment Variables

Create a `.env` file in the `server/` directory:

```bash
# server/.env
GOOGLE_CLOUD_PROJECT=your-gcp-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_CLOUD_RESOURCE_ID_MAIN_AGENT=your-agent-engine-resource-id
PORT=8000
```

Authenticate with Google Cloud:

```bash
gcloud auth application-default login
```

---

## 3. Run the Server

```bash
cd server
uv run uvicorn main:app --reload --port 8000
```

Verify it's running:

```bash
curl http://localhost:8000/health
# Returns: {"status":"ok","agent":"your-agent-id"}
```

---

## 4. Run the Shopify App

In a new terminal:

```bash
cd frontend
npm run dev
```

Follow the prompts to connect to your Shopify Partner account and select a development store.

---

## 5. Expose Your Local Server

Since your Shopify store can't reach `localhost`, create a tunnel:

```bash
# Using ngrok (recommended)
ngrok http 8000

# Or using Cloudflare Tunnel
cloudflared tunnel --url http://localhost:8000
```

Copy the generated HTTPS URL (e.g., `https://abc123.ngrok.io`).

---

## 6. Configure the Chat Widget

1. Open your **Shopify development store**
2. Go to **Online Store → Themes → Customize**
3. Find the **"Syntra AI"** app block in the sidebar
4. Click it and set the **"API Server URL"** to your tunnel URL
5. Click **Save**

---

## 7. Test the Integration

1. Visit your development store's storefront (not the customizer)
2. Click the **chat bubble** in the bottom-right corner
3. Send a message like "Show me your products"
4. Check the server terminal for request logs

---

## Troubleshooting

| Issue                    | Solution                                               |
| ------------------------ | ------------------------------------------------------ |
| Server won't start       | Check your `.env` file and Google Cloud authentication |
| Chat bubble missing      | Ensure "Syntra AI" block is added in theme customizer  |
| "Failed to load history" | Clear browser `sessionStorage` and refresh             |
| CORS errors              | Verify your tunnel URL is correct and accessible       |
| 500 errors               | Check server terminal for Python/Google Cloud errors   |

---

## Useful Commands

```bash
# Server
cd server
uv run uvicorn main:app --reload --port 8000   # Run with hot reload
uv run main.py                                  # Run directly

# Frontend
cd frontend
npm run dev                                     # Start Shopify app dev server
npm run deploy                                  # Deploy to Shopify

# Testing
curl http://localhost:8000/health               # Health check
curl -X POST "http://localhost:8000/sessions?user_id=test123" \
  -H "Content-Type: application/json" \
  -d '{"cart_id": "abc", "shopify_domain": "https://test.myshopify.com"}'
```

---

## Production Deployment

### Deploy Server to Cloud Run

```bash
cd server
gcloud run deploy shopify-agent-server \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars="GOOGLE_CLOUD_PROJECT=your-project,GOOGLE_CLOUD_LOCATION=us-central1,GOOGLE_CLOUD_RESOURCE_ID_MAIN_AGENT=your-agent-id"
```

### Deploy Shopify App

```bash
cd frontend
npm run deploy
```

Then update the **API Server URL** in the theme customizer to your Cloud Run URL.

Step 4: Configure the API URL in Shopify Theme Customizer
Open your Shopify development store in your browser
Go to Online Store → Themes → Customize
In the theme editor, look for the "Syntra AI" app block (it should appear as an embed/section)
Click on the Syntra AI block to open its settings
Update the "API Server URL" field:
For local testing: Use a tunnel URL (see below)
For production: Use your deployed Cloud Run URL (e.g., https://your-server-xyz.run.app)
Click Save

---

## Project Structure

```
.
├── adk/                    # Agent Development Kit (ADK) agents
│   ├── main_agent/         # Main shopping assistant agent
│   └── sub_agents/         # Supporting agents
├── frontend/               # Shopify Remix app
│   ├── app/                # Remix routes and server
│   └── extensions/         # Shopify theme extensions
│       └── chat-bubble/    # Chat widget (agent.js, agent.liquid)
├── server/                 # FastAPI backend server
│   └── main.py             # API endpoints
└── README.md               # Resources and documentation
```
