import yfinance as yf
import pygame
import math
import pandas as pd
import sys
import os
import glob
import warnings

warnings.filterwarnings('ignore')

tickers_str = open('data/tickers.txt')
tickers = tickers_str.read().split('\n')
tickers_str.close()

stock = [0 for _ in range(4)]
stock_save = [[] for _ in range(4)]
day_long = [0 for _ in range(4)]
day_long_max = [0 for _ in range(4)]
choose_list = []
text = ''
text_input_box = [0 for _ in range(4)]
text_box_clicked = [False for _ in range(4)]
text_box_clicked_bool = 0

start_date = '1212-12-12'
end_date = '2121-12-12'

font_size = 18
wheel_times = 0
wheel_bool = 0

quote_screen_height = 150
quote_screen_border_top = 30

KD_Day_local = 1
KD_Day_screen_height = 70
KD_Day_screen_border_top_original = 30
KD_Day_screen_border_top = 0

KD_Week_local = 2
KD_Week_screen_height = 70
KD_Week_screen_border_top_original = 30
KD_Week_screen_border_top = 0

KD_Month_local = 3
KD_Month_screen_height = 80
KD_Month_screen_border_top_original = 30
KD_Month_screen_border_top = 0

MACD_local = 4
MACD_screen_height = 80
MACD_screen_border_top_original = 30
MACD_screen_border_top = 0

screen_width = 890
screen_height = 0
screen_border_left = 10
screen_border_left_original = 10
screen_border_top = 30
screen_border_top_original = 30
screen_border_right = 60
screen_border_bottom = 30

screen_list = [('quote', quote_screen_height)]

ticker_width = 5
ticker_border_x = 1

