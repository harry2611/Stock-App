# 📈 Stock Price Visualizer

A Streamlit web application that visualizes 7 days of historical stock price data using the Twelve Data API.

## Features

- 📊 Real-time stock data visualization
- 📈 Interactive line charts showing 7-day price trends
- 💰 Current price with change indicators
- 📋 Raw data table view
- 🔍 Stock information display (exchange, currency, type)
- ⚡ Fast and responsive UI

## Screenshot

![Stock Price Visualizer](screenshot.png)

## Setup

### Prerequisites

- Python 3.7+
- Twelve Data API key (free tier available)

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd "STOCK APP"
```

2. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install streamlit requests pandas python-dotenv
```

4. Set up your API key:
   - Get a free API key from [Twelve Data](https://twelvedata.com/)
   - Create a `.env` file in the project root:
```bash
TWELVE_DATA_API_KEY=your_api_key_here
```

### Running the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. Enter a stock ticker symbol (e.g., AAPL, TSLA, GOOGL)
2. Click "📊 Get Data" or press Enter
3. View the interactive chart and stock information
4. Expand "📋 View Raw Data" to see detailed price data

## API Information

This app uses the [Twelve Data API](https://twelvedata.com/) which provides:
- 800 free API calls per day
- Up to 8 calls per minute
- Real-time and historical stock data

## Tech Stack

- **Frontend**: Streamlit
- **Data Processing**: Pandas
- **API**: Twelve Data
- **Charts**: Streamlit native charting
- **Environment**: Python-dotenv

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

## Disclaimer

This application is for educational and informational purposes only. It should not be used as the sole basis for investment decisions. Always consult with a qualified financial advisor before making investment decisions.
