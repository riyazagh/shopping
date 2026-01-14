# ADK - Syntra AI Agent

Agent Development Kit for deploying Syntra AI to Vertex AI Agent Engine.

## Local Development

Test locally using:

```bash
adk web
```

## Setup

Install dependencies:

```bash
uv sync
```

Ensure you have these environment variables set (via `.env` or shell):

```bash
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_CLOUD_LOCATION=us-central1
GOOGLE_CLOUD_STAGING_BUCKET=gs://your-bucket
```

## CLI Usage

### Deploy

Deploy the agent to Vertex AI:

```bash
uv run util.py deploy
```

### List Deployments

```bash
uv run util.py list
```

### Delete a Deployment

```bash
uv run util.py delete <resource_id>
```

### Sessions

Create a session:

```bash
uv run util.py session create <resource_id>
uv run util.py session create <resource_id> --user my_user
```

List sessions:

```bash
uv run util.py session list <resource_id>
```

Get session details:

```bash
uv run util.py session get <resource_id> <session_id>
```

### Send a Message

```bash
uv run util.py send <resource_id> <session_id> "Hello, what products do you have?"
```

## Quick Start Example

```bash
# 1. Deploy the agent
uv run util.py deploy
# → Note the resource ID from output

# 2. Create a session
uv run util.py session create <resource_id>
# → Note the session ID from output

# 3. Chat with the agent
uv run util.py send <resource_id> <session_id> "What can you help me with?"
```

## Help

Get help on any command:

```bash
uv run util.py --help
uv run util.py session --help
uv run util.py send --help
```
