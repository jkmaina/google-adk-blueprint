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



# Create agent with stateful tools
root_agent = Agent(
    name="stock_agent",
    model="gemini-2.0-flash",
    description="Helps users check stock prices and remember preferences",
    instruction="You are a helpful stock assistant. Use tools to check prices, "
    + "remember user preferences, and make comparisons. Be conversational and friendly.",
    tools=[get_stock_price],
)
