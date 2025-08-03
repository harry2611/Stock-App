from dotenv import load_dotenv
load_dotenv()

import streamlit as st
import requests
import pandas as pd
from datetime import datetime, timedelta
import os

# Page configuration
st.set_page_config(
    page_title="Stock Price Visualizer",
    page_icon="📈",
    layout="wide"
)

def get_api_key():
    """Get API key from Streamlit secrets or environment variables"""
    try:
        # Try to get from Streamlit secrets first
        if hasattr(st, 'secrets') and 'TWELVE_DATA_API_KEY' in st.secrets:
            return st.secrets['TWELVE_DATA_API_KEY']
    except:
        pass
    
    # Fallback to environment variable
    return os.getenv('TWELVE_DATA_API_KEY', '')

def validate_ticker(ticker):
    """Validate stock ticker format"""
    if not ticker:
        return False, "Please enter a stock ticker symbol."
    
    ticker = ticker.strip().upper()
    if len(ticker) < 1 or len(ticker) > 10:
        return False, "Ticker symbol should be between 1-10 characters."
    
    if not ticker.isalpha():
        return False, "Ticker symbol should contain only letters."
    
    return True, ticker

def fetch_stock_data(ticker, api_key):
    """Fetch 7 days of historical stock data from Twelve Data API"""
    try:
        # Calculate date range for the past 7 days
        end_date = datetime.now()
        start_date = end_date - timedelta(days=10)  # Get a few extra days to ensure we have 7 trading days
        
        # Format dates for API
        start_date_str = start_date.strftime('%Y-%m-%d')
        end_date_str = end_date.strftime('%Y-%m-%d')
        
        # Twelve Data API endpoint for time series
        url = "https://api.twelvedata.com/time_series"
        params = {
            'symbol': ticker,
            'interval': '1day',
            'start_date': start_date_str,
            'end_date': end_date_str,
            'apikey': api_key,
            'format': 'JSON'
        }
        
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        
        data = response.json()
        
        # Check for API error responses
        if 'status' in data and data['status'] == 'error':
            error_msg = data.get('message', 'Unknown API error')
            if 'Invalid API key' in error_msg or 'API key' in error_msg:
                return None, "Invalid API key. Please check your Twelve Data API key."
            elif 'Symbol not found' in error_msg or 'Invalid symbol' in error_msg:
                return None, f"Stock symbol '{ticker}' not found. Please enter a valid ticker symbol."
            elif 'rate limit' in error_msg.lower():
                return None, "API rate limit exceeded. Please try again later."
            else:
                return None, f"API Error: {error_msg}"
        
        # Check if we have valid time series data
        if 'values' not in data or not data['values']:
            return None, f"No data available for ticker '{ticker}'. Please try a different symbol."
        
        # Convert to DataFrame
        df = pd.DataFrame(data['values'])
        
        # Convert date column and sort by date
        df['datetime'] = pd.to_datetime(df['datetime'])
        df = df.sort_values('datetime')
        
        # Convert price columns to numeric
        price_columns = ['open', 'high', 'low', 'close', 'volume']
        for col in price_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')
        
        # Get the most recent 7 trading days
        df = df.tail(7)
        
        if len(df) == 0:
            return None, f"No recent trading data available for '{ticker}'."
        
        # Get additional stock info
        meta_info = data.get('meta', {})
        stock_info = {
            'symbol': meta_info.get('symbol', ticker),
            'exchange': meta_info.get('exchange', 'N/A'),
            'currency': meta_info.get('currency', 'USD'),
            'type': meta_info.get('type', 'Common Stock')
        }
        
        return df, stock_info
        
    except requests.exceptions.Timeout:
        return None, "Request timed out. Please try again."
    except requests.exceptions.ConnectionError:
        return None, "Network connection error. Please check your internet connection."
    except requests.exceptions.RequestException as e:
        return None, f"Network error: {str(e)}"
    except Exception as e:
        return None, f"Unexpected error: {str(e)}"

