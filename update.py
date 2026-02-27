import yfinance as yf
import pandas as pd
import os
import warnings
from multiprocessing import Pool, cpu_count
from functools import partial
import time

warnings.filterwarnings('ignore')

# =============================================================================
# Constants
# =============================================================================
START_DATE = '1990-01-01'
END_DATE = '2121-12-12'
TICKERS_FILE = 'data/tickers-now.txt'
DATA_DIR = 'data'


# =============================================================================
# Stock Data Processor Class
# =============================================================================
class StockDataProcessor:
    """Handles downloading and processing of stock data for a single ticker."""
    
    def __init__(self, ticker):
        self.ticker = ticker
        self.ticker_data = pd.DataFrame()
        self.data_dir = f'{DATA_DIR}/{ticker}'
    
    def _ensure_directory(self):
        """Ensure data directory exists."""
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)
    
    def _get_path(self, data_type):
        """Get file path for a specific data type."""
        return f'{self.data_dir}/{self.ticker}_{data_type}.csv'
    
    def download(self):
        """Download ticker data from Yahoo Finance."""
        self._ensure_directory()
        
        try:
            data = yf.download(self.ticker, START_DATE, END_DATE, auto_adjust=False, progress=False)
            
            if data is None or data.empty:
                print(f"  [WARN] No data returned for {self.ticker}")
                return False
            
            # Handle multi-level columns
            if isinstance(data.columns, pd.MultiIndex):
                data.columns = data.columns.get_level_values(0)
            
            data.to_csv(self._get_path('ticker_data'))
            self.ticker_data = pd.read_csv(self._get_path('ticker_data'))
            return True
            
        except Exception as e:
            print(f"  [ERROR] Failed to download {self.ticker}: {e}")
            return False
    
    def _calculate_kd(self, n_period, m_period, data_type):
        """Calculate and save KD indicator."""
        if len(self.ticker_data) == 0:
            return
        
        kd_data = pd.DataFrame(columns=["RSV", "K", "D"])
        window = n_period * m_period
        
        # Calculate RSV
        rolling_low = self.ticker_data['Low'].rolling(window).min()
        rolling_high = self.ticker_data['High'].rolling(window).max()
        
        kd_data['RSV'] = ((self.ticker_data['Close'] - rolling_low) / 
                         (rolling_high - rolling_low)) * 100
        kd_data['RSV'] = kd_data['RSV'].fillna(50)
        
        # Initialize K and D
        kd_data['K'] = 50.0
        kd_data['D'] = 50.0
        
        if m_period == 1:
            # Standard KD calculation
            for i in range(1, len(kd_data)):
                kd_data.loc[kd_data.index[i], 'K'] = (kd_data['K'].iloc[i - 1] * 2 / 3) + (kd_data['RSV'].iloc[i] / 3)
                kd_data.loc[kd_data.index[i], 'D'] = (kd_data['D'].iloc[i - 1] * 2 / 3) + (kd_data['K'].iloc[i] / 3)
        else:
            # Smoothed KD calculation
            for i in range(m_period, len(kd_data)):
                # k_avg = kd_data['K'].iloc[i - m_period:i].mean()
                # d_avg = kd_data['D'].iloc[i - m_period:i].mean()
                kd_data.loc[kd_data.index[i], 'K'] = (kd_data['K'].iloc[i - m_period:i].mean() * 2 / 3) + (kd_data['RSV'].iloc[i] / 3)
                kd_data.loc[kd_data.index[i], 'D'] = (kd_data['D'].iloc[i - m_period:i].mean() * 2 / 3) + (kd_data['K'].iloc[i] / 3)
        
        kd_data.to_csv(self._get_path(data_type))
    
    def _calculate_macd(self):
        """Calculate and save MACD indicator."""
        if len(self.ticker_data) == 0:
            return
        
        macd_data = pd.DataFrame()
        macd_data['EMA12'] = self.ticker_data['Close'].ewm(span=12).mean()
        macd_data['EMA26'] = self.ticker_data['Close'].ewm(span=26).mean()
        macd_data['DIF'] = macd_data['EMA12'] - macd_data['EMA26']
        macd_data['MACD'] = macd_data['DIF'].ewm(span=9).mean()
        macd_data['OSC'] = macd_data['DIF'] - macd_data['MACD']
        
        macd_data.to_csv(self._get_path('macd_data'))
    
    def calculate_all_indicators(self):
        """Calculate all technical indicators."""
        self._calculate_kd(9, 1, 'kd_day_data')
        self._calculate_kd(9, 7, 'kd_week_data')
        self._calculate_kd(9, 30, 'kd_month_data')
        self._calculate_macd()
    
    def process(self):
        """Download and process all data for this ticker."""
        if self.download():
            self.calculate_all_indicators()
            return True
        return False


