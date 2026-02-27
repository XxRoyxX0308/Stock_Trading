import yfinance as yf
import pygame
import math
import pandas as pd
import sys
import os
import glob
import warnings

warnings.filterwarnings('ignore')

# =============================================================================
# Constants and Configuration
# =============================================================================
FONT_SIZE = 18
SCREEN_WIDTH = 1200
SCREEN_BORDER_LEFT = 10
SCREEN_BORDER_TOP = 30
SCREEN_BORDER_RIGHT = 60
SCREEN_BORDER_BOTTOM = 30

QUOTE_SCREEN_HEIGHT = 300
KD_SCREEN_HEIGHT = 100
MACD_SCREEN_HEIGHT = 100
INDICATOR_BORDER_TOP = 30

TICKER_WIDTH_DEFAULT = 5
TICKER_BORDER_X = 1

START_DATE = '1990-01-01'
END_DATE = '2121-12-12'

COLORS = {
    'white': (255, 255, 255),
    'black': (60, 60, 60),
    'light_gray': (200, 200, 200),
    'gray': (150, 150, 150),
    'dark_gray': (30, 30, 30),
    'red': (255, 0, 0),
    'green': (0, 255, 0),
    'dark_red': (180, 60, 60),
    'dark_green': (60, 180, 60),
    'light_red': (255, 180, 180),
    'light_green': (180, 255, 180),
    'blue': (60, 60, 180),
    'text_blue': (0, 0, 180),
    'text_red': (180, 0, 0),
    'yellow': (255, 255, 0),
    'orange': (255, 165, 0),
    'purple': (128, 0, 128),
}

PRICE_SEGMENTS = [1000000, 500000, 200000, 100000, 50000, 20000, 10000, 5000, 2000, 1000, 500, 200, 100, 50, 20, 10]


# =============================================================================
# Signal Strategy Functions (Easy to modify)
# =============================================================================
def buy_signal_strategy(kd_day_k, kd_day_d, kd_week_k, kd_week_d, kd_month_k, kd_month_d, **kwargs):
    """
    Buy signal strategy function.
    Modify this function to change buy signal detection logic.
    
    Current strategy:
    - KD Week K + 10 > KD Week D (weekly K is approaching or above D)
    - KD Month K > KD Month D (monthly trend is bullish)
    
    Args:
        kd_day_k: Daily KD K value
        kd_day_d: Daily KD D value
        kd_week_k: Weekly KD K value
        kd_week_d: Weekly KD D value
        kd_month_k: Monthly KD K value
        kd_month_d: Monthly KD D value
        **kwargs: Additional data for future extensions
    
    Returns:
        bool: True if buy signal, False otherwise
    """
    condition1 = kd_week_k > kd_week_d + 15  # Weekly K approaching D from below
    condition2 = kd_month_k + 5 > kd_month_d      # Monthly bullish trend
    condition3 = kd_day_k < kd_day_d
    
    return condition1 and condition2 and condition3


def sell_signal_strategy(kd_day_k, kd_day_d, kd_week_k, kd_week_d, kd_month_k, kd_month_d, **kwargs):
    """
    Sell signal strategy function (optional, for future use).
    
    Current strategy:
    - KD Week K < KD Week D - 10 (weekly K falling below D)
    - KD Month K < KD Month D (monthly trend is bearish)
    """
    condition1 = kd_week_k < kd_week_d + 15
    condition2 = kd_month_k + 5 < kd_month_d
    condition3 = kd_day_k > kd_day_d
    
    return condition1 and condition2 and condition3


# =============================================================================
# Signal Detector Class
# =============================================================================
class SignalDetector:
    """Detects buy/sell signals based on configurable strategies."""
    
    def __init__(self, buy_strategy=buy_signal_strategy, sell_strategy=sell_signal_strategy):
        self.buy_strategy = buy_strategy
        self.sell_strategy = sell_strategy
    
    def detect_signals(self, ticker_data, kd_day_data, kd_week_data, kd_month_data, macd_data=None):
        """
        Detect buy and sell signals for the entire dataset.
        
        Returns:
            DataFrame with columns: ['buy_signal', 'sell_signal']
        """
        signals = pd.DataFrame(index=ticker_data.index)
        signals['buy_signal'] = False
        signals['sell_signal'] = False
        
        if len(kd_week_data) == 0 or len(kd_month_data) == 0:
            return signals
        
        for i in range(len(ticker_data)):
            if i >= len(kd_week_data) or i >= len(kd_month_data):
                continue
            
            # Prepare data for strategy functions
            strategy_data = {
                'kd_day_k': kd_day_data['K'].iloc[i],
                'kd_day_d': kd_day_data['D'].iloc[i],
                'kd_week_k': kd_week_data['K'].iloc[i],
                'kd_week_d': kd_week_data['D'].iloc[i],
                'kd_month_k': kd_month_data['K'].iloc[i],
                'kd_month_d': kd_month_data['D'].iloc[i],
                'close': ticker_data['Close'].iloc[i],
                'volume': ticker_data['Volume'].iloc[i],
            }
            
            if macd_data is not None and i < len(macd_data):
                strategy_data['macd'] = macd_data['MACD'].iloc[i]
                strategy_data['dif'] = macd_data['DIF'].iloc[i]
                strategy_data['osc'] = macd_data['OSC'].iloc[i]
            
            # Detect signals
            signals.iloc[i, signals.columns.get_loc('buy_signal')] = self.buy_strategy(**strategy_data)
            signals.iloc[i, signals.columns.get_loc('sell_signal')] = self.sell_strategy(**strategy_data)
        
        return signals


