import yfinance as yf
import pandas as pd
import glob
import os
import warnings

warnings.filterwarnings('ignore')

tickers_str = open('data/tickers-all.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()

start_date = '1212-12-12'
end_date = '2121-12-12'

ticker_data = pd.DataFrame()
kd_day_data = pd.DataFrame(columns=["RSV", "K", "D"])
kd_week_data = pd.DataFrame(columns=["RSV", "K", "D"])
kd_month_data = pd.DataFrame(columns=["RSV", "K", "D"])
macd_data = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"])



def download(stock):
    global ticker_data


    if not glob.glob(os.path.join('data', tickers[stock])):
        os.mkdir('data/' + tickers[stock])

    ticker_data = yf.download(tickers[stock], start_date, end_date, auto_adjust=False)
    ticker_data.columns = ticker_data.columns.get_level_values(0)
    ticker_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_ticker_data.csv')
    ticker_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_ticker_data.csv')
    


def load(stock):
    global kd_day_data
    global kd_week_data
    global kd_month_data
    global macd_data


    kd_day_N = 9
    
    if not glob.glob(os.path.join('data/' + tickers[stock], tickers[stock] + '_kd_day_data.csv')):
        kd_day_data['RSV'] = ((ticker_data['Close'] - ticker_data['Low'].rolling(kd_day_N).min()) / (ticker_data['High'].rolling(kd_day_N).max() - ticker_data['Low'].rolling(kd_day_N).min())) * 100
        kd_day_data['RSV'] = kd_day_data['RSV'].fillna(50)

        kd_day_data['K'].iloc[0] = 50
        kd_day_data['D'].iloc[0] = 50
        for i in range(1, len(kd_day_data.index)):
            kd_day_data['K'].iloc[i] = (kd_day_data['K'].iloc[i - 1] * 2 / 3) + (kd_day_data['RSV'].iloc[i] * 1 / 3)
            kd_day_data['D'].iloc[i] = (kd_day_data['D'].iloc[i - 1] * 2 / 3) + (kd_day_data['K'].iloc[i] * 1 / 3)

        ##kd_day_N = 14
        ##kd_day_M = 3
        ##kd_day_data = pd.DataFrame(columns=["K", "D"])
        ##
        ##kd_day_data['K'] = ((ticker_data['Close'] - ticker_data['Low'].rolling(kd_day_N).min()) / (ticker_data['High'].rolling(kd_day_N).max() - ticker_data['Low'].rolling(kd_day_N).min())) * 100
        ##kd_day_data['K'] = kd_day_data['K'].fillna(50)
        ##kd_day_data['D'] = kd_day_data['K'].rolling(kd_day_M).mean()

        ##kd_day_N = 14
        ##kd_day_M = 3
        ##kd_day_K = 7
        ##kd_day_data = pd.DataFrame(columns=["C", "H", "L","K", "D"])
        ##
        ##kd_day_data['C'] = ticker_data['Close'].rolling(kd_day_K).mean()
        ##kd_day_data['H'] = ticker_data['High'].ewm(kd_day_K).mean()
        ##kd_day_data['L'] = ticker_data['Low'].ewm(kd_day_K).mean()
        ##kd_day_data['K'] = ((kd_day_data['C'] - kd_day_data['L'].rolling(kd_day_N).min()) / (kd_day_data['H'].rolling(kd_day_N).max() - kd_day_data['L'].rolling(kd_day_N).min())) * 100
        ##kd_day_data['K'] = kd_day_data['K'].fillna(50)
        ##kd_day_data['D'] = kd_day_data['K'].rolling(kd_day_M).mean()

        kd_day_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_day_data.csv')
    else:   
        kd_day_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_day_data.csv')
        kd_day_data = kd_day_data.drop(columns = kd_day_data.columns[0])
        
        kd_day_data = kd_day_data.drop(len(kd_day_data.index) - 1)
        for i in range(len(kd_day_data.index), len(ticker_data.index)):
            kd_day_data.loc[len(kd_day_data.index)] = [0, 0, 0]
            high = 0
            low = 12121212
            for j in range(i - kd_day_N + 1, i + 1):
                high = max(high, ticker_data['High'].iloc[j])
                low = min(low, ticker_data['Low'].iloc[j])

            kd_day_data['RSV'].iloc[i] = ((ticker_data['Close'].iloc[i] - low) / (high - low)) * 100
            kd_day_data['K'].iloc[i] = (kd_day_data['K'].iloc[i - 1] * 2 / 3) + (kd_day_data['RSV'].iloc[i] * 1 / 3)
            kd_day_data['D'].iloc[i] = (kd_day_data['D'].iloc[i - 1] * 2 / 3) + (kd_day_data['K'].iloc[i] * 1 / 3)

        kd_day_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_day_data.csv')
        
                
    kd_week_N = 9
    kd_week_M = 7
    kd_week_K_avg = 0
    kd_week_D_avg = 0
        
    if not glob.glob(os.path.join('data/' + tickers[stock], tickers[stock] + '_kd_week_data.csv')):
        kd_week_data['RSV'] = ((ticker_data['Close'] - ticker_data['Low'].rolling(kd_week_N * kd_week_M).min()) / (ticker_data['High'].rolling(kd_week_N * kd_week_M).max() - ticker_data['Low'].rolling(kd_week_N * kd_week_M).min())) * 100
        kd_week_data['RSV'] = kd_week_data['RSV'].fillna(50)

        for i in range(kd_week_M):
            kd_week_data['K'].iloc[i] = 50
            kd_week_data['D'].iloc[i] = 50
        for i in range(kd_week_M, len(kd_week_data.index)):
            kd_week_K_avg = 0
            kd_week_D_avg = 0
            for j in range(i - kd_week_M, i):
                kd_week_K_avg += kd_week_data['K'].iloc[j]
                kd_week_D_avg += kd_week_data['D'].iloc[j]
            kd_week_K_avg /= kd_week_M
            kd_week_D_avg /= kd_week_M
            
            kd_week_data['K'].iloc[i] = (kd_week_K_avg * 2 / 3) + (kd_week_data['RSV'].iloc[i] * 1 / 3)
            kd_week_data['D'].iloc[i] = (kd_week_D_avg * 2 / 3) + (kd_week_data['K'].iloc[i] * 1 / 3)

        kd_week_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_week_data.csv')
    else:
        kd_week_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_week_data.csv')
        kd_week_data = kd_week_data.drop(columns = kd_week_data.columns[0])

        kd_week_data = kd_week_data.drop(len(kd_week_data.index) - 1)
        for i in range(len(kd_week_data.index), len(ticker_data.index)):
            kd_week_data.loc[len(kd_week_data.index)] = [0, 0, 0]
            high = 0
            low = 12121212
            for j in range(i - kd_week_N * kd_week_M + 1, i + 1):
                high = max(high, ticker_data['High'].iloc[j])
                low = min(low, ticker_data['Low'].iloc[j])

            kd_week_K_avg = 0
            kd_week_D_avg = 0
            for j in range(i - kd_week_M, i):
                kd_week_K_avg += kd_week_data['K'].iloc[j]
                kd_week_D_avg += kd_week_data['D'].iloc[j]
            kd_week_K_avg /= kd_week_M
            kd_week_D_avg /= kd_week_M

            kd_week_data['RSV'].iloc[i] = ((ticker_data['Close'].iloc[i] - low) / (high - low)) * 100
            kd_week_data['K'].iloc[i] = (kd_week_K_avg * 2 / 3) + (kd_week_data['RSV'].iloc[i] * 1 / 3)
            kd_week_data['D'].iloc[i] = (kd_week_D_avg * 2 / 3) + (kd_week_data['K'].iloc[i] * 1 / 3)

        kd_week_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_week_data.csv')
        

    kd_month_N = 9
    kd_month_M = 30
    kd_month_K_avg = 0
    kd_month_D_avg = 0
        
    if not glob.glob(os.path.join('data/' + tickers[stock], tickers[stock] + '_kd_month_data.csv')):
        kd_month_data['RSV'] = ((ticker_data['Close'] - ticker_data['Low'].rolling(kd_month_N * kd_month_M).min()) / (ticker_data['High'].rolling(kd_month_N * kd_month_M).max() - ticker_data['Low'].rolling(kd_month_N * kd_month_M).min())) * 100
        kd_month_data['RSV'] = kd_month_data['RSV'].fillna(50)

        for i in range(kd_month_M):
            kd_month_data['K'].iloc[i] = 50
            kd_month_data['D'].iloc[i] = 50
        for i in range(kd_month_M, len(kd_month_data.index)):
            kd_month_K_avg = 0
            kd_month_D_avg = 0
            for j in range(i - kd_month_M, i):
                kd_month_K_avg += kd_month_data['K'].iloc[j]
                kd_month_D_avg += kd_month_data['D'].iloc[j]
            kd_month_K_avg /= kd_month_M
            kd_month_D_avg /= kd_month_M
            
            kd_month_data['K'].iloc[i] = (kd_month_K_avg * 2 / 3) + (kd_month_data['RSV'].iloc[i] * 1 / 3)
            kd_month_data['D'].iloc[i] = (kd_month_D_avg * 2 / 3) + (kd_month_data['K'].iloc[i] * 1 / 3)

        kd_month_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_month_data.csv')
    else:
        kd_month_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_month_data.csv')
        kd_month_data = kd_month_data.drop(columns = kd_month_data.columns[0])
        
        kd_month_data = kd_month_data.drop(len(kd_month_data.index) - 1)
        for i in range(len(kd_month_data.index), len(ticker_data.index)):
            kd_month_data.loc[len(kd_month_data.index)] = [0, 0, 0]
            high = 0
            low = 12121212
            for j in range(i - kd_month_N * kd_month_M + 1, i + 1):
                high = max(high, ticker_data['High'].iloc[j])
                low = min(low, ticker_data['Low'].iloc[j])
                
            kd_month_K_avg = 0
            kd_month_D_avg = 0
            for j in range(i - kd_month_M, i):
                kd_month_K_avg += kd_month_data['K'].iloc[j]
                kd_month_D_avg += kd_month_data['D'].iloc[j]
            kd_month_K_avg /= kd_month_M
            kd_month_D_avg /= kd_month_M

            kd_month_data['RSV'].iloc[i] = ((ticker_data['Close'].iloc[i] - low) / (high - low)) * 100
            kd_month_data['K'].iloc[i] = (kd_month_K_avg * 2 / 3) + (kd_month_data['RSV'].iloc[i] * 1 / 3)
            kd_month_data['D'].iloc[i] = (kd_month_D_avg * 2 / 3) + (kd_month_data['K'].iloc[i] * 1 / 3)

        kd_month_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_month_data.csv')
            

    if not glob.glob(os.path.join('data/' + tickers[stock], tickers[stock] + '_macd_data.csv')):
        macd_data['EMA12'] = ticker_data['Close'].ewm(12).mean()
        macd_data['EMA26'] = ticker_data['Close'].ewm(26).mean()
        macd_data['DIF'] = macd_data['EMA12'] - macd_data['EMA26']
        macd_data['MACD'] = macd_data['DIF'].ewm(9).mean()
        macd_data['OSC'] = macd_data['DIF'] - macd_data['MACD']

        macd_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_macd_data.csv')
    else:
        macd_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_macd_data.csv')
        
        macd_data = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"])
        
        macd_data['EMA12'] = ticker_data['Close'].ewm(12).mean()
        macd_data['EMA26'] = ticker_data['Close'].ewm(26).mean()
        macd_data['DIF'] = macd_data['EMA12'] - macd_data['EMA26']
        macd_data['MACD'] = macd_data['DIF'].ewm(9).mean()
        macd_data['OSC'] = macd_data['DIF'] - macd_data['MACD']
        
        macd_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_macd_data.csv')



for stock in range(len(tickers)):
    ticker_data = pd.DataFrame()
    kd_day_data = pd.DataFrame(columns=["RSV", "K", "D"])
    kd_week_data = pd.DataFrame(columns=["RSV", "K", "D"])
    kd_month_data = pd.DataFrame(columns=["RSV", "K", "D"])
    macd_data = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"])
    print(tickers[stock])
    try:
        download(stock)
        load(stock)
    except:
        pass