# =============================================================================
# Worker Function for Multiprocessing
# =============================================================================
def process_ticker(ticker):
    """Process a single ticker (for multiprocessing)."""
    try:
        processor = StockDataProcessor(ticker)
        success = processor.process()
        status = "OK" if success else "FAILED"
        return (ticker, status)
    except Exception as e:
        return (ticker, f"ERROR: {e}")


# =============================================================================
# Stock Updater Class
# =============================================================================
class StockUpdater:
    """Main class to update all stock data using multiprocessing."""
    
    def __init__(self, tickers_file=TICKERS_FILE, num_processes=None):
        self.tickers_file = tickers_file
        self.tickers = self._load_tickers()
        self.num_processes = num_processes or max(1, cpu_count() - 2)
    
    def _load_tickers(self):
        """Load tickers from file."""
        try:
            with open(self.tickers_file, 'r') as f:
                tickers = [line.strip() for line in f.readlines() if line.strip()]
            return tickers
        except FileNotFoundError:
            print(f"[ERROR] Tickers file not found: {self.tickers_file}")
            return []
    
    def update_single(self, ticker):
        """Update a single ticker (sequential)."""
        print(f"Processing {ticker}...")
        result = process_ticker(ticker)
        print(f"  {result[0]}: {result[1]}")
        return result
    
    def update_all_sequential(self):
        """Update all tickers sequentially."""
        print(f"Updating {len(self.tickers)} tickers sequentially...")
        start_time = time.time()
        
        results = []
        for i, ticker in enumerate(self.tickers):
            print(f"[{i+1}/{len(self.tickers)}] Processing {ticker}...")
            result = process_ticker(ticker)
            results.append(result)
            print(f"  {result[1]}")
        
        elapsed = time.time() - start_time
        self._print_summary(results, elapsed)
        return results
    
    def update_all_parallel(self):
        """Update all tickers using multiprocessing."""
        print(f"Updating {len(self.tickers)} tickers using {self.num_processes} processes...")
        start_time = time.time()
        
        with Pool(processes=self.num_processes) as pool:
            results = []
            for i, result in enumerate(pool.imap_unordered(process_ticker, self.tickers)):
                results.append(result)
                print(f"[{i+1}/{len(self.tickers)}] {result[0]}: {result[1]}")
        
        elapsed = time.time() - start_time
        self._print_summary(results, elapsed)
        return results
    
    def _print_summary(self, results, elapsed_time):
        """Print summary of update results."""
        success_count = sum(1 for _, status in results if status == "OK")
        failed_count = len(results) - success_count
        
        print("\n" + "=" * 50)
        print("UPDATE SUMMARY")
        print("=" * 50)
        print(f"Total tickers: {len(results)}")
        print(f"Successful: {success_count}")
        print(f"Failed: {failed_count}")
        print(f"Time elapsed: {elapsed_time:.2f} seconds")
        print("=" * 50)
        
        if failed_count > 0:
            print("\nFailed tickers:")
            for ticker, status in results:
                if status != "OK":
                    print(f"  - {ticker}: {status}")


# =============================================================================
# Entry Point
# =============================================================================
if __name__ == '__main__':
    updater = StockUpdater()
    
    if len(updater.tickers) == 0:
        print("No tickers to process.")
    elif len(updater.tickers) == 1:
        # Single ticker - no need for multiprocessing
        updater.update_all_sequential()
    else:
        # Multiple tickers - use multiprocessing
        updater.update_all_parallel()