# =============================================================================
# Data Manager Class
# =============================================================================
class DataManager:
    """Handles all data loading, downloading, and calculations."""
    
    def __init__(self, tickers_file='data/tickers.txt', save_file='save-1.txt'):
        self.tickers_file = tickers_file
        self.save_file = save_file
        self.tickers = self._load_tickers()
        self.stock_index = 0
        self.ticker_data = pd.DataFrame()
        self.kd_day_data = pd.DataFrame(columns=["RSV", "K", "D"])
        self.kd_week_data = pd.DataFrame(columns=["RSV", "K", "D"])
        self.kd_month_data = pd.DataFrame(columns=["RSV", "K", "D"])
        self.macd_data = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD", "OSC"])
        self.signals = pd.DataFrame(columns=["buy_signal", "sell_signal"])
        self.signal_detector = SignalDetector()
        self.day_long = 0
        self.day_long_max = 0
    
    def _load_tickers(self):
        """Load tickers from file."""
        try:
            with open(self.tickers_file, 'r') as f:
                return f.read().strip().split('\n')
        except FileNotFoundError:
            print(f"Tickers file not found: {self.tickers_file}")
            return []
    
    def _load_stock_index(self):
        """Load current stock index from save file."""
        try:
            with open(self.save_file, 'r') as f:
                return int(f.read().split('\n')[0])
        except (FileNotFoundError, ValueError, IndexError):
            return 0
    
    def _save_stock_index(self, index):
        """Save stock index to file."""
        with open(self.save_file, 'w') as f:
            f.write(f"{index}\n")
    
    def _ensure_data_directory(self, ticker):
        """Ensure data directory exists for ticker."""
        dir_path = f'data/{ticker}'
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
        return dir_path
    
    def _get_data_path(self, ticker, data_type):
        """Get the file path for a specific data type."""
        return f'data/{ticker}/{ticker}_{data_type}.csv'
    
    def download(self, force_download=False):
        """Download ticker data."""
        self.stock_index = self._load_stock_index()
        
        if not self.tickers:
            print("No tickers available")
            return False
        
        if self.stock_index >= len(self.tickers):
            self.stock_index = 0
        
        ticker = self.tickers[self.stock_index]
        self._ensure_data_directory(ticker)
        
        data_path = self._get_data_path(ticker, 'ticker_data')
        
        if force_download or not os.path.exists(data_path):
            print(f"Downloading data for {ticker}...")
            try:
                data = yf.download(ticker, START_DATE, END_DATE, auto_adjust=False, progress=False)
                
                if data is None or data.empty:
                    print(f"No data returned for {ticker}")
                    return False
                
                # Handle multi-level columns if present
                if isinstance(data.columns, pd.MultiIndex):
                    data.columns = data.columns.get_level_values(0)
                
                data.to_csv(data_path)
                print(f"Downloaded and saved data for {ticker}")
            except Exception as e:
                print(f"Error downloading {ticker}: {e}")
                return False
        
        try:
            self.ticker_data = pd.read_csv(data_path)
            self.day_long = len(self.ticker_data.index)
            self.day_long_max = len(self.ticker_data.index)
            return True
        except Exception as e:
            print(f"Error reading ticker data: {e}")
            return False
    
    def _calculate_kd(self, n_period, m_period=1):
        """Calculate KD indicator with given parameters."""
        kd_data = pd.DataFrame(columns=["RSV", "K", "D"])
        
        if len(self.ticker_data) == 0:
            return kd_data
        
        window = n_period * m_period
        kd_data['RSV'] = ((self.ticker_data['Close'] - 
                          self.ticker_data['Low'].rolling(window).min()) / 
                         (self.ticker_data['High'].rolling(window).max() - 
                          self.ticker_data['Low'].rolling(window).min())) * 100
        kd_data['RSV'] = kd_data['RSV'].fillna(50)
        
        kd_data['K'] = 50.0
        kd_data['D'] = 50.0
        
        if m_period == 1:
            # Standard KD calculation
            for i in range(1, len(kd_data)):
                kd_data.loc[kd_data.index[i], 'K'] = (kd_data['K'].iloc[i - 1] * 2 / 3) + (kd_data['RSV'].iloc[i] / 3)
                kd_data.loc[kd_data.index[i], 'D'] = (kd_data['D'].iloc[i - 1] * 2 / 3) + (kd_data['K'].iloc[i] / 3)
        else:
            # Smoothed KD calculation for week/month
            for i in range(m_period, len(kd_data)):
                k_avg = kd_data['K'].iloc[i - m_period:i].mean()
                d_avg = kd_data['D'].iloc[i - m_period:i].mean()
                kd_data.loc[kd_data.index[i], 'K'] = (k_avg * 2 / 3) + (kd_data['RSV'].iloc[i] / 3)
                kd_data.loc[kd_data.index[i], 'D'] = (d_avg * 2 / 3) + (kd_data['K'].iloc[i] / 3)
        
        return kd_data
    
    def _calculate_macd(self):
        """Calculate MACD indicator."""
        macd_data = pd.DataFrame()
        
        if len(self.ticker_data) == 0:
            return pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD", "OSC"])
        
        macd_data['EMA12'] = self.ticker_data['Close'].ewm(span=12).mean()
        macd_data['EMA26'] = self.ticker_data['Close'].ewm(span=26).mean()
        macd_data['DIF'] = macd_data['EMA12'] - macd_data['EMA26']
        macd_data['MACD'] = macd_data['DIF'].ewm(span=9).mean()
        macd_data['OSC'] = macd_data['DIF'] - macd_data['MACD']
        
        return macd_data
    
    def _load_or_calculate_indicator(self, data_type, calculate_func, force_recalculate=False):
        """Load indicator from file or calculate if not exists."""
        ticker = self.tickers[self.stock_index]
        data_path = self._get_data_path(ticker, data_type)
        
        if not force_recalculate and os.path.exists(data_path):
            try:
                data = pd.read_csv(data_path, index_col=0)
                return data
            except Exception as e:
                print(f"Error reading {data_type}: {e}")
        
        data = calculate_func()
        try:
            data.to_csv(data_path)
        except Exception as e:
            print(f"Error saving {data_type}: {e}")
        
        return data
    
    def load(self, force_recalculate=False):
        """Load or calculate all indicators."""
        if len(self.ticker_data) == 0:
            print("No ticker data available")
            return
        
        print(f"Loading indicators for {self.tickers[self.stock_index]}")
        
        self.kd_day_data = self._load_or_calculate_indicator(
            'kd_day_data', 
            lambda: self._calculate_kd(9, 1),
            force_recalculate
        )
        
        self.kd_week_data = self._load_or_calculate_indicator(
            'kd_week_data',
            lambda: self._calculate_kd(9, 7),
            force_recalculate
        )
        
        self.kd_month_data = self._load_or_calculate_indicator(
            'kd_month_data',
            lambda: self._calculate_kd(9, 30),
            force_recalculate
        )
        
        self.macd_data = self._load_or_calculate_indicator(
            'macd_data',
            self._calculate_macd,
            force_recalculate
        )
        
        # Detect buy/sell signals
        self.signals = self.signal_detector.detect_signals(
            self.ticker_data,
            self.kd_day_data,
            self.kd_week_data,
            self.kd_month_data,
            self.macd_data
        )
        print(f"Detected {self.signals['buy_signal'].sum()} buy signals")
    
    def next_stock(self):
        """Move to next stock."""
        new_index = (self.stock_index + 1) % len(self.tickers)
        self._save_stock_index(new_index)
        self._reset_indicators()
    
    def prev_stock(self):
        """Move to previous stock."""
        new_index = (self.stock_index - 1) % len(self.tickers)
        self._save_stock_index(new_index)
        self._reset_indicators()
    
    def go_to_stock(self, index):
        """Go to specific stock index."""
        if 0 <= index < len(self.tickers):
            self._save_stock_index(index)
            self._reset_indicators()
    
    def _reset_indicators(self):
        """Reset all indicator dataframes."""
        self.kd_day_data = pd.DataFrame(columns=["RSV", "K", "D"])
        self.kd_week_data = pd.DataFrame(columns=["RSV", "K", "D"])
        self.kd_month_data = pd.DataFrame(columns=["RSV", "K", "D"])
        self.macd_data = pd.DataFrame(columns=["EMA12", "EMA26", "DIF", "MACD", "OSC"])
        self.signals = pd.DataFrame(columns=["buy_signal", "sell_signal"])
    
    def sort_by_kd_month(self):
        """Sort tickers by KD month D value."""
        def get_kd_month_d(ticker):
            try:
                data = pd.read_csv(self._get_data_path(ticker, 'kd_month_data'))
                return data['D'].iloc[-1]
            except:
                return 50
        
        self.tickers.sort(key=get_kd_month_d)
        self._save_stock_index(0)
        self._reset_indicators()
    
    def save_to_favorites(self):
        """Save current ticker to favorites file."""
        ticker = self.tickers[self.stock_index]
        with open('tickers-good.txt', 'a') as f:
            f.write(f"{ticker}\n")
        print(f"Saved {ticker} to favorites")
    
    @property
    def current_ticker(self):
        """Get current ticker symbol."""
        if self.tickers and 0 <= self.stock_index < len(self.tickers):
            return self.tickers[self.stock_index]
        return ""


