"""
MCP Client for connecting to Shopify Storefront MCP servers.

Provides schema sanitization to ensure compatibility with Gemini API,
which requires 'required' fields only on object types.
"""

import copy
import logging
from typing import Any, Dict, List, Optional

from google.adk.tools.base_tool import BaseTool
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

logger = logging.getLogger(__name__)


def _sanitize_schema(schema: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively sanitize a JSON schema by removing 'required' fields
    from non-object types. Gemini API only allows 'required' on object types.
    """
    if not isinstance(schema, dict):
        return schema

    schema = copy.deepcopy(schema)

    # Remove 'required' if this is not an object type
    if schema.get("type") != "object" and "required" in schema:
        del schema["required"]

    # Recursively process nested structures
    if "properties" in schema:
        schema["properties"] = {
            k: _sanitize_schema(v) for k, v in schema["properties"].items()
        }

    if "items" in schema:
        schema["items"] = _sanitize_schema(schema["items"])

    if "additionalProperties" in schema and isinstance(schema["additionalProperties"], dict):
        schema["additionalProperties"] = _sanitize_schema(schema["additionalProperties"])

    for combiner in ["anyOf", "oneOf", "allOf"]:
        if combiner in schema:
            schema[combiner] = [_sanitize_schema(s) for s in schema[combiner]]

    return schema


def _sanitize_tool(tool: BaseTool) -> bool:
    """
    Attempt to sanitize a tool's schema. Returns True if successful.
    """
    tool_name = getattr(tool, "name", "unknown")

    # Try common attribute patterns
    schema_locations = [
        ("_mcp_tool", "inputSchema"),
        ("_schema", None),
        ("schema", None),
    ]

    for attr, sub_attr in schema_locations:
        obj = getattr(tool, attr, None)
        if obj is None:
            continue

        schema = getattr(obj, sub_attr, obj) if sub_attr else obj
        if isinstance(schema, dict) and schema:
            sanitized = _sanitize_schema(schema)
            schema.clear()
            schema.update(sanitized)
            logger.debug(f"Sanitized schema for tool: {tool_name}")
            return True

    logger.warning(f"Could not find schema to sanitize for tool: {tool_name}")
    return False


class MCPClient(McpToolset):
    """
    MCP client that sanitizes tool schemas for Gemini API compatibility.
    
    Usage:
        client = MCPClient(url="https://example.com/api/mcp")
        # or with options:
        client = MCPClient(
            url="https://example.com/api/mcp",
            headers={"Authorization": "Bearer token"},
            tool_filter=["tool1", "tool2"],
        )
    """

    def __init__(
        self,
        url: str,
        headers: Optional[Dict[str, str]] = None,
        tool_filter: Optional[List[str]] = None,
        **kwargs,
    ):
        connection_params = StreamableHTTPConnectionParams(
            url=url,
            headers=headers or {"Content-Type": "application/json"},
        )
        super().__init__(
            connection_params=connection_params,
            tool_filter=tool_filter,
            **kwargs,
        )

    async def get_tools(self, *args, **kwargs) -> List[BaseTool]:
        """Get tools from the MCP server with sanitized schemas."""
        tools = await super().get_tools(*args, **kwargs)

        for tool in tools:
            pass
            _sanitize_tool(tool)

        return tools


# Example of a sanitized tool (get_tools return a list of these):
#
# {
#     "name": "search_shop_catalog",
#     "description": "Search for products from the online store, hosted on Shopify.\n\nThis tool can be used to search for products using natural language queries...",
    
#     # Internal schema structure (sanitized for Gemini compatibility)
#     "schema": {
#         "type": "object",
#         "properties": {
#             "query": {
#                 "type": "string", 
#                 "description": "A natural language query."
#             },
#             "filters": {
#                 "type": "array",
#                 "description": "Filters to apply to the search...",
#                 "items": {
#                     "type": "object",
#                     "properties": {
#                         "available": {"type": "boolean"},
#                         "price": {
#                             "type": "object",
#                             "properties": {
#                                 "min": {"type": "number"},
#                                 "max": {"type": "number"}
#                             }
#                             # "required" was removed here by _sanitize_schema if it existed
#                         }
#                     }
#                 }
#             },
#             "context": {
#                 "type": "string",
#                 "description": "Additional information about the request..."
#             }
#         },
#         "required": ["query", "context"]  # Gemini only allows 'required' at this top object level
#     },
    
#     # This method is what the ADK calls to actually execute the tool
#     "func": <bound method McpTool.run of McpTool(...)> 
# }