def main():
    st.title("📈 Stock Price Visualizer")
    st.markdown("Visualize 7 days of historical stock price data using the Twelve Data API")
    
    # API Key setup instructions
    with st.expander("🔑 API Key Setup Instructions"):
        st.markdown("""
        To use this app, you need a free API key from Twelve Data:
        
        1. **Get your API key:**
           - Visit [twelvedata.com](https://twelvedata.com/)
           - Sign up for a free account
           - Copy your API key from the dashboard
        
        2. **Set up the API key:**
           - **For Streamlit Cloud:** Add `TWELVE_DATA_API_KEY` to your app's secrets
           - **For local development:** Set the `TWELVE_DATA_API_KEY` environment variable
        
        3. **Free tier limits:**
           - 800 API calls per day
           - Up to 8 calls per minute
        """)
    
    # Check if API key is available
    api_key = get_api_key()
    if not api_key:
        st.error("❌ No API key found. Please set up your Twelve Data API key following the instructions above.")
        st.stop()
    
    # Input section
    col1, col2 = st.columns([3, 1])
    
    with col1:
        ticker_input = st.text_input(
            "Enter Stock Ticker Symbol:",
            placeholder="e.g., AAPL, TSLA, GOOGL, MSFT",
            help="Enter a valid stock ticker symbol (1-10 letters)"
        )
    
    with col2:
        st.write("")  # Empty space for alignment
        fetch_button = st.button("📊 Get Data", type="primary")
    
    # Process the request when button is clicked or ticker is entered
    if fetch_button or (ticker_input and st.session_state.get('last_ticker') != ticker_input.upper().strip()):
        if ticker_input:
            # Validate ticker
            is_valid, result = validate_ticker(ticker_input)
            
            if not is_valid:
                st.error(f"❌ {result}")
            else:
                ticker = result
                st.session_state['last_ticker'] = ticker
                
                # Show loading spinner
                with st.spinner(f"Fetching data for {ticker}..."):
                    data, stock_info = fetch_stock_data(ticker, api_key)
                
                if isinstance(stock_info, str):  # Error case
                    st.error(f"❌ {stock_info}")
                else:
                    # Display stock information
                    st.success(f"✅ Successfully fetched data for {ticker}")
                    
                    # Stock info section
                    info_cols = st.columns(4)
                    with info_cols[0]:
                        st.metric("Symbol", stock_info['symbol'])
                    with info_cols[1]:
                        st.metric("Exchange", stock_info['exchange'])
                    with info_cols[2]:
                        st.metric("Currency", stock_info['currency'])
                    with info_cols[3]:
                        st.metric("Type", stock_info['type'])
                    
                    # Price metrics
                    current_price = data['close'].iloc[-1]
                    previous_price = data['close'].iloc[-2] if len(data) > 1 else current_price
                    price_change = current_price - previous_price
                    price_change_pct = (price_change / previous_price) * 100 if previous_price != 0 else 0
                    
                    metric_cols = st.columns(3)
                    with metric_cols[0]:
                        st.metric(
                            "Current Price", 
                            f"${current_price:.2f}",
                            f"{price_change:+.2f} ({price_change_pct:+.1f}%)"
                        )
                    with metric_cols[1]:
                        st.metric("7-Day High", f"${data['high'].max():.2f}")
                    with metric_cols[2]:
                        st.metric("7-Day Low", f"${data['low'].min():.2f}")
                    
                    # Chart section
                    st.subheader(f"📈 {ticker} - 7-Day Closing Price Trend")
                    
                    # Prepare data for chart
                    chart_data = data.set_index('datetime')['close']
                    
                    # Display the line chart
                    st.line_chart(
                        chart_data,
                        height=400,
                        use_container_width=True
                    )
                    
                    # Data table
                    with st.expander("📋 View Raw Data"):
                        display_data = data[['datetime', 'open', 'high', 'low', 'close', 'volume']].copy()
                        display_data['datetime'] = display_data['datetime'].dt.strftime('%Y-%m-%d')
                        display_data.columns = ['Date', 'Open', 'High', 'Low', 'Close', 'Volume']
                        
                        # Format price columns
                        for col in ['Open', 'High', 'Low', 'Close']:
                            display_data[col] = display_data[col].apply(lambda x: f"${x:.2f}")
                        
                        # Format volume
                        display_data['Volume'] = display_data['Volume'].apply(lambda x: f"{x:,.0f}" if pd.notna(x) else "N/A")
                        
                        st.dataframe(display_data, use_container_width=True, hide_index=True)
                    
                    # Additional info
                    st.info(f"📊 Showing {len(data)} trading days of data for {ticker}")
        else:
            st.warning("⚠️ Please enter a stock ticker symbol.")
    
    # Footer
    st.markdown("---")
    st.markdown(
        "💡 **Tip:** Try popular stocks like AAPL (Apple), TSLA (Tesla), GOOGL (Google), or MSFT (Microsoft)"
    )
    st.markdown(
        "📊 Data provided by [Twelve Data](https://twelvedata.com/) • "
        "⚡ Built with [Streamlit](https://streamlit.io/)"
    )

if __name__ == "__main__":
    main()