ticker_data = [pd.DataFrame() for _ in range(4)]
kd_day_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
kd_week_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
kd_month_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
macd_data = [pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"]) for _ in range(4)]



def download(download_bool = 0):
    global stock
    global stock_save
    global day_long
    global day_long_max
    global buy_sell
    global ticker_data

    
    save_str = open('save-4.txt')
    save = save_str.read().split('\n')
    save_str.close()
    stock = [int(save[_]) for _ in range(4)]
    
    for k in range(4):
        if not glob.glob(os.path.join('data', tickers[stock[k]])):
            os.mkdir('data/' + tickers[stock[k]])
        
        if download_bool or not glob.glob(os.path.join('data/' + tickers[stock[k]], tickers[stock[k]] + '_ticker_data.csv')):
            ticker_data[k] = yf.download(tickers[stock[k]], start_date, end_date, auto_adjust=False)
            ticker_data[k].columns = ticker_data[k].columns.get_level_values(0)
            ticker_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_ticker_data.csv')

        ticker_data[k] = pd.read_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_ticker_data.csv')

        day_long[k] = len(ticker_data[k].index)
        day_long_max[k] = len(ticker_data[k].index)



def load(load_bool = 0):
    global kd_day_data
    global kd_week_data
    global kd_month_data
    global macd_data


    for k in range(4):
        kd_day_N = 9
        
        if not glob.glob(os.path.join('data/' + tickers[stock[k]], tickers[stock[k]] + '_kd_day_data.csv')):
            kd_day_data[k]['RSV'] = ((ticker_data[k]['Close'] - ticker_data[k]['Low'].rolling(kd_day_N).min()) / (ticker_data[k]['High'].rolling(kd_day_N).max() - ticker_data[k]['Low'].rolling(kd_day_N).min())) * 100
            kd_day_data[k]['RSV'] = kd_day_data[k]['RSV'].fillna(50)

            kd_day_data[k]['K'].iloc[0] = 50
            kd_day_data[k]['D'].iloc[0] = 50
            for i in range(1, len(kd_day_data[k].index)):
                kd_day_data[k]['K'].iloc[i] = (kd_day_data[k]['K'].iloc[i - 1] * 2 / 3) + (kd_day_data[k]['RSV'].iloc[i] * 1 / 3)
                kd_day_data[k]['D'].iloc[i] = (kd_day_data[k]['D'].iloc[i - 1] * 2 / 3) + (kd_day_data[k]['K'].iloc[i] * 1 / 3)

            ##kd_day_N = 14
            ##kd_day_M = 3
            ##kd_day_data[k] = pd.DataFrame(columns=["K", "D"])
            ##
            ##kd_day_data[k]['K'] = ((ticker_data[k]['Close'] - ticker_data[k]['Low'].rolling(kd_day_N).min()) / (ticker_data[k]['High'].rolling(kd_day_N).max() - ticker_data[k]['Low'].rolling(kd_day_N).min())) * 100
            ##kd_day_data[k]['K'] = kd_day_data[k]['K'].fillna(50)
            ##kd_day_data[k]['D'] = kd_day_data[k]['K'].rolling(kd_day_M).mean()

            ##kd_day_N = 14
            ##kd_day_M = 3
            ##kd_day_K = 7
            ##kd_day_data[k] = pd.DataFrame(columns=["C", "H", "L","K", "D"])
            ##
            ##kd_day_data[k]['C'] = ticker_data[k]['Close'].rolling(kd_day_K).mean()
            ##kd_day_data[k]['H'] = ticker_data[k]['High'].ewm(kd_day_K).mean()
            ##kd_day_data[k]['L'] = ticker_data[k]['Low'].ewm(kd_day_K).mean()
            ##kd_day_data[k]['K'] = ((kd_day_data[k]['C'] - kd_day_data[k]['L'].rolling(kd_day_N).min()) / (kd_day_data[k]['H'].rolling(kd_day_N).max() - kd_day_data[k]['L'].rolling(kd_day_N).min())) * 100
            ##kd_day_data[k]['K'] = kd_day_data[k]['K'].fillna(50)
            ##kd_day_data[k]['D'] = kd_day_data[k]['K'].rolling(kd_day_M).mean()

            kd_day_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_day_data.csv')
        else:   
            kd_day_data[k] = pd.read_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_day_data.csv')
            kd_day_data[k] = kd_day_data[k].drop(columns = kd_day_data[k].columns[0])
            
            if load_bool:
                kd_day_data[k] = kd_day_data[k].drop(len(kd_day_data[k].index) - 1)
                for i in range(len(kd_day_data[k].index), len(ticker_data[k].index)):
                    kd_day_data[k].loc[len(kd_day_data[k].index)] = [0, 0, 0]
                    high = 0
                    low = 12121212
                    for j in range(i - kd_day_N + 1, i + 1):
                        high = max(high, ticker_data[k]['High'].iloc[j])
                        low = min(low, ticker_data[k]['Low'].iloc[j])

                    kd_day_data[k]['RSV'].iloc[i] = ((ticker_data[k]['Close'].iloc[i] - low) / (high - low)) * 100
                    kd_day_data[k]['K'].iloc[i] = (kd_day_data[k]['K'].iloc[i - 1] * 2 / 3) + (kd_day_data[k]['RSV'].iloc[i] * 1 / 3)
                    kd_day_data[k]['D'].iloc[i] = (kd_day_data[k]['D'].iloc[i - 1] * 2 / 3) + (kd_day_data[k]['K'].iloc[i] * 1 / 3)

                kd_day_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_day_data.csv')
            
                    
        kd_week_N = 9
        kd_week_M = 7
        kd_week_K_avg = 0
        kd_week_D_avg = 0
            
        if not glob.glob(os.path.join('data/' + tickers[stock[k]], tickers[stock[k]] + '_kd_week_data.csv')):
            kd_week_data[k]['RSV'] = ((ticker_data[k]['Close'] - ticker_data[k]['Low'].rolling(kd_week_N * kd_week_M).min()) / (ticker_data[k]['High'].rolling(kd_week_N * kd_week_M).max() - ticker_data[k]['Low'].rolling(kd_week_N * kd_week_M).min())) * 100
            kd_week_data[k]['RSV'] = kd_week_data[k]['RSV'].fillna(50)

            for i in range(kd_week_M):
                kd_week_data[k]['K'].iloc[i] = 50
                kd_week_data[k]['D'].iloc[i] = 50
            for i in range(kd_week_M, len(kd_week_data[k].index)):
                kd_week_K_avg = 0
                kd_week_D_avg = 0
                for j in range(i - kd_week_M, i):
                    kd_week_K_avg += kd_week_data[k]['K'].iloc[j]
                    kd_week_D_avg += kd_week_data[k]['D'].iloc[j]
                kd_week_K_avg /= kd_week_M
                kd_week_D_avg /= kd_week_M
                
                kd_week_data[k]['K'].iloc[i] = (kd_week_K_avg * 2 / 3) + (kd_week_data[k]['RSV'].iloc[i] * 1 / 3)
                kd_week_data[k]['D'].iloc[i] = (kd_week_D_avg * 2 / 3) + (kd_week_data[k]['K'].iloc[i] * 1 / 3)

            kd_week_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_week_data.csv')
        else:
            kd_week_data[k] = pd.read_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_week_data.csv')
            kd_week_data[k] = kd_week_data[k].drop(columns = kd_week_data[k].columns[0])
            
            if load_bool:
                kd_week_data[k] = kd_week_data[k].drop(len(kd_week_data[k].index) - 1)
                for i in range(len(kd_week_data[k].index), len(ticker_data[k].index)):
                    kd_week_data[k].loc[len(kd_week_data[k].index)] = [0, 0, 0]
                    high = 0
                    low = 12121212
                    for j in range(i - kd_week_N * kd_week_M + 1, i + 1):
                        high = max(high, ticker_data[k]['High'].iloc[j])
                        low = min(low, ticker_data[k]['Low'].iloc[j])

                    kd_week_K_avg = 0
                    kd_week_D_avg = 0
                    for j in range(i - kd_week_M, i):
                        kd_week_K_avg += kd_week_data[k]['K'].iloc[j]
                        kd_week_D_avg += kd_week_data[k]['D'].iloc[j]
                    kd_week_K_avg /= kd_week_M
                    kd_week_D_avg /= kd_week_M

                    kd_week_data[k]['RSV'].iloc[i] = ((ticker_data[k]['Close'].iloc[i] - low) / (high - low)) * 100
                    kd_week_data[k]['K'].iloc[i] = (kd_week_K_avg * 2 / 3) + (kd_week_data[k]['RSV'].iloc[i] * 1 / 3)
                    kd_week_data[k]['D'].iloc[i] = (kd_week_D_avg * 2 / 3) + (kd_week_data[k]['K'].iloc[i] * 1 / 3)

                kd_week_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_week_data.csv')
            

        kd_month_N = 9
        kd_month_M = 30
        kd_month_K_avg = 0
        kd_month_D_avg = 0
            
        if not glob.glob(os.path.join('data/' + tickers[stock[k]], tickers[stock[k]] + '_kd_month_data.csv')):
            kd_month_data[k]['RSV'] = ((ticker_data[k]['Close'] - ticker_data[k]['Low'].rolling(kd_month_N * kd_month_M).min()) / (ticker_data[k]['High'].rolling(kd_month_N * kd_month_M).max() - ticker_data[k]['Low'].rolling(kd_month_N * kd_month_M).min())) * 100
            kd_month_data[k]['RSV'] = kd_month_data[k]['RSV'].fillna(50)

            for i in range(kd_month_M):
                kd_month_data[k]['K'].iloc[i] = 50
                kd_month_data[k]['D'].iloc[i] = 50
            for i in range(kd_month_M, len(kd_month_data[k].index)):
                kd_month_K_avg = 0
                kd_month_D_avg = 0
                for j in range(i - kd_month_M, i):
                    kd_month_K_avg += kd_month_data[k]['K'].iloc[j]
                    kd_month_D_avg += kd_month_data[k]['D'].iloc[j]
                kd_month_K_avg /= kd_month_M
                kd_month_D_avg /= kd_month_M
                
                kd_month_data[k]['K'].iloc[i] = (kd_month_K_avg * 2 / 3) + (kd_month_data[k]['RSV'].iloc[i] * 1 / 3)
                kd_month_data[k]['D'].iloc[i] = (kd_month_D_avg * 2 / 3) + (kd_month_data[k]['K'].iloc[i] * 1 / 3)

            kd_month_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_month_data.csv')
        else:
            kd_month_data[k] = pd.read_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_month_data.csv')
            kd_month_data[k] = kd_month_data[k].drop(columns = kd_month_data[k].columns[0])
            
            if load_bool:
                kd_month_data[k] = kd_month_data[k].drop(len(kd_month_data[k].index) - 1)
                for i in range(len(kd_month_data[k].index), len(ticker_data[k].index)):
                    kd_month_data[k].loc[len(kd_month_data[k].index)] = [0, 0, 0]
                    high = 0
                    low = 12121212
                    for j in range(i - kd_month_N * kd_month_M + 1, i + 1):
                        high = max(high, ticker_data[k]['High'].iloc[j])
                        low = min(low, ticker_data[k]['Low'].iloc[j])
                        
                    kd_month_K_avg = 0
                    kd_month_D_avg = 0
                    for j in range(i - kd_month_M, i):
                        kd_month_K_avg += kd_month_data[k]['K'].iloc[j]
                        kd_month_D_avg += kd_month_data[k]['D'].iloc[j]
                    kd_month_K_avg /= kd_month_M
                    kd_month_D_avg /= kd_month_M

                    kd_month_data[k]['RSV'].iloc[i] = ((ticker_data[k]['Close'].iloc[i] - low) / (high - low)) * 100
                    kd_month_data[k]['K'].iloc[i] = (kd_month_K_avg * 2 / 3) + (kd_month_data[k]['RSV'].iloc[i] * 1 / 3)
                    kd_month_data[k]['D'].iloc[i] = (kd_month_D_avg * 2 / 3) + (kd_month_data[k]['K'].iloc[i] * 1 / 3)

                kd_month_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_kd_month_data.csv')
                

        if not glob.glob(os.path.join('data/' + tickers[stock[k]], tickers[stock[k]] + '_macd_data.csv')):
            macd_data[k]['EMA12'] = ticker_data[k]['Close'].ewm(12).mean()
            macd_data[k]['EMA26'] = ticker_data[k]['Close'].ewm(26).mean()
            macd_data[k]['DIF'] = macd_data[k]['EMA12'] - macd_data[k]['EMA26']
            macd_data[k]['MACD'] = macd_data[k]['DIF'].ewm(9).mean()
            macd_data[k]['OSC'] = macd_data[k]['DIF'] - macd_data[k]['MACD']

            macd_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_macd_data.csv')
        else:
            macd_data[k] = pd.read_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_macd_data.csv')
            
            if load_bool:
                macd_data[k] = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"])
                
                macd_data[k]['EMA12'] = ticker_data[k]['Close'].ewm(12).mean()
                macd_data[k]['EMA26'] = ticker_data[k]['Close'].ewm(26).mean()
                macd_data[k]['DIF'] = macd_data[k]['EMA12'] - macd_data[k]['EMA26']
                macd_data[k]['MACD'] = macd_data[k]['DIF'].ewm(9).mean()
                macd_data[k]['OSC'] = macd_data[k]['DIF'] - macd_data[k]['MACD']
                
                macd_data[k].to_csv('data/' + tickers[stock[k]] + "/" + tickers[stock[k]] + '_macd_data.csv')



def kd_month_sort(a):
    kd_month_data_sort = pd.read_csv('data/' + a + "/" + a + '_kd_month_data.csv')
    return kd_month_data_sort['D'][len(kd_month_data_sort.index) - 1]
                


def days(k):
    days_data = ticker_data[k].reset_index()['Date']
    
    for i in range(day_long[k]):
        if screen_width < (ticker_width + ticker_border_x) * (i + 1) or i + 1 == day_long[k]:
            break
            
        if int(days_data[day_long[k] - i - 1][5:7]) != int(days_data[day_long[k] - i - 2][5:7]):
            pygame.draw.line(screen,
                            (200, 200, 200),
                            (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                             screen_border_top),
                            (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                             screen_border_top + screen_height),
                            1)

            pygame.draw.line(screen,
                            (60, 60, 60),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                             screen_border_top + screen_height - 4),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                             screen_border_top + screen_height + 1),
                            3)
            
            if int(days_data[day_long[k] - i - 1][5:7]) == 1:
                screen.blit(font.render(str(days_data[day_long[k] - i - 1][0:4]), True, (60, 60, 60)),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2 - 14,
                             screen_border_top + screen_height + 5))
            else:
                screen.blit(font.render(str(days_data[day_long[k] - i - 1][5:7]), True, (60, 60, 60)),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2 - 6,
                             screen_border_top + screen_height + 5))


    day_mouse = pygame.mouse.get_pos()
    day_mouse_x = day_mouse[0] + (screen_border_left + screen_width - day_mouse[0]) % (ticker_width + ticker_border_x) - ticker_width / 2 - 1

    if screen_border_left < day_mouse_x and day_mouse_x < screen_border_left + screen_width and day_long[k] - int((screen_border_left + screen_width - day_mouse_x) / (ticker_width + ticker_border_x)) - 1 >= 0:
        day_mouse_price = days_data[day_long[k] - int((screen_border_left + screen_width - day_mouse_x) / (ticker_width + ticker_border_x)) - 1]
        
        pygame.draw.line(screen,
                         (150, 150, 150),
                         (day_mouse_x, screen_border_top),
                         (day_mouse_x, screen_border_top + screen_height),
                         1)

        pygame.draw.rect(screen,
                         (60, 60, 60),
                         (day_mouse_x - 36,
                          screen_border_top + screen_height,
                          72,
                          16),
                         0)

        screen.blit(font.render(str(day_mouse_price[0:4])+"/"+str(day_mouse_price[5:7])+"/"+str(day_mouse_price[8:10]), True, (240, 240, 240)),
                    (day_mouse_x - 30,
                     screen_border_top + screen_height))



