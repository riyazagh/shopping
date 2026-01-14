#!/usr/bin/env python3
"""CLI utility for managing Syntra AI agent deployments on Vertex AI Agent Engine."""

import argparse
import os
import sys

import vertexai
from dotenv import load_dotenv
from vertexai import agent_engines


def get_config():
    """Load configuration from environment variables."""
    load_dotenv()
    
    project_id = os.getenv("GOOGLE_CLOUD_PROJECT_ID")
    location = os.getenv("GOOGLE_CLOUD_LOCATION_ID")
    bucket = os.getenv("GOOGLE_CLOUD_STAGING_BUCKET")
    
    missing = []
    if not project_id:
        missing.append("GOOGLE_CLOUD_PROJECT")
    if not location:
        missing.append("GOOGLE_CLOUD_LOCATION")
    if not bucket:
        missing.append("GOOGLE_CLOUD_STAGING_BUCKET")
    
    if missing:
        print(f"Missing required environment variables: {', '.join(missing)}")
        sys.exit(1)
    
    return project_id, location, bucket


def init_vertexai():
    """Initialize Vertex AI with configuration from environment."""
    project_id, location, bucket = get_config()
    vertexai.init(project=project_id, location=location, staging_bucket=bucket)


# ============================================================================
# Deployment Commands
# ============================================================================

def cmd_deploy(args):
    """Deploy the Syntra AI agent to Vertex AI Agent Engine."""
    init_vertexai()
    
    from main_agent.agent import root_agent

    adk_app = agent_engines.AdkApp(
        agent=root_agent,
        enable_tracing=True,
    )

    remote_app = agent_engines.create(
        agent_engine=adk_app,
        display_name="Syntra AI",
        requirements=[
            "google-adk===1.17.0",
            "google-cloud-aiplatform[adk,agent_engines]===1.125.0",
            "python-dotenv",
            "cloudpickle",
            "pydantic",
        ],
        env_vars=["TEMPLATE_STORE_URL", "SHOPIFY_ADMIN_TOKEN"],
        extra_packages=["./main_agent"],
    )
    
    print(f"✓ Deployed successfully!")
    print(f"  Resource ID: {remote_app.resource_name}")


def cmd_delete(args):
    """Delete an existing deployment."""
    init_vertexai()
    
    remote_app = agent_engines.get(args.resource_id)
    remote_app.delete(force=True)
    print(f"✓ Deleted: {args.resource_id}")


def cmd_list(args):
    """List all agent deployments."""
    init_vertexai()
    
    deployments = list(agent_engines.list())
    if not deployments:
        print("No deployments found.")
        return
    
    print(f"Found {len(deployments)} deployment(s):\n")
    for deployment in deployments:
        print(f"  • {deployment.resource_name}")


# ============================================================================
# Session Commands
# ============================================================================

def cmd_session_create(args):
    """Create a new session for a user."""
    init_vertexai()
    
    remote_app = agent_engines.get(args.resource_id)
    session = remote_app.create_session(user_id=args.user_id)
    
    print(f"✓ Session created!")
    print(f"  Session ID: {session['id']}")
    print(f"  User ID:    {session['userId']}")
    print(f"  App:        {session['appName']}")


def cmd_session_list(args):
    """List all sessions for a user."""
    init_vertexai()
    
    remote_app = agent_engines.get(args.resource_id)
    result = remote_app.list_sessions(user_id=args.user_id)
    sessions = result.get("sessions", [])
    
    if not sessions:
        print(f"No sessions found for user '{args.user_id}'")
        return
    
    print(f"Sessions for user '{args.user_id}':\n")
    for session in sessions:
        print(f"  • {session.get('id')}")


def cmd_session_get(args):
    """Get details of a specific session."""
    init_vertexai()
    
    remote_app = agent_engines.get(args.resource_id)
    session = remote_app.get_session(user_id=args.user_id, session_id=args.session_id)
    
    print("Session details:")
    print(f"  ID:          {session['id']}")
    print(f"  User ID:     {session['user_id']}")
    print(f"  App:         {session['app_name']}")
    print(f"  Last update: {session['last_update_time']}")


# ============================================================================
# Messaging Commands
# ============================================================================

def cmd_send(args):
    """Send a message to the agent and stream the response."""
    init_vertexai()
    
    remote_app = agent_engines.get(args.resource_id)
    
    print(f"→ {args.message}\n")
    print("Response:")
    print("-" * 40)
    
    for event in remote_app.stream_query(
        user_id=args.user_id,
        session_id=args.session_id,
        message=args.message,
    ):
        print(event)


# ============================================================================
# CLI Parser
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        prog="util.py",
        description="Manage Syntra AI agent deployments on Vertex AI Agent Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # deploy
    deploy_parser = subparsers.add_parser("deploy", help="Deploy the agent to Vertex AI")
    deploy_parser.set_defaults(func=cmd_deploy)

    # delete
    delete_parser = subparsers.add_parser("delete", help="Delete a deployment")
    delete_parser.add_argument("resource_id", help="Resource ID to delete")
    delete_parser.set_defaults(func=cmd_delete)

    # list
    list_parser = subparsers.add_parser("list", help="List all deployments")
    list_parser.set_defaults(func=cmd_list)

    # session (subcommand group)
    session_parser = subparsers.add_parser("session", help="Manage sessions")
    session_subparsers = session_parser.add_subparsers(dest="session_command")

    # session create
    session_create = session_subparsers.add_parser("create", help="Create a new session")
    session_create.add_argument("resource_id", help="Deployment resource ID")
    session_create.add_argument("--user", dest="user_id", default="default_user", help="User ID (default: default_user)")
    session_create.set_defaults(func=cmd_session_create)

    # session list
    session_list = session_subparsers.add_parser("list", help="List sessions for a user")
    session_list.add_argument("resource_id", help="Deployment resource ID")
    session_list.add_argument("--user", dest="user_id", default="default_user", help="User ID (default: default_user)")
    session_list.set_defaults(func=cmd_session_list)

    # session get
    session_get = session_subparsers.add_parser("get", help="Get session details")
    session_get.add_argument("resource_id", help="Deployment resource ID")
    session_get.add_argument("session_id", help="Session ID")
    session_get.add_argument("--user", dest="user_id", default="default_user", help="User ID (default: default_user)")
    session_get.set_defaults(func=cmd_session_get)

    # send
    send_parser = subparsers.add_parser("send", help="Send a message to the agent")
    send_parser.add_argument("resource_id", help="Deployment resource ID")
    send_parser.add_argument("session_id", help="Session ID")
    send_parser.add_argument("message", help="Message to send")
    send_parser.add_argument("--user", dest="user_id", default="default_user", help="User ID (default: default_user)")
    send_parser.set_defaults(func=cmd_send)

    # Parse and execute
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        sys.exit(1)
    
    if args.command == "session" and getattr(args, "session_command", None) is None:
        session_parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == "__main__":
    main()
