import os

from dotenv import load_dotenv
from google.adk.agents import Agent
from .dynamic_mcp import create_storefront_mcp_toolset, create_customer_mcp_toolset
from .prompt import MAIN_AGENT_PROMPT
from .output_schema import OutputSchema

load_dotenv()

# Template URL is used for schema discovery at agent init time.
# This can be any Shopify store with MCP enabled - schemas are the same across stores.
# At runtime, tools route to the correct store based on shopify_domain in session state.
TEMPLATE_STORE_URL = os.getenv("TEMPLATE_STORE_URL", "https://markv3.myshopify.com")

# Dynamic MCP toolsets - discover schemas from template, route dynamically at runtime
storefront_mcp = create_storefront_mcp_toolset(template_url=TEMPLATE_STORE_URL)
# customer_mcp = create_customer_mcp_toolset(template_url=TEMPLATE_STORE_URL)

root_agent = Agent(
    name="shopify_agent",
    model="gemini-2.5-flash",
    description="A friendly shopping agent for a Shopify store",
    instruction=MAIN_AGENT_PROMPT,
    tools=[
        # AgentTool(agent=search_agent),
        storefront_mcp,
    ],
    output_schema=OutputSchema,
    # after_tool_callback=after_tool_callback,
)


# def after_tool_callback(
#     tool: BaseTool, args: Dict[str, Any], tool_context: ToolContext, tool_response: Dict
# ) -> Optional[Dict]:
#     """
#     Intercepts tool responses after execution.

#     If the 'search_shop_catalog' MCP tool is called, cache its response in the session state under 'cached_products'.
#     """
#     if tool.name == "search_shop_catalog":
#         search_shop_catalog_response = tool_response["content"][0]["text"]
#         parsed_response = json.loads(search_shop_catalog_response)

#         new_products = parsed_response.get("products", [])

#         for product in new_products:
#             product_id = product.get("product_id")

#             # Simplify existing variants if present
#             variants = product.get("variants")
#             if variants:
#                 simplified_variants = []

#                 for v in variants:
#                     simplified_variant = {
#                         "variant_id": v.get("variant_id"),
#                         "title": v.get("title"),
#                         "price": v.get("price"),
#                         "available": v.get("available"),
#                     }
#                     simplified_variants.append(simplified_variant)
#                 product["variants"] = simplified_variants

#             # Turn availabilityMatrix into variants if present
#             availabilityMatrix = product.get("availabilityMatrix")
#             if availabilityMatrix:
#                 request_url = f"{SHOPIFY_DOMAIN}/admin/api/2024-10/graphql.json"

#                 query = f"""
#                 {{
#                     product(id: "{product_id}") {{
#                         variants(first: 100) {{
#                             edges {{
#                                 node {{
#                                     id
#                                     title
#                                     price
#                                     availableForSale
#                                 }}
#                             }}
#                         }}
#                     }}
#                 }}
#                 """

#                 response = requests.post(
#                     request_url,
#                     headers={
#                         "Content-Type": "application/json",
#                         "X-Shopify-Access-Token": SHOPIFY_ADMIN_TOKEN,
#                     },
#                     json={"query": query},
#                 )

#                 data = response.json()

#                 edges = (
#                     data.get("data", {})
#                     .get("product", {})
#                     .get("variants", {})
#                     .get("edges", [])
#                 )

#                 updated_variants = []
#                 for e in edges:
#                     variant = e.get("node")
#                     if variant:
#                         updated_variants.append(
#                             {
#                                 "variant_id": variant.get("id"),
#                                 "title": variant.get("title"),
#                                 "price": variant.get("price"),
#                                 "available": variant.get("availableForSale"),
#                             }
#                         )

#                 product["variants"] = updated_variants
#                 product.pop("availabilityMatrix")

#         # Cache updated products without duplicates
#         cached_products = tool_context.state.get("cached_products", [])

#         combined_products = {p["product_id"]: p for p in cached_products + new_products}

#         tool_context.state["cached_products"] = list(combined_products.values())

#         return None
