"""
Shopify Agent API Server

A minimal FastAPI server that interfaces with a deployed Vertex AI Agent Engine.
Provides endpoints for session management and chat functionality.
"""

import os
import json
import uuid
from datetime import datetime, timezone
from contextlib import asynccontextmanager

import vertexai
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import StreamingResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

load_dotenv()

# Configuration
PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT")
LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION")
AGENT_ID = os.getenv("GOOGLE_CLOUD_RESOURCE_ID_MAIN_AGENT")
PORT = int(os.getenv("PORT", 8000))


def get_agent_path() -> str:
    """Build the full Agent Engine resource path."""
    return f"projects/{PROJECT_ID}/locations/{LOCATION}/reasoningEngines/{AGENT_ID}"


# Validate config on startup
if not all([PROJECT_ID, LOCATION, AGENT_ID]):
    raise RuntimeError(
        "Missing required env vars: GOOGLE_CLOUD_PROJECT, GOOGLE_CLOUD_LOCATION, GOOGLE_CLOUD_RESOURCE_ID_MAIN_AGENT"
    )

# Initialize Vertex AI client
client = vertexai.Client(project=PROJECT_ID, location=LOCATION)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle."""
    print(f"🚀 Server starting on port {PORT}")
    print(f"📍 Agent: {get_agent_path()}")
    yield
    print("👋 Server shutting down")


app = FastAPI(
    title="Shopify Agent API",
    description="Chat API for Shopify shopping assistant",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────────────────────────
# Models
# ─────────────────────────────────────────────────────────────────────────────


class SessionRequest(BaseModel):
    """Request body for creating a new session."""
    cart_id: str
    shopify_domain: str


class MessageRequest(BaseModel):
    """Request body for sending a message."""
    message: str


class SessionResponse(BaseModel):
    """Response containing session info."""
    session_id: str


class HistoryEvent(BaseModel):
    """A single event in session history."""
    author: str
    role: str | None = None
    text: str | None = None
    timestamp: str


# ─────────────────────────────────────────────────────────────────────────────
# Endpoints
# ─────────────────────────────────────────────────────────────────────────────


@app.post("/sessions", response_model=SessionResponse)
async def create_session(user_id: str, req: SessionRequest):
    """
    Create a new chat session.
    
    Stores cart_id and shopify_domain in session state for the agent to use.
    """
    try:
        # Create session
        session = client.agent_engines.sessions.create(
            name=get_agent_path(),
            user_id=user_id,
        )
        session_id = session.response.name.split("/sessions/")[-1]

        # Initialize session state with cart and store info
        client.agent_engines.sessions.events.append(
            name=f"{get_agent_path()}/sessions/{session_id}",
            author="system",
            invocation_id=f"init-{uuid.uuid4()}",
            timestamp=datetime.now(tz=timezone.utc),
            config=vertexai.types.AppendAgentEngineSessionEventConfig(
                actions=vertexai.types.EventActions(
                    state_delta={
                        "cart_id": f"gid://shopify/Cart/{req.cart_id}",
                        "shopify_domain": req.shopify_domain,
                    }
                )
            ),
        )

        print(f"✅ Created session {session_id} for {req.shopify_domain}")
        return SessionResponse(session_id=session_id)

    except Exception as e:
        print(f"❌ Failed to create session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions/{user_id}/latest")
async def get_latest_session(user_id: str):
    """Get the most recent session for a user."""
    try:
        for session in client.agent_engines.sessions.list(
            name=get_agent_path(),
            config={"filter": f"user_id={user_id}"},
        ):
            session_id = session.name.split("/sessions/")[-1]
            return SessionResponse(session_id=session_id)
        
        # Return 204 No Content when no session exists
        return Response(status_code=204)

    except Exception as e:
        print(f"❌ Failed to get latest session: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions/{session_id}/history")
async def get_history(session_id: str) -> list[HistoryEvent]:
    """Get chat history for a session."""
    try:
        events = []
        
        for event in client.agent_engines.sessions.events.list(
            name=f"{get_agent_path()}/sessions/{session_id}",
        ):
            if event.content and event.content.parts:
                # Safely get text from first part
                text = None
                if event.content.parts[0].text:
                    text = event.content.parts[0].text
                
                events.append(HistoryEvent(
                    author=event.author,
                    role=event.content.role,
                    text=text,
                    timestamp=event.timestamp.isoformat() if event.timestamp else "",
                ))
        
        return events

    except Exception as e:
        error_str = str(e).lower()
        # Return 404 if session doesn't exist
        if "not found" in error_str or "404" in error_str:
            raise HTTPException(status_code=404, detail="Session not found")
        print(f"❌ Failed to get history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/{session_id}")
async def chat(user_id: str, session_id: str, req: MessageRequest):
    """
    Send a message and stream the agent's response.
    
    Returns a Server-Sent Events stream of agent events.
    """
    try:
        agent = client.agent_engines.get(name=get_agent_path())

        async def stream():
            async for event in agent.async_stream_query(
                user_id=user_id,
                session_id=session_id,
                message=req.message,
            ):
                yield f"data: {json.dumps(event)}\n\n"

        return StreamingResponse(stream(), media_type="text/event-stream")

    except Exception as e:
        print(f"❌ Chat error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/{session_id}/inject")
async def inject_message(session_id: str, req: MessageRequest):
    """
    Inject a message into the session as if from the agent.
    
    Useful for welcome messages or system notifications.
    """
    try:
        payload = json.dumps({
            "message": req.message,
            "productComponent": None,
            "tableComponent": None,
            "suggestions": {"type": "default", "payload": []},
        })

        client.agent_engines.sessions.events.append(
            name=f"{get_agent_path()}/sessions/{session_id}",
            author="shopify_agent",
            invocation_id=f"inject-{uuid.uuid4()}",
            timestamp=datetime.now(tz=timezone.utc),
            config={"content": {"role": "model", "parts": [{"text": payload}]}},
        )

        return {"injected": req.message}

    except Exception as e:
        print(f"❌ Inject error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ─────────────────────────────────────────────────────────────────────────────
# Health Check
# ─────────────────────────────────────────────────────────────────────────────


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "ok", "agent": AGENT_ID}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=PORT)
