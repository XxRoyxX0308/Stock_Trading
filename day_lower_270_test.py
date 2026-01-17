import yfinance as yf
import pandas as pd
import glob
import os

tickers_str = open('tickers_1_candownload.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()


def download(stock):
    if not glob.glob(os.path.join('data', tickers[stock])):
        os.mkdir('data/' + tickers[stock])

    ticker_data = yf.download(tickers[stock], period='max', auto_adjust=False)
    ticker_data.columns = ticker_data.columns.get_level_values(0)
    ticker_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_ticker_data.csv')
    return pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_ticker_data.csv')


day = 270
t_list = []

for i in range(len(tickers)):
    try:
        ticker_data = pd.read_csv('data/' + tickers[i] + "/" + tickers[i] + '_ticker_data.csv')
    except:
        ticker_data = download(i)

    if len(ticker_data.index) > 270: t_list.append(tickers[i])
    
f = open('tickers_2_nolower270day.txt', 'w')
f.write("\n".join(t_list))
f.close()

