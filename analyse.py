from locale import currency

import matplotlib.pyplot as plt
import yfinance as yf
import streamlit as st
from datetime import date, timedelta

Trading_Days = 252

#Loading the Data, and using Cache so that data is not reloaded every time

@st.cache_data
def load_prices(ticker, start, end):
    stock = yf.Ticker(ticker)
    return stock.history(start = start, end = end + timedelta(days=1), auto_adjust=False)

@st.cache_data
def load_currency(ticker):
    return yf.Ticker(ticker).info.get("currency","")

#All the Functions

def daily_returns(adj_close):
    return adj_close.pct_change().dropna()

def mean_daily_returns(returns):
    return returns.mean()

def daily_volatility(returns):
    return returns.std()

def annual_volatility(returns):
    return daily_volatility(returns)*Trading_Days**0.5

#Making the StreamLit Page

st.title("Stock Analyser")

ticker = st.text_input("Ticker (e.g. MSFT)", value='MSFT').strip().upper()
col1, col2 = st.columns(2)
start_date = col1.date_input("Start Date", value=date.today() - timedelta(days=365))
end_date = col2.date_input("End Date", value=date.today())

if not ticker:
    st.warning("Enter a Ticker")
    st.stop()
if start_date >= end_date:
    st.error("The start date must be before the end date")
    st.stop()

df = load_prices(ticker, start_date, end_date)
if df.empty:
    st.error(f"No Data Found for {ticker} between these dates. Check the Ticker and Dates")
    st.stop()

currency = load_currency(ticker)
returns = daily_returns(df["Adj Close"])

st.subheader("Summary")
m1, m2, m3 = st.columns(3)
m1.metric("Average Daily Return", f"{mean_daily_returns(returns):.2%}")
m2.metric("Daily Volatility", f"{daily_volatility(returns):.2%}")
m3.metric("Annualised Volatility", f"{annual_volatility(returns):.2%}")

st.subheader("Closing Price")
fig, ax = plt.subplots()
df["Close"].plot.line(ax=ax)
ax.set_title(f"Closing Price Graph of {ticker}")
ax.set_ylabel(f"Closing Price ({currency})" if currency else "Closing Price")
st.pyplot(fig)

st.caption("NOT INVESTMENT ADVICE")
