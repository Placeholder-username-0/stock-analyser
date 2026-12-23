import matplotlib.pyplot as plt
import yfinance as yf
import streamlit as st
from datetime import date, timedelta

Trading_Days = 252
Warmup_Days = 420

Preset_Days = {
    "5 Days": 5,
    "1 Month": 30,
    "3 Months": 91,
    "1 Year" : 365,
    "5 Years": 1826
}

#Loading the Data, and using Cache so that data is not reloaded every time

@st.cache_data
def load_prices(ticker, start, end):
    stock = yf.Ticker(ticker)
    return stock.history(start = start - timedelta(days=Warmup_Days), end = end + timedelta(days=1), auto_adjust=False)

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

def sma(prices,window):
    return prices.rolling(window).mean()

def ema(prices,span):
    return prices.ewm(span=span, adjust = False).mean()

def macd(prices, fast=12, slow=26, signal=9):
    macd_line=ema(prices,fast)-ema(prices,slow)
    signal_line = ema(macd_line, signal)
    histogram=macd_line-signal_line

    return macd_line,signal_line,histogram

def add_indicators(df,ema_span):
    out=df.copy()
    close= out["Close"]
    out["SMA 50"] = sma(close , 50)
    out["SMA 200"] = sma(close , 200)
    out[f"EMA {ema_span}"] = ema(close, ema_span)
    out["MACD"], out["Signal"], out["Histogram"] = macd(close)

    return out

def trim_to_window(df, start_date):
    return df[df.index.date >=start_date]

#Chart

def make_chart(window, overlays, ema_span, ticker, currency):
    fig, (ax_price, ax_macd) = plt.subplots(2,1,sharex=True, figsize=(10,7), gridspec_kw={"height_ratios":[3,1]})

    ax_price.plot(window.index, window["Close"], label="Close")
    if "SMA 50" in overlays:
        ax_price.plot(window.index, window["SMA 50"], label="SMA 50")
    if "SMA 200" in overlays:
        ax_price.plot(window.index, window["SMA 200"], label="SMA 200")
    if "EMA" in overlays:
        ax_price.plot(window.index, window[f"EMA {ema_span}"], label=f"EMA{ema_span}")

    ax_price.set_title(f"Closing Price of {ticker}")
    ax_price.set_ylabel(f"Price ({currency})" if currency else "Price")
    ax_price.legend()
    ax_price.grid(alpha = 0.3)

    ax_macd.bar(window.index, window["Histogram"], width = 0.8, color="grey", alpha=0.5, label="Histogram")
    ax_macd.plot(window.index, window["MACD"], label="MACD")
    ax_macd.plot(window.index, window["Signal"], label = "Signal")
    ax_macd.set_ylabel("MACD")
    ax_macd.legend(loc="upper left")
    ax_macd.grid(alpha = 0.3)

    fig.tight_layout()
    return fig

#Making the StreamLit Page

st.title("Stock Analyser")

ticker = st.text_input("Ticker (e.g. MSFT)", value='MSFT').strip().upper()

choice = st.radio("Period", ["5 Days", "1 Month", "3 Months", "1 Year", "5 Years", "Max", "Custom"],index=3,horizontal=True)

end_date = date.today()
if choice == "Custom":
    col1, col2 = st.columns(2)
    start_date = col1.date_input("Start Date", value = end_date - timedelta(days=365))
    end_date = col2.date_input("End Date", value=end_date)
elif choice=="Max":
    start_date = date(1975, 1, 1)
else:
    start_date = end_date - timedelta(days=Preset_Days[choice])

overlays = st.multiselect("Overlays",["SMA 50", "SMA 200", "EMA"], default=["SMA 50", "SMA 200"])
ema_span = st.slider("EMA span (days)", min_value=5, max_value=100, value=20)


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

df = trim_to_window(add_indicators(df, ema_span), start_date)
if df.empty:
    st.error("No trading days in this period. Try a longer one.")
    st.stop()

currency = load_currency(ticker)
returns = daily_returns(df["Adj Close"])


st.subheader("Summary")
m1, m2, m3 = st.columns(3)
m1.metric("Average Daily Return", f"{mean_daily_returns(returns):.2%}")
m2.metric("Daily Volatility", f"{daily_volatility(returns):.2%}")
m3.metric("Annualised Volatility", f"{annual_volatility(returns):.2%}")

st.subheader("Price and Indicators")
st.pyplot(make_chart(df, overlays, ema_span, ticker, currency))

st.caption("NOT INVESTMENT ADVICE")