# =============================================================================
# Chart Renderer Class
# =============================================================================
class ChartRenderer:
    """Handles all chart rendering."""
    
    def __init__(self, screen, font, data_manager):
        self.screen = screen
        self.font = font
        self.data = data_manager
        self.ticker_width = TICKER_WIDTH_DEFAULT
        self.show_buy_signals = True
        self.show_sell_signals = True
    
    def _get_mouse_data_index(self, mouse_x):
        """Convert mouse x position to data index."""
        adjusted_x = mouse_x + (SCREEN_BORDER_LEFT + SCREEN_WIDTH - mouse_x) % (self.ticker_width + TICKER_BORDER_X) - self.ticker_width / 2 - 1
        if SCREEN_BORDER_LEFT < adjusted_x < SCREEN_BORDER_LEFT + SCREEN_WIDTH:
            index = self.data.day_long - int((SCREEN_BORDER_LEFT + SCREEN_WIDTH - adjusted_x) / (self.ticker_width + TICKER_BORDER_X)) - 1
            if index >= 0:
                return index, adjusted_x
        return None, adjusted_x
    
    def _draw_horizontal_line(self, y, color=COLORS['light_gray']):
        """Draw horizontal line across chart."""
        pygame.draw.line(self.screen, color,
                        (SCREEN_BORDER_LEFT, y),
                        (SCREEN_BORDER_LEFT + SCREEN_WIDTH, y), 1)
    
    def _draw_axis_tick(self, y, label):
        """Draw axis tick and label."""
        pygame.draw.line(self.screen, COLORS['black'],
                        (SCREEN_BORDER_LEFT + SCREEN_WIDTH - 4, y),
                        (SCREEN_BORDER_LEFT + SCREEN_WIDTH + 1, y), 3)
        self.screen.blit(self.font.render(str(label), True, COLORS['black']),
                        (SCREEN_BORDER_LEFT + SCREEN_WIDTH + 5, y - FONT_SIZE / 3))
    
    def draw_dates(self, screen_border_top, screen_height):
        """Draw date axis and vertical lines."""
        if len(self.data.ticker_data) == 0:
            return
        
        days_data = self.data.ticker_data.reset_index()['Date']
        
        for i in range(self.data.day_long):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 1) or i + 1 >= self.data.day_long:
                break
            
            current_month = str(days_data.iloc[self.data.day_long - i - 1])[5:7]
            prev_month = str(days_data.iloc[self.data.day_long - i - 2])[5:7]
            
            if current_month != prev_month:
                x = SCREEN_WIDTH + SCREEN_BORDER_LEFT - (self.ticker_width + TICKER_BORDER_X) * (i + 1) + self.ticker_width / 2
                
                pygame.draw.line(self.screen, COLORS['light_gray'],
                                (x, screen_border_top), (x, screen_border_top + screen_height), 1)
                pygame.draw.line(self.screen, COLORS['black'],
                                (x, screen_border_top + screen_height - 4),
                                (x, screen_border_top + screen_height + 1), 3)
                
                date_str = str(days_data.iloc[self.data.day_long - i - 1])
                if current_month == '01':
                    label = date_str[0:4]
                    offset = -14
                else:
                    label = current_month
                    offset = -6
                
                self.screen.blit(self.font.render(label, True, COLORS['black']),
                                (x + offset, screen_border_top + screen_height + 5))
        
        # Draw mouse crosshair for date
        mouse_pos = pygame.mouse.get_pos()
        index, adjusted_x = self._get_mouse_data_index(mouse_pos[0])
        
        if index is not None:
            date = str(days_data.iloc[index])
            pygame.draw.line(self.screen, COLORS['gray'],
                            (adjusted_x, screen_border_top),
                            (adjusted_x, screen_border_top + screen_height), 1)
            pygame.draw.rect(self.screen, COLORS['black'],
                            (adjusted_x - 36, screen_border_top + screen_height, 72, 16), 0)
            self.screen.blit(self.font.render(f"{date[0:4]}/{date[5:7]}/{date[8:10]}", True, COLORS['white']),
                            (adjusted_x - 30, screen_border_top + screen_height))
    
    def draw_quote(self, border_top):
        """Draw price chart."""
        if len(self.data.ticker_data) == 0:
            return
        
        # Calculate price range
        price_high = self.data.ticker_data['High'].iloc[self.data.day_long - 1]
        price_low = self.data.ticker_data['Low'].iloc[self.data.day_long - 1]
        
        for i in range(self.data.day_long):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 1):
                break
            price_high = max(price_high, self.data.ticker_data['High'].iloc[self.data.day_long - i - 1])
            price_low = min(price_low, self.data.ticker_data['Low'].iloc[self.data.day_long - i - 1])
        
        margin = (price_high - price_low) * 0.05
        price_high += margin
        price_low -= margin
        price_range = price_high - price_low
        
        if price_range == 0:
            return
        
        # Draw price grid
        price_seg = 1
        for seg in PRICE_SEGMENTS:
            if price_high - price_low < seg:
                price_seg = seg // 10
        
        price_line = math.ceil(price_high - price_high % price_seg)
        while price_line > price_low:
            y = border_top + QUOTE_SCREEN_HEIGHT * (price_high - price_line) / price_range
            self._draw_horizontal_line(y)
            self._draw_axis_tick(y, price_line)
            price_line -= price_seg
        
        # Draw mouse crosshair
        mouse_pos = pygame.mouse.get_pos()
        index, adjusted_x = self._get_mouse_data_index(mouse_pos[0])
        
        if index is not None:
            price = self.data.ticker_data['Close'].iloc[index]
            y = border_top + QUOTE_SCREEN_HEIGHT * (price_high - price) / price_range
            pygame.draw.line(self.screen, COLORS['gray'],
                            (SCREEN_BORDER_LEFT, y), (SCREEN_BORDER_LEFT + SCREEN_WIDTH, y), 1)
            pygame.draw.rect(self.screen, COLORS['black'],
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH, y - 8, 50, 16), 0)
            self.screen.blit(self.font.render(f"{price:.2f}", True, COLORS['white']),
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH + 5, y - FONT_SIZE / 3))
        
        # Draw candlesticks
        for i in range(self.data.day_long):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 1):
                break
            
            idx = self.data.day_long - i - 1
            x = SCREEN_WIDTH + SCREEN_BORDER_LEFT - (self.ticker_width + TICKER_BORDER_X) * (i + 1)
            
            open_price = self.data.ticker_data['Open'].iloc[idx]
            close_price = self.data.ticker_data['Close'].iloc[idx]
            high_price = self.data.ticker_data['High'].iloc[idx]
            low_price = self.data.ticker_data['Low'].iloc[idx]
            
            # Draw wick
            pygame.draw.line(self.screen, COLORS['black'],
                            (x + self.ticker_width / 2, border_top + QUOTE_SCREEN_HEIGHT * (price_high - high_price) / price_range),
                            (x + self.ticker_width / 2, border_top + QUOTE_SCREEN_HEIGHT * (price_high - low_price) / price_range), 1)
            
            # Draw body
            if open_price > close_price:  # Bearish
                body_top = open_price
                body_bottom = close_price
                fill_color = COLORS['green']
                border_color = COLORS['dark_green']
            elif open_price < close_price:  # Bullish
                body_top = close_price
                body_bottom = open_price
                fill_color = COLORS['red']
                border_color = COLORS['dark_red']
            else:
                body_top = close_price
                body_bottom = close_price
                fill_color = COLORS['black']
                border_color = COLORS['black']
            
            body_height = max(1, math.ceil(QUOTE_SCREEN_HEIGHT * (body_top - body_bottom) / price_range))
            y = border_top + QUOTE_SCREEN_HEIGHT * (price_high - body_top) / price_range
            
            pygame.draw.rect(self.screen, fill_color, (x, y, self.ticker_width, body_height), 0)
            if open_price != close_price:
                pygame.draw.rect(self.screen, border_color, (x, y, self.ticker_width, body_height), 1)
            
            # Draw buy/sell signals
            if len(self.data.signals) > idx:
                low_y = border_top + QUOTE_SCREEN_HEIGHT * (price_high - low_price) / price_range
                high_y = border_top + QUOTE_SCREEN_HEIGHT * (price_high - high_price) / price_range
                
                if self.show_buy_signals and self.data.signals['buy_signal'].iloc[idx]:
                    marker_size = max(6, min(12, self.ticker_width * 1.5))
                    self._draw_buy_signal_marker(
                        x + self.ticker_width / 2 - marker_size / 2,
                        low_y + 5,
                        marker_size
                    )
                
                if self.show_sell_signals and self.data.signals['sell_signal'].iloc[idx]:
                    marker_size = max(6, min(12, self.ticker_width * 1.5))
                    self._draw_sell_signal_marker(
                        x + self.ticker_width / 2 - marker_size / 2,
                        high_y - marker_size - 5,
                        marker_size
                    )
        
        # Draw labels
        self.screen.blit(self.font.render("Price", True, COLORS['black']),
                        (SCREEN_BORDER_LEFT + 6, border_top + 5))
        
        if index is not None:
            labels = [
                (f"Open {self.data.ticker_data['Open'].iloc[index]:.2f}", 60),
                (f"High {self.data.ticker_data['High'].iloc[index]:.2f}", 160),
                (f"Low {self.data.ticker_data['Low'].iloc[index]:.2f}", 260),
                (f"Close {self.data.ticker_data['Close'].iloc[index]:.2f}", 360),
                (f"Volume {self.data.ticker_data['Volume'].iloc[index]:.0f}", 460),
            ]
            for label, offset in labels:
                self.screen.blit(self.font.render(label, True, COLORS['dark_gray']),
                                (SCREEN_BORDER_LEFT + offset, border_top + 5))
            
            # Show signal status at mouse position
            if len(self.data.signals) > index:
                signal_text = ""
                if self.data.signals['buy_signal'].iloc[index]:
                    signal_text = "BUY SIGNAL"
                    self.screen.blit(self.font.render(signal_text, True, COLORS['orange']),
                                    (SCREEN_BORDER_LEFT + 700, border_top + 5))
                elif self.data.signals['sell_signal'].iloc[index]:
                    signal_text = "SELL SIGNAL"
                    self.screen.blit(self.font.render(signal_text, True, COLORS['purple']),
                                    (SCREEN_BORDER_LEFT + 700, border_top + 5))
    
    def _draw_buy_signal_marker(self, x, y, size=8):
        """Draw buy signal marker (upward triangle)."""
        points = [
            (x, y + size),           # bottom left
            (x + size, y + size),    # bottom right
            (x + size / 2, y)        # top
        ]
        pygame.draw.polygon(self.screen, COLORS['orange'], points)
        pygame.draw.polygon(self.screen, COLORS['dark_red'], points, 2)
    
    def _draw_sell_signal_marker(self, x, y, size=8):
        """Draw sell signal marker (downward triangle)."""
        points = [
            (x, y),                  # top left
            (x + size, y),           # top right
            (x + size / 2, y + size) # bottom
        ]
        pygame.draw.polygon(self.screen, COLORS['purple'], points)
        pygame.draw.polygon(self.screen, COLORS['black'], points, 2)
    
    def draw_kd(self, border_top, height, kd_data, title):
        """Draw KD indicator chart."""
        if len(kd_data) == 0:
            return
        
        kd_high = 110
        kd_low = -10
        kd_range = kd_high - kd_low
        
        # Draw grid
        for i in range(0, 101, 20):
            y = border_top + height * (kd_high - i) / kd_range
            self._draw_horizontal_line(y)
            self._draw_axis_tick(y, i)
        
        # Draw mouse crosshair
        mouse_pos = pygame.mouse.get_pos()
        index, adjusted_x = self._get_mouse_data_index(mouse_pos[0])
        
        if border_top <= mouse_pos[1] <= border_top + height and SCREEN_BORDER_LEFT < adjusted_x < SCREEN_BORDER_LEFT + SCREEN_WIDTH:
            value = kd_high - (mouse_pos[1] - border_top) * kd_range / height
            pygame.draw.line(self.screen, COLORS['gray'],
                            (SCREEN_BORDER_LEFT, mouse_pos[1]), (SCREEN_BORDER_LEFT + SCREEN_WIDTH, mouse_pos[1]), 1)
            pygame.draw.rect(self.screen, COLORS['black'],
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH, mouse_pos[1] - 8, 50, 16), 0)
            self.screen.blit(self.font.render(f"{value:.2f}", True, COLORS['white']),
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH + 5, mouse_pos[1] - FONT_SIZE / 3))
        
        # Draw K and D lines
        for i in range(self.data.day_long - 1):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 2):
                break
            
            idx1 = self.data.day_long - i - 1
            idx2 = self.data.day_long - i - 2
            
            x1 = SCREEN_BORDER_LEFT + SCREEN_WIDTH - (self.ticker_width + TICKER_BORDER_X) * (i + 1) + self.ticker_width / 2
            x2 = SCREEN_BORDER_LEFT + SCREEN_WIDTH - (self.ticker_width + TICKER_BORDER_X) * (i + 2) + self.ticker_width / 2
            
            # K line (blue)
            y1 = border_top + height * (kd_high - kd_data['K'].iloc[idx1]) / kd_range
            y2 = border_top + height * (kd_high - kd_data['K'].iloc[idx2]) / kd_range
            pygame.draw.line(self.screen, COLORS['blue'], (x1, y1), (x2, y2), 1)
            
            # D line (red)
            y1 = border_top + height * (kd_high - kd_data['D'].iloc[idx1]) / kd_range
            y2 = border_top + height * (kd_high - kd_data['D'].iloc[idx2]) / kd_range
            pygame.draw.line(self.screen, COLORS['dark_red'], (x1, y1), (x2, y2), 1)
        
        # Draw labels
        self.screen.blit(self.font.render(title, True, COLORS['black']),
                        (SCREEN_BORDER_LEFT + 6, border_top + 5))
        
        if index is not None and index < len(kd_data):
            self.screen.blit(self.font.render(f"K {kd_data['K'].iloc[index]:.2f}", True, COLORS['text_blue']),
                            (SCREEN_BORDER_LEFT + 80, border_top + 5))
            self.screen.blit(self.font.render(f"D {kd_data['D'].iloc[index]:.2f}", True, COLORS['text_red']),
                            (SCREEN_BORDER_LEFT + 160, border_top + 5))
    
    def draw_macd(self, border_top, height):
        """Draw MACD indicator chart."""
        if len(self.data.macd_data) == 0:
            return
        
        # Calculate range
        macd_high = 0
        macd_low = 0
        
        for i in range(self.data.day_long):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 1):
                break
            idx = self.data.day_long - i - 1
            macd_high = max(macd_high, self.data.macd_data['DIF'].iloc[idx], self.data.macd_data['OSC'].iloc[idx])
            macd_low = min(macd_low, self.data.macd_data['DIF'].iloc[idx], self.data.macd_data['OSC'].iloc[idx])
        
        # Draw background colors based on OSC trend
        for i in range(self.data.day_long - 1):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 1):
                break
            
            idx1 = self.data.day_long - i - 1
            idx2 = self.data.day_long - i - 2
            x = SCREEN_BORDER_LEFT + SCREEN_WIDTH - (self.ticker_width + TICKER_BORDER_X) * (i + 1)
            
            if self.data.macd_data['OSC'].iloc[idx1] > self.data.macd_data['OSC'].iloc[idx2]:
                color = COLORS['light_red']
            elif self.data.macd_data['OSC'].iloc[idx1] < self.data.macd_data['OSC'].iloc[idx2]:
                color = COLORS['light_green']
            else:
                color = (180, 180, 180)
            
            pygame.draw.rect(self.screen, color, (x, border_top, self.ticker_width, height), 0)
        
        margin = (macd_high - macd_low) * 0.1
        macd_high += margin
        macd_low -= margin
        macd_range = macd_high - macd_low
        
        if macd_range == 0:
            return
        
        # Draw grid
        macd_seg = 2 if macd_high - macd_low > 8 else 1
        macd_line = math.ceil(macd_high - macd_high % macd_seg)
        while macd_line > macd_low:
            y = border_top + height * (macd_high - macd_line) / macd_range
            self._draw_horizontal_line(y)
            self._draw_axis_tick(y, macd_line)
            macd_line -= macd_seg
        
        # Draw mouse crosshair
        mouse_pos = pygame.mouse.get_pos()
        index, adjusted_x = self._get_mouse_data_index(mouse_pos[0])
        
        if border_top <= mouse_pos[1] <= border_top + height and SCREEN_BORDER_LEFT < adjusted_x < SCREEN_BORDER_LEFT + SCREEN_WIDTH:
            value = macd_high - (mouse_pos[1] - border_top) * macd_range / height
            pygame.draw.line(self.screen, COLORS['gray'],
                            (SCREEN_BORDER_LEFT, mouse_pos[1]), (SCREEN_BORDER_LEFT + SCREEN_WIDTH, mouse_pos[1]), 1)
            pygame.draw.rect(self.screen, COLORS['black'],
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH, mouse_pos[1] - 8, 50, 16), 0)
            self.screen.blit(self.font.render(f"{value:.2f}", True, COLORS['white']),
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH + 5, mouse_pos[1] - FONT_SIZE / 3))
        
        # Draw OSC bars and lines
        zero_y = border_top + height * macd_high / macd_range
        
        for i in range(self.data.day_long - 1):
            if SCREEN_WIDTH < (self.ticker_width + TICKER_BORDER_X) * (i + 1):
                break
            
            idx = self.data.day_long - i - 1
            x = SCREEN_BORDER_LEFT + SCREEN_WIDTH - (self.ticker_width + TICKER_BORDER_X) * (i + 1)
            osc = self.data.macd_data['OSC'].iloc[idx]
            
            if osc < 0:
                bar_height = max(1, math.ceil(height * -osc / macd_range))
                pygame.draw.rect(self.screen, COLORS['green'], (x, zero_y, self.ticker_width, bar_height), 0)
                pygame.draw.rect(self.screen, COLORS['dark_green'], (x, zero_y, self.ticker_width, bar_height), 1)
            elif osc > 0:
                bar_height = max(1, math.ceil(height * osc / macd_range))
                y = border_top + height * (macd_high - osc) / macd_range
                pygame.draw.rect(self.screen, COLORS['red'], (x, y, self.ticker_width, bar_height), 0)
                pygame.draw.rect(self.screen, COLORS['dark_red'], (x, y, self.ticker_width, bar_height), 1)
            
            # Draw MACD and DIF lines
            if SCREEN_WIDTH > (self.ticker_width + TICKER_BORDER_X) * (i + 2):
                idx2 = self.data.day_long - i - 2
                x1 = x + self.ticker_width / 2
                x2 = SCREEN_BORDER_LEFT + SCREEN_WIDTH - (self.ticker_width + TICKER_BORDER_X) * (i + 2) + self.ticker_width / 2
                
                y1 = border_top + height * (macd_high - self.data.macd_data['MACD'].iloc[idx]) / macd_range
                y2 = border_top + height * (macd_high - self.data.macd_data['MACD'].iloc[idx2]) / macd_range
                pygame.draw.line(self.screen, COLORS['blue'], (x1, y1), (x2, y2), 1)
                
                y1 = border_top + height * (macd_high - self.data.macd_data['DIF'].iloc[idx]) / macd_range
                y2 = border_top + height * (macd_high - self.data.macd_data['DIF'].iloc[idx2]) / macd_range
                pygame.draw.line(self.screen, COLORS['dark_red'], (x1, y1), (x2, y2), 1)
        
        # Draw labels
        self.screen.blit(self.font.render("MACD", True, COLORS['black']),
                        (SCREEN_BORDER_LEFT + 6, border_top + 5))
        
        if index is not None and index < len(self.data.macd_data):
            self.screen.blit(self.font.render(f"MACD {self.data.macd_data['MACD'].iloc[index]:.2f}", True, COLORS['text_blue']),
                            (SCREEN_BORDER_LEFT + 80, border_top + 5))
            self.screen.blit(self.font.render(f"DIF {self.data.macd_data['DIF'].iloc[index]:.2f}", True, COLORS['text_red']),
                            (SCREEN_BORDER_LEFT + 180, border_top + 5))


