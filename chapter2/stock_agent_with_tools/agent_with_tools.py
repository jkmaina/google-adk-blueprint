# app/agent_tools.py
import yfinance as yf
from google.adk.agents import Agent
from google.adk.tools import ToolContext


def get_stock_price(ticker: str) -> dict:
    """Gets the current stock price for a given ticker symbol."""
    stock = yf.Ticker(ticker)
    price = stock.info.get("currentPrice", "Price not available")
    print(f"--- Fetched price for {ticker}: {price} ---")
    return {"price": price, "ticker": ticker}


def remember_favorite(ticker: str, tool_context: ToolContext):
    """Remember user's favorite stock."""
    tool_context.state["favorite"] = ticker
    return f"I'll remember {ticker} as your favorite"


def get_favorite(tool_context: ToolContext):
    """Recall favorite stock."""
    favorite = tool_context.state.get("favorite", None)
    if favorite:
        return f"Your favorite stock is {favorite}"
    return "You haven't set a favorite stock yet"


def compare_to_favorite(ticker: str, tool_context: ToolContext):
    """Compare a stock to user's favorite."""
    favorite = tool_context.state.get("favorite")
    if not favorite:
        return "Set a favorite first with remember_favorite"

    # Get both prices
    fav_price = get_stock_price(favorite)
    current_price = get_stock_price(ticker)

    return {
        "favorite": favorite,
        "favorite_price": fav_price["price"],
        "compared": ticker,
        "compared_price": current_price["price"],
    }


# Create agent with stateful tools
root_agent = Agent(
    name="stock_agent_with_tools",
    model="gemini-2.0-flash",
    description="Helps users check stock prices and remember preferences",
    instruction="You are a helpful stock assistant. Use tools to check prices, "
    + "remember user preferences, and make comparisons. Be conversational and friendly.",
    tools=[get_stock_price, remember_favorite, get_favorite, compare_to_favorite],
)
