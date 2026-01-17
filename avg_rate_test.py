import pandas as pd

tickers_str = open('tickers_2_nolower270day.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()

day = 270
x = 1
t_list = []

for i in range(len(tickers)):
    ticker_data = pd.read_csv('data/' + tickers[i] + "/" + tickers[i] + '_ticker_data.csv')

    sum = 0
    for j in range(len(ticker_data.index) - 270, len(ticker_data.index)):
        sum += abs(ticker_data["Close"].iloc[j - 1] / ticker_data["Close"].iloc[j])
    avg = sum / 270

    if avg >= x: t_list.append(tickers[i])

f=open('tickers_3_ratehigherx.txt', 'w')
f.write("\n".join(t_list))
f.close()