# =============================================================================
# Main Application Class
# =============================================================================
class StockTradingApp:
    """Main application class."""
    
    def __init__(self):
        self.data = DataManager()
        self.screen_list = []
        self.screen_height = 0
        self.wheel_times = 0
        self.wheel_direction = 0
        self.text = ''
        self.text_box_clicked = False
        self.text_input_box = None
        self.move_bool = False
        self.move_value = 0
        self.mouse_x = 0
        
        # Indicator visibility
        self.show_kd_day = True
        self.show_kd_week = True
        self.show_kd_month = True
        self.show_macd = True
        
        self._init_pygame()
        self._setup_screen_list()
        self._load_data()
    
    def _init_pygame(self):
        """Initialize pygame."""
        pygame.init()
        pygame.display.set_caption('Stock Trading Viewer')
        pygame.font.init()
        self.font = pygame.font.SysFont(None, FONT_SIZE)
    
    def _setup_screen_list(self):
        """Setup initial screen list."""
        self.screen_list = [
            ('quote', QUOTE_SCREEN_HEIGHT),
            ('KD_Day', KD_SCREEN_HEIGHT),
            ('MACD', MACD_SCREEN_HEIGHT),
            ('KD_Week', KD_SCREEN_HEIGHT),
            ('KD_Month', KD_SCREEN_HEIGHT),
        ]
        self._update_screen_height()
    
    def _update_screen_height(self):
        """Update total screen height based on visible panels."""
        self.screen_height = sum(item[1] for item in self.screen_list)
        self.screen = pygame.display.set_mode(
            (SCREEN_BORDER_LEFT + SCREEN_WIDTH + SCREEN_BORDER_RIGHT,
             SCREEN_BORDER_TOP + self.screen_height + SCREEN_BORDER_BOTTOM),
            pygame.RESIZABLE
        )
        self.renderer = ChartRenderer(self.screen, self.font, self.data)
    
    def _load_data(self):
        """Load stock data."""
        if self.data.download():
            self.data.load()
    
    def _toggle_indicator(self, name, height, show_attr):
        """Toggle visibility of an indicator."""
        current = getattr(self, show_attr)
        if current:
            setattr(self, show_attr, False)
            self.screen_list = [(n, h) for n, h in self.screen_list if n != name]
        else:
            setattr(self, show_attr, True)
            self.screen_list.append((name, height))
        self._update_screen_height()
    
    def _handle_key_event(self, event):
        """Handle keyboard events."""
        if self.text_box_clicked:
            if event.key == pygame.K_RETURN:
                try:
                    index = int(self.text)
                    self.data.go_to_stock(index)
                    self._load_data()
                except ValueError:
                    pass
                self.text_box_clicked = False
                self.text = ''
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
            else:
                self.text += event.unicode
            return
        
        if event.key == pygame.K_e:
            self.data.next_stock()
            self._load_data()
        elif event.key == pygame.K_q:
            self.data.prev_stock()
            self._load_data()
        elif event.key == pygame.K_r:
            self.data.download(force_download=True)
            self.data.load(force_recalculate=True)
        elif event.key == pygame.K_s:
            self.data.sort_by_kd_month()
            self._load_data()
        elif event.key == pygame.K_o:
            self.data.save_to_favorites()
        elif event.key == pygame.K_1:
            self._toggle_indicator('KD_Day', KD_SCREEN_HEIGHT, 'show_kd_day')
        elif event.key == pygame.K_2:
            self._toggle_indicator('KD_Week', KD_SCREEN_HEIGHT, 'show_kd_week')
        elif event.key == pygame.K_3:
            self._toggle_indicator('KD_Month', KD_SCREEN_HEIGHT, 'show_kd_month')
        elif event.key == pygame.K_4:
            self._toggle_indicator('MACD', MACD_SCREEN_HEIGHT, 'show_macd')
        elif event.key == pygame.K_5:
            # Toggle buy signals visibility
            self.renderer.show_buy_signals = not self.renderer.show_buy_signals
        elif event.key == pygame.K_6:
            # Toggle sell signals visibility
            self.renderer.show_sell_signals = not self.renderer.show_sell_signals
        elif event.key == pygame.K_UP:
            self._zoom_in()
        elif event.key == pygame.K_DOWN:
            self._zoom_out()
        elif event.key == pygame.K_RIGHT:
            self.data.day_long = min(self.data.day_long + 100, self.data.day_long_max)
        elif event.key == pygame.K_LEFT:
            self.data.day_long = max(1, self.data.day_long - 100)
    
    def _zoom_in(self):
        """Zoom in on chart."""
        if self.wheel_direction == -1:
            self.wheel_times += 1
        self.renderer.ticker_width += (1.2 ** self.wheel_times)
        self.wheel_times += 1
        self.wheel_direction = 1
    
    def _zoom_out(self):
        """Zoom out on chart."""
        if self.wheel_direction == 1:
            self.wheel_times -= 1
        self.renderer.ticker_width -= (1.2 ** self.wheel_times)
        self.wheel_times -= 1
        self.wheel_direction = -1
    
    def _draw(self):
        """Draw all components."""
        self.screen.fill(COLORS['white'])
        
        current_top = SCREEN_BORDER_TOP
        total_height = sum(item[1] for item in self.screen_list)
        
        # Draw date axis
        self.renderer.draw_dates(SCREEN_BORDER_TOP, total_height)
        
        # Draw each panel
        for name, height in self.screen_list:
            if name == 'quote':
                self.renderer.draw_quote(current_top)
            elif name == 'KD_Day':
                self.renderer.draw_kd(current_top, height, self.data.kd_day_data, "KD_Day")
            elif name == 'KD_Week':
                self.renderer.draw_kd(current_top, height, self.data.kd_week_data, "KD_Week")
            elif name == 'KD_Month':
                self.renderer.draw_kd(current_top, height, self.data.kd_month_data, "KD_Month")
            elif name == 'MACD':
                self.renderer.draw_macd(current_top, height)
            current_top += height
        
        # Draw border
        pygame.draw.rect(self.screen, COLORS['black'],
                        (SCREEN_BORDER_LEFT, SCREEN_BORDER_TOP, SCREEN_WIDTH, self.screen_height), 2)
        
        # Draw panel separators
        current_top = SCREEN_BORDER_TOP
        for _, height in self.screen_list[:-1]:
            current_top += height
            pygame.draw.line(self.screen, COLORS['black'],
                            (SCREEN_BORDER_LEFT, current_top),
                            (SCREEN_BORDER_LEFT + SCREEN_WIDTH - 2, current_top), 2)
        
        # Draw header
        self.screen.blit(self.font.render(f"{self.data.current_ticker}   {self.data.stock_index}", True, COLORS['black']),
                        (SCREEN_BORDER_LEFT + 6, 10))
        
        # Draw signal toggle status
        buy_status = "ON" if self.renderer.show_buy_signals else "OFF"
        sell_status = "ON" if self.renderer.show_sell_signals else "OFF"
        signal_info = f"Buy[5]:{buy_status} Sell[6]:{sell_status}"
        self.screen.blit(self.font.render(signal_info, True, COLORS['dark_gray']),
                        (SCREEN_BORDER_LEFT + 200, 10))
        
        # Draw text input box
        box_color = COLORS['gray'] if self.text_box_clicked else COLORS['black']
        self.text_input_box = pygame.draw.rect(self.screen, box_color,
                                               (SCREEN_BORDER_LEFT + 80, SCREEN_BORDER_TOP - 22, 40, 16), 1)
        self.screen.blit(self.font.render(self.text, True, COLORS['black']),
                        (SCREEN_BORDER_LEFT + 88, SCREEN_BORDER_TOP - 20))
    
    def run(self):
        """Main application loop."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        self.text_box_clicked = self.text_input_box and self.text_input_box.collidepoint(event.pos)
                    elif event.button == 2:
                        self.move_bool = True
                        self.mouse_x = event.pos[0]
                    elif event.button == 4:
                        self._zoom_in()
                    elif event.button == 5:
                        self._zoom_out()
                
                if event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 2:
                        self.move_bool = False
                
                if event.type == pygame.KEYDOWN:
                    self._handle_key_event(event)
            
            # Handle mouse drag
            if self.move_bool:
                current_x = pygame.mouse.get_pos()[0]
                self.move_value += (self.mouse_x - current_x) / (self.renderer.ticker_width + 1)
                self.data.day_long = min(self.data.day_long + int(self.move_value), self.data.day_long_max)
                self.data.day_long = max(1, self.data.day_long)
                self.move_value -= int(self.move_value)
                self.mouse_x = current_x
            
            self._draw()
            pygame.display.flip()


# =============================================================================
# Entry Point
# =============================================================================
if __name__ == '__main__':
    app = StockTradingApp()
    app.run()
