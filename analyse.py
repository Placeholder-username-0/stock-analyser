import yfinance as yf
import pandas as pd
import matplotlib as mp
import matplotlib.pyplot as plt

print("Enter ticker: ")
ticker=input()

dat = yf.Ticker(ticker)
hist=dat.history(start="2010-12-04",end="2011-08-06", auto_adjust=False)

hist["Close"].plot.line()

# plt.savefig("MSFTplot.png")
plt.show()
