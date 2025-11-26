# stock_checker.py
import yfinance as yf

def get_stock_price(ticker: str) -> dict:
    """Gets the current stock price for a given ticker symbol.
    
    Args:
        ticker: The stock ticker symbol (e.g., "GOOGL" for Google).
    
    Returns:
        A dictionary containing the price and the ticker symbol.
    """
    stock = yf.Ticker(ticker)
    price = stock.info.get("currentPrice", "Price not available")
    return {"price": price, "ticker": ticker}

# Traditional usage - you must write code for every query
if __name__ == "__main__":
    # User wants Apple stock
    result = get_stock_price("AAPL")
    print(f"Apple: ${result['price']}")
    
    # User wants Google stock  
    result = get_stock_price("GOOGL")
    print(f"Google: ${result['price']}")
    
    # User wants Microsoft stock
    result = get_stock_price("MSFT")
    print(f"Microsoft: ${result['price']}")