def quote(k):
    price_highest = ticker_data[k]['High'].iloc[day_long[k] - 1]
    price_lowest = ticker_data[k]['Low'].iloc[day_long[k] - 1]

    for i in range(day_long[k]):
        if screen_width < (ticker_width + ticker_border_x) * (i + 1):
            break
        
        price_highest = max(price_highest, ticker_data[k]['High'].iloc[day_long[k] - i - 1])
        price_lowest = min(price_lowest, ticker_data[k]['Low'].iloc[day_long[k] - i - 1])

    price_highest = price_highest + (price_highest - price_lowest) * 0.05
    price_lowest = price_lowest - (price_highest - price_lowest) * 0.05
    
    price_line = price_highest
    price_seg = 1000000
    price_list = [1000000, 500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000, 500, 200, 100, 50, 20, 10]

    for i in price_list:
        if price_highest - price_lowest < i:
            price_seg = int(i / 10)

    price_line = math.ceil(price_line - price_highest % price_seg)
    while price_line > price_lowest:
        pygame.draw.line(screen,
                        (200, 200, 200),
                        (screen_border_left,
                         quote_screen_border_top + quote_screen_height * (price_highest - price_line) / (price_highest - price_lowest)),
                        (screen_border_left + screen_width,
                         quote_screen_border_top + quote_screen_height * (price_highest - price_line) / (price_highest - price_lowest)),
                        1)

        pygame.draw.line(screen,
                        (60, 60, 60),
                        (screen_border_left + screen_width - 4,
                         quote_screen_border_top + quote_screen_height * (price_highest - price_line) / (price_highest - price_lowest)),
                        (screen_border_left + screen_width + 1,
                         quote_screen_border_top + quote_screen_height * (price_highest - price_line) / (price_highest - price_lowest)),
                        3)
        
        screen.blit(font.render(str(price_line), True, (60, 60, 60)),
                    (screen_border_left + screen_width + 5,
                     quote_screen_border_top + quote_screen_height * (price_highest - price_line) / (price_highest - price_lowest) - font_size / 3))

        price_line -= price_seg
        

    quote_mouse = pygame.mouse.get_pos()
    quote_mouse_x = quote_mouse[0] + (screen_border_left + screen_width - quote_mouse[0]) % (ticker_width + ticker_border_x) - ticker_width / 2 - 1

    if screen_border_left < quote_mouse_x and quote_mouse_x < screen_border_left + screen_width:
        quote_mouse_price = ticker_data[k]['Close'].iloc[day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1]
        
        pygame.draw.line(screen,
                         (150, 150, 150),
                         (screen_border_left, quote_screen_border_top + quote_screen_height * (price_highest - quote_mouse_price) / (price_highest - price_lowest)),
                         (screen_border_left + screen_width, quote_screen_border_top + quote_screen_height * (price_highest - quote_mouse_price) / (price_highest - price_lowest)),
                         1)

        pygame.draw.rect(screen,
                         (60, 60, 60),
                         (screen_border_left + screen_width,
                          quote_screen_border_top + quote_screen_height * (price_highest - quote_mouse_price) / (price_highest - price_lowest) - 8,
                          50,
                          16),
                         0)

        screen.blit(font.render(str(round(quote_mouse_price, 2)), True, (240, 240, 240)),
                    (screen_border_left + screen_width + 5,
                     quote_screen_border_top + quote_screen_height * (price_highest - quote_mouse_price) / (price_highest - price_lowest) - font_size / 3))
    
                     
    for i in range(day_long[k]):
        if screen_width < (ticker_width + ticker_border_x) * (i + 1):
            break

        pygame.draw.line(screen,
                        (60, 60, 60),
                        (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['High'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest)),
                        (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['Low'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest)),
                        1)
        
        if ticker_data[k]['Open'].iloc[day_long[k] - i - 1] > ticker_data[k]['Close'].iloc[day_long[k] - i - 1]:
            pygame.draw.rect(screen,
                             (0, 255, 0),
                             (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1),
                              quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['Open'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest),
                              ticker_width,
                              math.ceil(quote_screen_height * (ticker_data[k]['Open'].iloc[day_long[k] - i - 1] - ticker_data[k]['Close'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest))),
                             0)
            pygame.draw.rect(screen,
                             (60, 180, 60),
                             (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1),
                              quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['Open'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest),
                              ticker_width,
                              math.ceil(quote_screen_height * (ticker_data[k]['Open'].iloc[day_long[k] - i - 1] - ticker_data[k]['Close'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest))),
                             1)
        elif ticker_data[k]['Open'].iloc[day_long[k] - i - 1] < ticker_data[k]['Close'].iloc[day_long[k] - i - 1]:
            pygame.draw.rect(screen,
                             (255, 0, 0),
                             (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1),
                              quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['Close'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest),
                              ticker_width,
                              math.ceil(quote_screen_height * (ticker_data[k]['Close'].iloc[day_long[k] - i - 1] - ticker_data[k]['Open'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest))),
                             0)
            pygame.draw.rect(screen,
                             (180, 60, 60),
                             (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1),
                              quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['Close'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest),
                              ticker_width,
                              math.ceil(quote_screen_height * (ticker_data[k]['Close'].iloc[day_long[k] - i - 1] - ticker_data[k]['Open'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest))),
                             1)
        else:
            pygame.draw.rect(screen,
                             (60, 60, 60),
                             (screen_width + screen_border_left - (ticker_width + ticker_border_x) * (i + 1),
                              quote_screen_border_top + quote_screen_height * (price_highest - ticker_data[k]['Close'].iloc[day_long[k] - i - 1]) / (price_highest - price_lowest),
                              ticker_width,
                              1),
                             1)


    screen.blit(font.render("Price", True, (60, 60, 60)),
                (screen_border_left + 6,
                 quote_screen_border_top + 5))

    if screen_border_left < quote_mouse_x and quote_mouse_x < screen_border_left + screen_width and day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1 >= 0:
        screen.blit(font.render("Open "+str(round(ticker_data[k]['Open'].iloc[day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (30, 30, 30)),
                    (screen_border_left + 60,
                     quote_screen_border_top + 5))

        screen.blit(font.render("High "+str(round(ticker_data[k]['High'].iloc[day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (30, 30, 30)),
                    (screen_border_left + 160,
                     quote_screen_border_top + 5))

        screen.blit(font.render("Low "+str(round(ticker_data[k]['Low'].iloc[day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (30, 30, 30)),
                    (screen_border_left + 260,
                     quote_screen_border_top + 5))

        screen.blit(font.render("Close "+str(round(ticker_data[k]['Close'].iloc[day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (30, 30, 30)),
                    (screen_border_left + 360,
                     quote_screen_border_top + 5))

        screen.blit(font.render("Volume "+str(round(ticker_data[k]['Volume'].iloc[day_long[k] - int((screen_border_left + screen_width - quote_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (30, 30, 30)),
                    (screen_border_left + 460,
                     quote_screen_border_top + 5))



def KD_Day(k):
    kd_day_highest = 100 + 10
    kd_day_lowest = 0 - 10

    for i in range(0, kd_day_highest, 20):
        pygame.draw.line(screen,
                        (200, 200, 200),
                        (screen_border_left,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - i) / (kd_day_highest - kd_day_lowest)),
                        (screen_border_left + screen_width,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - i) / (kd_day_highest - kd_day_lowest)),
                        1)

        pygame.draw.line(screen,
                        (60, 60, 60),
                        (screen_border_left + screen_width - 4,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - i) / (kd_day_highest - kd_day_lowest)),
                        (screen_border_left + screen_width + 1,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - i) / (kd_day_highest - kd_day_lowest)),
                        3)
        
        screen.blit(font.render(str(i), True, (60, 60, 60)),
                    (screen_border_left + screen_width + 5,
                     KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - i) / (kd_day_highest - kd_day_lowest) - font_size / 3))


    kd_day_mouse = pygame.mouse.get_pos()
    kd_day_mouse_x = kd_day_mouse[0] + (screen_border_left + screen_width - kd_day_mouse[0]) % (ticker_width + ticker_border_x) - ticker_width / 2 - 1

    if screen_border_left < kd_day_mouse_x and kd_day_mouse_x < screen_border_left + screen_width and  KD_Day_screen_border_top <= kd_day_mouse[1] and kd_day_mouse[1] <= KD_Day_screen_border_top + KD_Day_screen_height:
        kd_day_mouse_price = kd_day_highest - (kd_day_mouse[1] - KD_Day_screen_border_top) * (kd_day_highest - kd_day_lowest) / KD_Day_screen_height
        
        pygame.draw.line(screen,
                         (150, 150, 150),
                         (screen_border_left, kd_day_mouse[1] - 1),
                         (screen_border_left + screen_width, kd_day_mouse[1] - 1),
                         1)

        pygame.draw.rect(screen,
                         (60, 60, 60),
                         (screen_border_left + screen_width,
                          kd_day_mouse[1] - 1 - 8,
                          50,
                          16),
                         0)

        screen.blit(font.render(str(round(kd_day_mouse_price, 2)), True, (240, 240, 240)),
                    (screen_border_left + screen_width + 5,
                     kd_day_mouse[1] - 1 - font_size / 3))

    
    for i in range(day_long[k] - 1):
        if screen_width < (ticker_width + ticker_border_x) * (i + 2):
            break
        
        pygame.draw.line(screen,
                        (60, 60, 180),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - kd_day_data[k]['K'].iloc[day_long[k] - i - 1]) / (kd_day_highest - kd_day_lowest)),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - kd_day_data[k]['K'].iloc[day_long[k] - i - 2]) / (kd_day_highest - kd_day_lowest)),
                        1)

        pygame.draw.line(screen,
                        (180, 60, 60),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - kd_day_data[k]['D'].iloc[day_long[k] - i - 1]) / (kd_day_highest - kd_day_lowest)),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                         KD_Day_screen_border_top + KD_Day_screen_height * (kd_day_highest - kd_day_data[k]['D'].iloc[day_long[k] - i - 2]) / (kd_day_highest - kd_day_lowest)),
                        1)

        
    screen.blit(font.render("KD_Day", True, (60, 60, 60)),
                (screen_border_left + 6,
                 KD_Day_screen_border_top + 5))

    if screen_border_left < kd_day_mouse_x and kd_day_mouse_x < screen_border_left + screen_width and day_long[k] - int((screen_border_left + screen_width - kd_day_mouse_x) / (ticker_width + ticker_border_x)) - 1 >= 0:
        screen.blit(font.render("K "+str(round(kd_day_data[k]['K'].iloc[day_long[k] - int((screen_border_left + screen_width - kd_day_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (0, 0, 180)),
                    (screen_border_left + 80,
                     KD_Day_screen_border_top + 5))

        screen.blit(font.render("D "+str(round(kd_day_data[k]['D'].iloc[day_long[k] - int((screen_border_left + screen_width - kd_day_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (180, 0, 0)),
                    (screen_border_left + 160,
                     KD_Day_screen_border_top + 5))



def KD_Week(k):
    kd_week_highest = 100 + 10
    kd_week_lowest = 0 - 10

    for i in range(0, kd_week_highest, 20):
        pygame.draw.line(screen,
                        (200, 200, 200),
                        (screen_border_left,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - i) / (kd_week_highest - kd_week_lowest)),
                        (screen_border_left + screen_width,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - i) / (kd_week_highest - kd_week_lowest)),
                        1)

        pygame.draw.line(screen,
                        (60, 60, 60),
                        (screen_border_left + screen_width - 4,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - i) / (kd_week_highest - kd_week_lowest)),
                        (screen_border_left + screen_width + 1,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - i) / (kd_week_highest - kd_week_lowest)),
                        3)
        
        screen.blit(font.render(str(i), True, (60, 60, 60)),
                    (screen_border_left + screen_width + 5,
                     KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - i) / (kd_week_highest - kd_week_lowest) - font_size / 3))


    kd_week_mouse = pygame.mouse.get_pos()
    kd_week_mouse_x = kd_week_mouse[0] + (screen_border_left + screen_width - kd_week_mouse[0]) % (ticker_width + ticker_border_x) - ticker_width / 2 - 1

    if screen_border_left < kd_week_mouse_x and kd_week_mouse_x < screen_border_left + screen_width and  KD_Week_screen_border_top <= kd_week_mouse[1] and kd_week_mouse[1] <= KD_Week_screen_border_top + KD_Week_screen_height:
        kd_week_mouse_price = kd_week_highest - (kd_week_mouse[1] - KD_Week_screen_border_top) * (kd_week_highest - kd_week_lowest) / KD_Week_screen_height
        
        pygame.draw.line(screen,
                         (150, 150, 150),
                         (screen_border_left, kd_week_mouse[1] - 1),
                         (screen_border_left + screen_width, kd_week_mouse[1] - 1),
                         1)

        pygame.draw.rect(screen,
                         (60, 60, 60),
                         (screen_border_left + screen_width,
                          kd_week_mouse[1] - 1 - 8,
                          50,
                          16),
                         0)

        screen.blit(font.render(str(round(kd_week_mouse_price, 2)), True, (240, 240, 240)),
                    (screen_border_left + screen_width + 5,
                     kd_week_mouse[1] - 1 - font_size / 3))

    
    for i in range(day_long[k] - 1):
        if screen_width < (ticker_width + ticker_border_x) * (i + 2):
            break
        
        pygame.draw.line(screen,
                        (60, 60, 180),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - kd_week_data[k]['K'].iloc[day_long[k] - i - 1]) / (kd_week_highest - kd_week_lowest)),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - kd_week_data[k]['K'].iloc[day_long[k] - i - 2]) / (kd_week_highest - kd_week_lowest)),
                        1)

        pygame.draw.line(screen,
                        (180, 60, 60),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - kd_week_data[k]['D'].iloc[day_long[k] - i - 1]) / (kd_week_highest - kd_week_lowest)),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                         KD_Week_screen_border_top + KD_Week_screen_height * (kd_week_highest - kd_week_data[k]['D'].iloc[day_long[k] - i - 2]) / (kd_week_highest - kd_week_lowest)),
                        1)


    screen.blit(font.render("KD_Week", True, (60, 60, 60)),
                (screen_border_left + 6,
                 KD_Week_screen_border_top + 5))

    if screen_border_left < kd_week_mouse_x and kd_week_mouse_x < screen_border_left + screen_width and day_long[k] - int((screen_border_left + screen_width - kd_week_mouse_x) / (ticker_width + ticker_border_x)) - 1 >= 0:
        screen.blit(font.render("K "+str(round(kd_week_data[k]['K'].iloc[day_long[k] - int((screen_border_left + screen_width - kd_week_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (0, 0, 180)),
                    (screen_border_left + 80,
                     KD_Week_screen_border_top + 5))

        screen.blit(font.render("D "+str(round(kd_week_data[k]['D'].iloc[day_long[k] - int((screen_border_left + screen_width - kd_week_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (180, 0, 0)),
                    (screen_border_left + 160,
                     KD_Week_screen_border_top + 5))



def KD_Month(k):
    kd_month_highest = 100 + 10
    kd_month_lowest = 0 - 10

    for i in range(0, kd_month_highest, 20):
        pygame.draw.line(screen,
                        (200, 200, 200),
                        (screen_border_left,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - i) / (kd_month_highest - kd_month_lowest)),
                        (screen_border_left + screen_width,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - i) / (kd_month_highest - kd_month_lowest)),
                        1)

        pygame.draw.line(screen,
                        (60, 60, 60),
                        (screen_border_left + screen_width - 4,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - i) / (kd_month_highest - kd_month_lowest)),
                        (screen_border_left + screen_width + 1,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - i) / (kd_month_highest - kd_month_lowest)),
                        3)
        
        screen.blit(font.render(str(i), True, (60, 60, 60)),
                    (screen_border_left + screen_width + 5,
                     KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - i) / (kd_month_highest - kd_month_lowest) - font_size / 3))


    kd_month_mouse = pygame.mouse.get_pos()
    kd_month_mouse_x = kd_month_mouse[0] + (screen_border_left + screen_width - kd_month_mouse[0]) % (ticker_width + ticker_border_x) - ticker_width / 2 - 1

    if screen_border_left < kd_month_mouse_x and kd_month_mouse_x < screen_border_left + screen_width and  KD_Month_screen_border_top <= kd_month_mouse[1] and kd_month_mouse[1] <= KD_Month_screen_border_top + KD_Month_screen_height:
        kd_month_mouse_price = kd_month_highest - (kd_month_mouse[1] - KD_Month_screen_border_top) * (kd_month_highest - kd_month_lowest) / KD_Month_screen_height
        
        pygame.draw.line(screen,
                         (150, 150, 150),
                         (screen_border_left, kd_month_mouse[1] - 1),
                         (screen_border_left + screen_width, kd_month_mouse[1] - 1),
                         1)

        pygame.draw.rect(screen,
                         (60, 60, 60),
                         (screen_border_left + screen_width,
                          kd_month_mouse[1] - 1 - 8,
                          50,
                          16),
                         0)

        screen.blit(font.render(str(round(kd_month_mouse_price, 2)), True, (240, 240, 240)),
                    (screen_border_left + screen_width + 5,
                     kd_month_mouse[1] - 1 - font_size / 3))

    
    for i in range(day_long[k] - 1):
        if screen_width < (ticker_width + ticker_border_x) * (i + 2):
            break
        
        pygame.draw.line(screen,
                        (60, 60, 180),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - kd_month_data[k]['K'].iloc[day_long[k] - i - 1]) / (kd_month_highest - kd_month_lowest)),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - kd_month_data[k]['K'].iloc[day_long[k] - i - 2]) / (kd_month_highest - kd_month_lowest)),
                        1)

        pygame.draw.line(screen,
                        (180, 60, 60),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - kd_month_data[k]['D'].iloc[day_long[k] - i - 1]) / (kd_month_highest - kd_month_lowest)),
                        (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                         KD_Month_screen_border_top + KD_Month_screen_height * (kd_month_highest - kd_month_data[k]['D'].iloc[day_long[k] - i - 2]) / (kd_month_highest - kd_month_lowest)),
                        1)


    screen.blit(font.render("KD_Month", True, (60, 60, 60)),
                (screen_border_left + 6,
                 KD_Month_screen_border_top + 5))

    if screen_border_left < kd_month_mouse_x and kd_month_mouse_x < screen_border_left + screen_width and day_long[k] - int((screen_border_left + screen_width - kd_month_mouse_x) / (ticker_width + ticker_border_x)) - 1 >= 0:
        screen.blit(font.render("K "+str(round(kd_month_data[k]['K'].iloc[day_long[k] - int((screen_border_left + screen_width - kd_month_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (0, 0, 180)),
                    (screen_border_left + 80,
                     KD_Month_screen_border_top + 5))

        screen.blit(font.render("D "+str(round(kd_month_data[k]['D'].iloc[day_long[k] - int((screen_border_left + screen_width - kd_month_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (180, 0, 0)),
                    (screen_border_left + 160,
                     KD_Month_screen_border_top + 5))



def MACD(k):
    macd_highest = 0
    macd_lowest = 0

    for i in range(day_long[k]):
        if screen_width < (ticker_width + ticker_border_x) * (i + 1):
            break
        
        macd_highest = max(macd_highest, macd_data[k]['DIF'].iloc[day_long[k] - i - 1])
        macd_lowest = min(macd_lowest, macd_data[k]['DIF'].iloc[day_long[k] - i - 1])

        macd_highest = max(macd_highest, macd_data[k]['OSC'].iloc[day_long[k] - i - 1])
        macd_lowest = min(macd_lowest, macd_data[k]['OSC'].iloc[day_long[k] - i - 1])


    for i in range(day_long[k] - 1):
        if screen_width < (ticker_width + ticker_border_x) * (i + 1) or day_long[k] - i <= 0:
            break

        if macd_data[k]['OSC'].iloc[day_long[k] - i - 1] > macd_data[k]['OSC'].iloc[day_long[k] - i - 2]:
            pygame.draw.rect(screen,
                             (255, 180, 180),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top,
                              ticker_width,
                              MACD_screen_height),
                             0)
        elif macd_data[k]['OSC'].iloc[day_long[k] - i - 1] < macd_data[k]['OSC'].iloc[day_long[k] - i - 2]:
            pygame.draw.rect(screen,
                             (180, 255, 180),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top,
                              ticker_width,
                              MACD_screen_height),
                             0)
        else:
            pygame.draw.rect(screen,
                             (180, 180, 180),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top,
                              ticker_width,
                              MACD_screen_height),
                             0)

            
    macd_highest = macd_highest + (macd_highest - macd_lowest) * 0.1
    macd_lowest = macd_lowest - (macd_highest - macd_lowest) * 0.1
    
    macd_line = macd_highest
    macd_seg = 0

    if macd_highest - macd_lowest > 8:
        macd_seg = 2
    else:
        macd_seg = 1

    macd_line = math.ceil(macd_line - macd_highest % macd_seg)
    while macd_line > macd_lowest:
        pygame.draw.line(screen,
                        (200, 200, 200),
                        (screen_border_left,
                         MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_line) / (macd_highest - macd_lowest)),
                        (screen_border_left + screen_width,
                         MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_line) / (macd_highest - macd_lowest)),
                        1)

        pygame.draw.line(screen,
                        (60, 60, 60),
                        (screen_border_left + screen_width - 4,
                         MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_line) / (macd_highest - macd_lowest)),
                        (screen_border_left + screen_width + 1,
                         MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_line) / (macd_highest - macd_lowest)),
                        3)
        
        screen.blit(font.render(str(macd_line), True, (60, 60, 60)),
                    (screen_border_left + screen_width + 5,
                     MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_line) / (macd_highest - macd_lowest) - font_size / 3))

        macd_line -= macd_seg

    
    macd_mouse = pygame.mouse.get_pos()
    macd_mouse_x = macd_mouse[0] + (screen_border_left + screen_width - macd_mouse[0]) % (ticker_width + ticker_border_x) - ticker_width / 2 - 1
    
    if screen_border_left < macd_mouse_x and macd_mouse_x < screen_border_left + screen_width and  MACD_screen_border_top <= macd_mouse[1] and macd_mouse[1] <= MACD_screen_border_top + MACD_screen_height:
        macd_mouse_price = macd_highest - (macd_mouse[1] - MACD_screen_border_top) * (macd_highest - macd_lowest) / MACD_screen_height
        
        pygame.draw.line(screen,
                         (150, 150, 150),
                         (screen_border_left, macd_mouse[1] - 1),
                         (screen_border_left + screen_width, macd_mouse[1] - 1),
                         1)

        pygame.draw.rect(screen,
                         (60, 60, 60),
                         (screen_border_left + screen_width,
                          macd_mouse[1] - 1 - 8,
                          50,
                          16),
                         0)

        screen.blit(font.render(str(round(macd_mouse_price, 2)), True, (240, 240, 240)),
                    (screen_border_left + screen_width + 5,
                     macd_mouse[1] - 1 - font_size / 3))
        
    
    for i in range(day_long[k] - 1):
        if screen_width < (ticker_width + ticker_border_x) * (i + 1):
            break
            
        if macd_data[k]['OSC'].iloc[day_long[k] - i - 1] < 0:
            pygame.draw.rect(screen,
                             (0, 255, 0),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top + MACD_screen_height * (macd_highest - 0) / (macd_highest - macd_lowest),
                              ticker_width,
                              math.ceil(MACD_screen_height * - macd_data[k]['OSC'].iloc[day_long[k] - i - 1] / (macd_highest - macd_lowest))),
                             0)
            pygame.draw.rect(screen,
                             (60, 180, 60),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top + MACD_screen_height * (macd_highest - 0) / (macd_highest - macd_lowest),
                              ticker_width,
                              math.ceil(MACD_screen_height * - macd_data[k]['OSC'].iloc[day_long[k] - i - 1] / (macd_highest - macd_lowest))),
                             1)

        elif macd_data[k]['OSC'].iloc[day_long[k] - i - 1] > 0:
            pygame.draw.rect(screen,
                             (255, 0, 0),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_data[k]['OSC'].iloc[day_long[k] - i - 1]) / (macd_highest - macd_lowest),
                              ticker_width,
                              math.ceil(MACD_screen_height * macd_data[k]['OSC'].iloc[day_long[k] - i - 1] / (macd_highest - macd_lowest))),
                             0)
            pygame.draw.rect(screen,
                             (180, 60, 60),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_data[k]['OSC'].iloc[day_long[k] - i - 1]) / (macd_highest - macd_lowest),
                              ticker_width,
                              math.ceil(MACD_screen_height * macd_data[k]['OSC'].iloc[day_long[k] - i - 1] / (macd_highest - macd_lowest))),
                             1)
        else:
            pygame.draw.rect(screen,
                             (60, 60, 60),
                             (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1),
                              MACD_screen_border_top + MACD_screen_height * (macd_highest - 0) / (macd_highest - macd_lowest),
                              ticker_width,
                              1),
                             1)

        if screen_width > (ticker_width + ticker_border_x) * (i + 2):
            pygame.draw.line(screen,
                            (60, 60, 180),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                             MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_data[k]['MACD'].iloc[day_long[k] - i - 1]) / (macd_highest - macd_lowest)),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                             MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_data[k]['MACD'].iloc[day_long[k] - i - 2]) / (macd_highest - macd_lowest)),
                            1)

            pygame.draw.line(screen,
                            (180, 60, 60),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 1) + ticker_width / 2,
                             MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_data[k]['DIF'].iloc[day_long[k] - i - 1]) / (macd_highest - macd_lowest)),
                            (screen_border_left + screen_width - (ticker_width + ticker_border_x) * (i + 2) + ticker_width / 2,
                             MACD_screen_border_top + MACD_screen_height * (macd_highest - macd_data[k]['DIF'].iloc[day_long[k] - i - 2]) / (macd_highest - macd_lowest)),
                            1)


    screen.blit(font.render("MACD", True, (60, 60, 60)),
                (screen_border_left + 6,
                 MACD_screen_border_top + 5))

    if screen_border_left < macd_mouse_x and macd_mouse_x < screen_border_left + screen_width and day_long[k] - int((screen_border_left + screen_width - macd_mouse_x) / (ticker_width + ticker_border_x)) - 1 >= 0:
        screen.blit(font.render("MACD "+str(round(macd_data[k]['MACD'].iloc[day_long[k] - int((screen_border_left + screen_width - macd_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (0, 0, 180)),
                    (screen_border_left + 80,
                     MACD_screen_border_top + 5))

        screen.blit(font.render("DIF "+str(round(macd_data[k]['DIF'].iloc[day_long[k] - int((screen_border_left + screen_width - macd_mouse_x) / (ticker_width + ticker_border_x)) - 1], 2)), True, (180, 0, 0)),
                    (screen_border_left + 160,
                     MACD_screen_border_top + 5))



def border(border_choosed = 0):
    border_color = [60, 150]

    pygame.draw.rect(screen,
                     (border_color[border_choosed], border_color[border_choosed], border_color[border_choosed]),
                     (screen_border_left, screen_border_top, screen_width, screen_height),
                     2)

    screen_height_now = 0
    for i in screen_list:
        screen_height_now += i[1]
        pygame.draw.line(screen,
                         (border_color[border_choosed], border_color[border_choosed], border_color[border_choosed]),
                         (screen_border_left, screen_border_top + screen_height_now - 2),
                         (screen_border_left + screen_width - 2, screen_border_top + screen_height_now - 2),
                         2)



def draw():
    global screen_border_top
    global screen_border_left
    global quote_screen_border_top
    global KD_Day_screen_border_top
    global KD_Week_screen_border_top
    global KD_Month_screen_border_top
    global MACD_screen_border_top

    screen.fill((255,255,255))

    for k_1 in range(2):
        for k_2 in range(k_1, k_1 + 2):
            
            days(k_1 + k_2)
            for i in screen_list:
                if i[0] == 'quote':
                    quote(k_1 + k_2)
                elif i[0] == 'KD_Day':
                    KD_Day(k_1 + k_2)
                elif i[0] == 'KD_Week':
                    KD_Week(k_1 + k_2)
                elif i[0] == 'KD_Month':
                    KD_Month(k_1 + k_2)
                elif i[0] == "MACD":
                    MACD(k_1 + k_2)

            border(0)
            for i in choose_list:
                if i == k_1 + k_2:
                    border(1)

            screen.blit(font.render(tickers[stock[k_1 + k_2]] + "   " + str(stock[k_1 + k_2]), True, (60, 60, 60)),
                                    (screen_border_left + 6,
                                    screen_border_top - 20))

            text_box_color = [60, 150]
            text_input_box[k_1 + k_2] = pygame.draw.rect(screen,
                                                         (text_box_color[text_box_clicked[k_1 + k_2]], text_box_color[text_box_clicked[k_1 + k_2]], text_box_color[text_box_clicked[k_1 + k_2]]),
                                                         (screen_border_left + 80, screen_border_top - 22, 40, 16),
                                                         1)

            if text_box_clicked[k_1 + k_2]:
                screen.blit(font.render(text, True, (60, 60, 60)),
                            (screen_border_left + 88,
                            screen_border_top - 20))

            quote_screen_border_top += screen_border_top + screen_height + screen_border_bottom
            KD_Day_screen_border_top += screen_border_top + screen_height + screen_border_bottom
            KD_Week_screen_border_top += screen_border_top + screen_height + screen_border_bottom
            KD_Month_screen_border_top += screen_border_top + screen_height + screen_border_bottom
            MACD_screen_border_top += screen_border_top + screen_height + screen_border_bottom
            screen_border_top += screen_border_top + screen_height + screen_border_bottom
        screen_border_top = screen_border_top_original
        quote_screen_border_top -= (screen_border_top + screen_height + screen_border_bottom) * 3
        KD_Day_screen_border_top -= (screen_border_top + screen_height + screen_border_bottom) * 3
        KD_Week_screen_border_top -= (screen_border_top + screen_height + screen_border_bottom) * 3
        KD_Month_screen_border_top -= (screen_border_top + screen_height + screen_border_bottom) * 3
        MACD_screen_border_top -= (screen_border_top + screen_height + screen_border_bottom) * 3
        
        screen_border_left += screen_border_left + screen_width + screen_border_right
    screen_border_left = screen_border_left_original
            


mouse_x = 0
move_bool = 0
move_value = 0

pressed_shift = 0

screen_list.append(('KD_Day', KD_Day_screen_height))
KD_Day_screen_border_top = KD_Day_screen_border_top_original + quote_screen_height
screen_height = quote_screen_height + KD_Day_screen_height

screen_list.append(('MACD', MACD_screen_height))
MACD_screen_border_top = MACD_screen_border_top_original + KD_Day_screen_height + quote_screen_height
screen_height = quote_screen_height + KD_Day_screen_height + MACD_screen_height

screen_list.append(('KD_Week', KD_Week_screen_height))
KD_Week_screen_border_top = KD_Week_screen_border_top_original + quote_screen_height + KD_Day_screen_height + MACD_screen_height
screen_height = quote_screen_height + KD_Day_screen_height + MACD_screen_height + KD_Week_screen_height

screen_list.append(('KD_Month', KD_Month_screen_height))
KD_Month_screen_border_top = KD_Month_screen_border_top_original + quote_screen_height + KD_Day_screen_height + MACD_screen_height + KD_Week_screen_height
screen_height = quote_screen_height + KD_Day_screen_height + MACD_screen_height + KD_Week_screen_height + KD_Month_screen_height

download(0)
load(0)

pygame.init()
pygame.display.set_caption(':}')
pygame.font.init()
font = pygame.font.SysFont(None, font_size)
screen = pygame.display.set_mode(((screen_border_left + screen_width + screen_border_right) * 2, (screen_border_top + screen_height + screen_border_bottom) * 2))


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if pressed_shift:
                    for k_1 in range(2):
                        for k_2 in range(k_1, k_1 + 2):
                            if event.pos[0] > screen_border_left and event.pos[0] < screen_border_left + screen_width and event.pos[1] > screen_border_top and event.pos[1] < screen_border_top + screen_height:
                                choose_list.append(k_1 + k_2)

                            screen_border_top += screen_border_top + screen_height + screen_border_bottom
                        screen_border_top = screen_border_top_original

                        screen_border_left += screen_border_left + screen_width + screen_border_right
                    screen_border_left = screen_border_left_original
                else:
                    for k in range(4):
                        text_box_clicked[k] = True if text_input_box[k].collidepoint(event.pos) else False
                    text_box_clicked_bool = len(list(filter(lambda a: a == True, text_box_clicked)))
            elif event.button == 2:
                move_bool = 1
                mouse_x = event.pos[0]
            elif event.button == 4:
                if wheel_bool == -1:
                    wheel_times += 1
                ticker_width += (1.2 ** wheel_times)
                wheel_times += 1
                wheel_bool = 1
            elif event.button == 5:
                if wheel_bool == 1:
                    wheel_times -= 1
                ticker_width -= (1.2 ** wheel_times)
                wheel_times -= 1
                wheel_bool = -1
                
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 2:
                move_bool = 0

        if event.type == pygame.KEYDOWN:
            if text_box_clicked_bool:
                if event.key == pygame.K_RETURN:
                    save_str = open('save-4.txt', 'w')
                    for k in range(4):
                        if text_box_clicked[k]:
                            save_str.write(text + "\n")
                        else:
                            save_str.write(str(stock[k]) + "\n")
                    save_str.close()

                    kd_day_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                    kd_week_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                    kd_month_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                    macd_data = [pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"]) for _ in range(4)]

                    download(0)
                    load(0)

                    text_box_clicked = [False for _ in range(4)]
                    text = ''
                elif event.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                else:
                    text += event.unicode
                break
            
            if event.key == pygame.K_e:
                save_str = open('save-4.txt', 'w')
                for k in range(4):
                    if list(filter(lambda a: a == k, choose_list)):
                        if stock[k] + 1 >= len(tickers):
                            save_str.write(str(0) + "\n")
                        else:
                            save_str.write(str(stock[k] + 1) + "\n")
                    else:
                        save_str.write(str(stock[k]) + "\n")
                save_str.close()

                kd_day_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                kd_week_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                kd_month_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                macd_data = [pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"]) for _ in range(4)]

                download(0)
                load(0)
            elif event.key == pygame.K_q:
                save_str = open('save-4.txt', 'w')
                for k in range(4):
                    if list(filter(lambda a: a == k, choose_list)):
                        if stock[k] - 1 < 0:
                            save_str.write(str(len(tickers) - 1) + "\n")
                        else:
                            save_str.write(str(stock[k] - 1) + "\n")
                    else:
                        save_str.write(str(stock[k]) + "\n")
                save_str.close()
                
                kd_day_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                kd_week_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                kd_month_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                macd_data = [pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"]) for _ in range(4)]

                download(0)
                load(0)

            elif event.key == pygame.K_r:
                download(1)
                load(1)

            elif event.key == pygame.K_s:
                tickers.sort(key = kd_month_sort)

                save_str = open('save-4.txt', 'w')
                for k in range(4):
                    save_str.write(str(k) + "\n")
                save_str.close()
                
                kd_day_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                kd_week_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                kd_month_data = [pd.DataFrame(columns=["RSV", "K", "D"]) for _ in range(4)]
                macd_data = [pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD"]) for _ in range(4)]

                download(0)
                load(0)
                
            elif event.key == pygame.K_1:
                if KD_Day_local:
                    KD_Day_local = 0
                    screen_list.remove(('KD_Day', KD_Day_screen_height))
                else:
                    KD_Day_local = len(screen_list)
                    screen_list.append(('KD_Day', KD_Day_screen_height))
            elif event.key == pygame.K_2:
                if KD_Week_local:
                    KD_Week_local = 0
                    screen_list.remove(('KD_Week', KD_Week_screen_height))
                else:
                    KD_Week_local = len(screen_list)
                    screen_list.append(('KD_Week', KD_Week_screen_height))
            elif event.key == pygame.K_3:
                if KD_Month_local:
                    KD_Month_local = 0
                    screen_list.remove(('KD_Month', KD_Month_screen_height))
                else:
                    KD_Month_local = len(screen_list)
                    screen_list.append(('KD_Month', KD_Month_screen_height))
            elif event.key == pygame.K_4:
                if MACD_local:
                    MACD_local = 0
                    screen_list.remove(('MACD', MACD_screen_height))
                else:
                    MACD_local = len(screen_list)
                    screen_list.append(('MACD', MACD_screen_height))

            elif event.key == pygame.K_UP:
                if wheel_bool == -1:
                    wheel_times += 1
                ticker_width += (1.2 ** wheel_times)
                wheel_times += 1
                wheel_bool = 1
            elif event.key == pygame.K_DOWN:
                if wheel_bool == 1:
                    wheel_times -= 1
                ticker_width -= (1.2 ** wheel_times)
                wheel_times -= 1
                wheel_bool = -1
            elif event.key == pygame.K_RIGHT:
                for k in range(4):
                    day_long[k] += 100
                    if day_long[k] > day_long_max[k]:
                        day_long[k] = day_long_max[k]
            elif event.key == pygame.K_LEFT:
                for k in range(4):
                    day_long[k] -= 100

            elif event.key == pygame.K_LCTRL:
                choose_list = []
                pressed_shift = 1

            
            if event.key == pygame.K_1 or event.key == pygame.K_2 or event.key == pygame.K_3 or event.key == pygame.K_4:
                height = 0
                for i in screen_list:
                    if i[0] == 'KD_Day':
                        KD_Day_screen_border_top = KD_Day_screen_border_top_original + height
                    elif i[0] == 'KD_Week':
                        KD_Week_screen_border_top = KD_Week_screen_border_top_original + height
                    elif i[0] == 'KD_Month':
                        KD_Month_screen_border_top = KD_Month_screen_border_top_original + height
                    elif i[0] == 'MACD':
                        MACD_screen_border_top = MACD_screen_border_top_original + height
                    height += i[1]
                    
                screen_height = height
                screen = pygame.display.set_mode(((screen_border_left + screen_width + screen_border_right) * 2, (screen_border_top + screen_height + screen_border_bottom) * 2), pygame.RESIZABLE)
        
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LCTRL:
                pressed_shift = 0
                

    if move_bool:
        move_value += (mouse_x - pygame.mouse.get_pos()[0]) / (ticker_width + 1)
        for k in range(4):
            day_long[k] += int(move_value)
            if day_long[k] > day_long_max[k]:
                day_long[k] = day_long_max[k]
        move_value -= int(move_value)
        mouse_x = pygame.mouse.get_pos()[0]
    
    draw()
    pygame.display.flip()
