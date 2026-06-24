# 📈 US Stock Market Analysis Dashboard

An interactive Streamlit dashboard analyzing daily price data for major US stocks, indices, and commodities (2020–2024) — built on top of an exploratory data analysis notebook.

## 🔍 What it does
- Cleans and parses messy real-world financial data (mixed date formats, comma-formatted numbers, missing values)
- Calculates 7-day and 30-day moving averages per asset
- Computes daily returns and volatility (standard deviation of returns)
- Normalizes prices to compare relative performance across assets on one chart
- Visualizes cross-asset correlation with an interactive heatmap
- Shows the distribution of daily returns for any selected asset

## 🛠️ Tech stack
- **Python** · pandas · NumPy
- **Streamlit** for the interactive web app
- **Plotly** for interactive charts

## 📊 Assets covered
Stocks & Indices: Nasdaq 100, S&P 500, Apple, Tesla, Microsoft, Google, Nvidia, Berkshire Hathaway, Netflix, Amazon, Meta
Commodities & Crypto: Bitcoin, Ethereum, Gold, Silver, Platinum, Copper, Crude Oil, Natural Gas

## ▶️ Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## 🌐 Live demo
[Add your Streamlit Community Cloud link here after deployment]

## 📁 Project structure
```
.
├── app.py                  # Streamlit dashboard
├── us_stock_analysis.ipynb # Original EDA notebook
├── US_Stock_Data.csv       # Dataset
├── requirements.txt
└── README.md
```

## 💡 Key insights
- Tech stocks (Apple, Microsoft, Meta) show strong positive correlation with the Nasdaq 100, while commodities like Gold move more independently.
- Tesla and Bitcoin exhibit noticeably higher daily volatility than traditional large-cap stocks.
- 30-day moving averages smooth out short-term noise and help visualize medium-term trend direction.

---
Built by Ahmad — Python Developer | Data Analysis & Automation | Web Scraping
