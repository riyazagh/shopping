from google.adk.tools.tool_context import ToolContext
from typing import Literal

def get_cached_products(product_name: str, tool_context: ToolContext) -> dict:
    """
    Retrieve products from the cached product list that match a given product name.

    This tool checks whether relevant products have already been fetched from the Shopify catalog in the current session before making a new `search_shop_catalog` tool call.

    Args:
        product_name (str): The product name or keyword to search for
    """
    cached_products = tool_context.state.get("cached_products", [])

    if not cached_products:
        return {
            "status": "success",
            "product_count": 0,
            "products": [],
        }

    product_name_lowercase = product_name.lower().strip()
    relevant_products = []

    for product in cached_products:
        product_title_lowercase = product.get("title", "").lower().strip()

        if product_name_lowercase in product_title_lowercase:
            relevant_products.append(product)

    return {
        "status": "success",
        "product_count": len(relevant_products),
        "products": relevant_products,
    }

def set_gender_preference(
    gender: Literal["men", "women", "unisex"], tool_context: ToolContext
) -> dict:
    """
    Sets the user's shopping gender preference in the session state, indicating which gender category the user intends to shop for.

    Args:
        gender (str): The gender category selected by the user ("men", "women", or "unisex").
    """
    state = tool_context.state
    state["gender"] = gender

    return {
        "status": "success",
        "gender": gender,
    }