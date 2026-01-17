import pandas as pd
import os
import glob
import warnings

warnings.filterwarnings('ignore')

tickers_str = open('data/tickers.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()

stock = 0
ticker_data = pd.DataFrame()
kd_day_data = pd.DataFrame(columns=["RSV", "K", "D"])
kd_week_data = pd.DataFrame(columns=["RSV", "K", "D"])
kd_month_data = pd.DataFrame(columns=["RSV", "K", "D"])
macd_data = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"])



def load():
    global ticker_data
    global kd_day_data
    global kd_week_data
    global kd_month_data
    global macd_data


    ticker_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_ticker_data.csv')


    kd_day_N = 9
    
    if not glob.glob(os.path.join('data/' + tickers[stock], tickers[stock] + '_kd_day_data.csv')):
        kd_day_data['RSV'] = ((ticker_data['Close'] - ticker_data['Low'].rolling(kd_day_N).min()) / (ticker_data['High'].rolling(kd_day_N).max() - ticker_data['Low'].rolling(kd_day_N).min())) * 100
        kd_day_data['RSV'] = kd_day_data['RSV'].fillna(50)

        kd_day_data['K'].iloc[0] = 50
        kd_day_data['D'].iloc[0] = 50
        for i in range(1, len(kd_day_data.index)):
            kd_day_data['K'].iloc[i] = (kd_day_data['K'].iloc[i - 1] * 2 / 3) + (kd_day_data['RSV'].iloc[i] * 1 / 3)
            kd_day_data['D'].iloc[i] = (kd_day_data['D'].iloc[i - 1] * 2 / 3) + (kd_day_data['K'].iloc[i] * 1 / 3)

        kd_day_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_day_data.csv')
    else:   
        kd_day_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_kd_day_data.csv')
        kd_day_data = kd_day_data.drop(columns = kd_day_data.columns[0])
        
                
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
            

    if not glob.glob(os.path.join('data/' + tickers[stock], tickers[stock] + '_macd_data.csv')):
        macd_data['EMA12'] = ticker_data['Close'].ewm(12).mean()
        macd_data['EMA26'] = ticker_data['Close'].ewm(26).mean()
        macd_data['DIF'] = macd_data['EMA12'] - macd_data['EMA26']
        macd_data['MACD'] = macd_data['DIF'].ewm(9).mean()
        macd_data['OSC'] = macd_data['DIF'] - macd_data['MACD']

        macd_data.to_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_macd_data.csv')
    else:
        macd_data = pd.read_csv('data/' + tickers[stock] + "/" + tickers[stock] + '_macd_data.csv')


success = []
fall = []
for _ in range(len(tickers)):
    stock = _
    load()
    day_long = len(ticker_data.index)

    #print(tickers[stock])
    is_low = False
    is_buy = False
    price_buy = 0
    day_buy = 0
    price_sell = 0
    price_sell_max = 0
    day_sell = 0
    for i in range(3, day_long):
        """
        if kd_month_data['K'].iloc[i] <= 6 and is_low == False and is_buy == False:
            is_low = True
        
        if is_low and kd_month_data['K'].iloc[i] >= 20 and is_buy == False:
            is_low = False
            is_buy = True
            price_buy = ticker_data["Close"].iloc[i]
            day_buy = i
        
            
        if is_buy:
            price_sell = ticker_data["Close"].iloc[i]
            price_sell_max = max(price_sell_max, kd_month_data['K'].iloc[i])

        if is_buy and kd_month_data['K'].iloc[i] >= 70:
            is_buy = False
            price_sell_max = 0
            day_sell = i
            success.append([day_sell-day_buy, price_buy, price_sell, price_sell/price_buy])
            #print(price_buy, price_sell, day_buy, price_sell/price_buy)

        if is_buy and price_sell_max-kd_month_data['K'].iloc[i] > 9:
            is_buy = False
            price_sell_max = 0
            day_sell = i
            fall.append((day_sell-day_buy, price_buy, price_sell, price_sell/price_buy))
            #print(price_buy, price_sell, day_buy, price_sell/price_buy, "Fall")
        """


        aha = (kd_week_data['K'].iloc[i] - kd_week_data['D'].iloc[i]) - (kd_week_data['K'].iloc[i - 3] - kd_week_data['D'].iloc[i - 3])
        #print(aha, ticker_data["Close"].iloc[i])
        if kd_week_data['K'].iloc[i] <= 25 and is_low == False and is_buy == False:
            is_low = True
        
        if is_low and aha >= 5 and is_buy == False:
            is_low = False
            is_buy = True
            price_buy = ticker_data["Close"].iloc[i]
            day_buy = i


        if is_buy:
            price_sell = ticker_data["Close"].iloc[i]
            price_sell_max = max(price_sell_max, kd_week_data['K'].iloc[i])

        if is_buy and kd_week_data['K'].iloc[i] >= 70:
            is_buy = False
            price_sell_max = 0
            day_sell = i
            success.append([day_sell-day_buy, price_buy, price_sell, price_sell/price_buy])
            #print(price_buy, price_sell, day_buy, price_sell/price_buy)

        if is_buy and price_sell_max-kd_week_data['K'].iloc[i] > 20:
            is_buy = False
            price_sell_max = 0
            day_sell = i
            fall.append((day_sell-day_buy, price_buy, price_sell, price_sell/price_buy))
            #print(price_buy, price_sell, day_buy, price_sell/price_buy, "Fall")

print("Success")
success_avg = 1
success_day_avg = 0
for i in success:
    #print(i[0], i[3])
    success_avg += i[3]
    success_day_avg += i[0]
success_rate = pow(success_avg, 1/len(success))
print(len(success), success_day_avg/len(success), success_rate)

print("Fall")
fall_avg = 1
fall_day_avg = 0
for i in fall:
    #print(i[0], i[3])
    fall_avg += i[3]
    fall_day_avg += i[0]
fall_rate = pow(fall_avg, 1/len(fall))
print(len(fall), fall_day_avg/len(fall), fall_rate)

print("Probability")
probability = len(success)/(len(success)+len(fall))*success_rate+len(fall)/(len(success)+len(fall))*fall_rate
print(len(success)/(len(success)+len(fall)), (success_day_avg+fall_day_avg)/(len(success)+len(fall)), probability, pow(probability, 1/((success_day_avg+fall_day_avg)/(len(success)+len(fall)))))