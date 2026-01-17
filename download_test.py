import yfinance as yf

tickers_str = open('tickers-all.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()

f=open('123.txt','w')
for i in range(len(tickers)):
    try:
        ticker = yf.download(tickers[i], '1212-12-12', '2121-12-12', auto_adjust=False)
        ticker['Open'].iloc[0]
        f.write(tickers[i]+"\n")
    except:
        pass
f.close()



"""
import yfinance as yf
import pandas

tickers_str = open('tickers_0_list copy.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()

ticker = yf.download(tickers, period='max', threads=True)

f = open('tickers_1_candownload.txt','w')
f.write("\n".join(ticker["Open"].iloc[-1][ticker["Open"].iloc[-1].notna()].index))
f.close()
"""