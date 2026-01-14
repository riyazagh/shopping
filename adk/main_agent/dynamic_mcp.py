"""
Dynamic MCP Toolset for multi-tenant Shopify stores.

Uses a template MCPClient to discover tool schemas at agent initialization,
then routes tool calls dynamically based on shopify_domain in session state.
"""

import logging
from typing import Any, Dict, List, Optional

from google.adk.tools.base_tool import BaseTool
from google.adk.tools.base_toolset import BaseToolset
from google.adk.tools.tool_context import ToolContext
from .mcp_client import MCPClient

logger = logging.getLogger(__name__)


class DynamicMCPTool(BaseTool):
    """
    Wraps an MCP tool to route dynamically based on session state.
    
    Uses the template tool's schema for the agent, but at execution time
    routes to the correct store's MCP endpoint based on shopify_domain.
    """

    def __init__(self, template_tool: BaseTool, mcp_path: str):
        """
        Args:
            template_tool: The tool discovered from the template MCP server
            mcp_path: The path to append to shopify_domain (e.g., "/api/mcp")
        """
        self._template_tool = template_tool
        self._mcp_path = mcp_path
        self._mcp_cache: Dict[str, MCPClient] = {}

    @property
    def name(self) -> str:
        return self._template_tool.name

    @property
    def description(self) -> str:
        return self._template_tool.description

    def _get_declaration(self):
        """Return the function declaration from the template tool."""
        return self._template_tool._get_declaration()

    async def _get_dynamic_tool(self, shopify_domain: str) -> Optional[BaseTool]:
        """Get or create MCP client for this domain and return matching tool."""
        cache_key = f"{shopify_domain}{self._mcp_path}"

        if cache_key not in self._mcp_cache:
            url = f"{shopify_domain}{self._mcp_path}"
            logger.debug(f"Creating new MCP client for: {url}")
            self._mcp_cache[cache_key] = MCPClient(url=url)

        tools = await self._mcp_cache[cache_key].get_tools()
        return next((t for t in tools if t.name == self.name), None)

    async def run_async(
        self,
        *,
        args: Dict[str, Any],
        tool_context: Optional[ToolContext] = None,
    ) -> Any:
        """Execute the tool by routing to the correct Shopify store's MCP."""
        if tool_context is None:
            return {"error": "No tool context provided"}

        shopify_domain = tool_context.state.get("shopify_domain")

        if not shopify_domain:
            import os
            shopify_domain = os.getenv("TEMPLATE_STORE_URL")
            logger.warning(f"No shopify_domain in session state, using fallback: {shopify_domain}")

        try:
            dynamic_tool = await self._get_dynamic_tool(shopify_domain)
            if dynamic_tool is None:
                return {"error": f"Tool '{self.name}' not found on MCP server at {shopify_domain}"}

            # Call the underlying MCP tool
            result = await dynamic_tool.run_async(args=args, tool_context=tool_context)
            return result

        except Exception as e:
            logger.error(f"Error calling MCP tool {self.name} at {shopify_domain}: {e}")
            return {"error": str(e)}


class DynamicMCPToolset(BaseToolset):
    """
    A toolset that discovers tools from a template MCP server and wraps them
    for dynamic routing based on session state.

    At agent initialization, connects to a template store's MCP to discover
    available tools and their schemas. At runtime, routes tool calls to the
    correct store based on shopify_domain in session state.

    Usage:
        toolset = DynamicMCPToolset(
            template_url="https://template-store.myshopify.com/api/mcp",
            mcp_path="/api/mcp",
        )
    """

    def __init__(
        self,
        template_url: str,
        mcp_path: str,
        tool_filter: Optional[List[str]] = None,
        tool_name_prefix: str = "",
    ):
        """
        Initialize the dynamic MCP toolset.

        Args:
            template_url: Full URL to a template MCP server for schema discovery
            mcp_path: Path to append to shopify_domain at runtime (e.g., "/api/mcp")
            tool_filter: Optional list of tool names to include
            tool_name_prefix: Optional prefix for tool names (required by BaseToolset)
        """
        self._template_client = MCPClient(url=template_url, tool_filter=tool_filter)
        self._mcp_path = mcp_path
        self._tools: Optional[List[DynamicMCPTool]] = None
        self.tool_name_prefix = tool_name_prefix

    async def get_tools(
        self,
        readonly_context: Optional[Any] = None,
    ) -> List[BaseTool]:
        """
        Get tools from the template MCP server and wrap them for dynamic routing.
        
        Tools are discovered once and cached. The schemas come from the template
        server, but execution routes to the correct store based on session state.
        """
        if self._tools is None:
            logger.info("Discovering tools from template MCP server...")
            template_tools = await self._template_client.get_tools()
            
            self._tools = [
                DynamicMCPTool(tool, self._mcp_path)
                for tool in template_tools
            ]
            logger.info(f"Discovered {len(self._tools)} tools: {[t.name for t in self._tools]}")

        return self._tools


def create_storefront_mcp_toolset(
    template_url: str,
    tool_filter: Optional[List[str]] = None,
) -> DynamicMCPToolset:
    """
    Create a dynamic MCP toolset for Shopify Storefront API.

    Args:
        template_url: Full URL to a template store's MCP (e.g., "https://my-store.myshopify.com")
        tool_filter: Optional list of tool names to include

    Returns:
        DynamicMCPToolset configured for storefront MCP
    """
    # Ensure template_url doesn't have trailing slash
    template_url = template_url.rstrip("/")
    
    return DynamicMCPToolset(
        template_url=f"{template_url}/api/mcp",
        mcp_path="/api/mcp",
        tool_filter=tool_filter,
    )


def create_customer_mcp_toolset(
    template_url: str,
    tool_filter: Optional[List[str]] = None,
) -> DynamicMCPToolset:
    """
    Create a dynamic MCP toolset for Shopify Customer Account API.

    Args:
        template_url: Full URL to a template store (e.g., "https://my-store.myshopify.com")
        tool_filter: Optional list of tool names to include

    Returns:
        DynamicMCPToolset configured for customer MCP
    """
    # Ensure template_url doesn't have trailing slash
    template_url = template_url.rstrip("/")
    
    return DynamicMCPToolset(
        template_url=f"{template_url}/customers/api/mcp/",
        mcp_path="/customers/api/mcp/",
        tool_filter=tool_filter,
    )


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