import requests
import json
from datetime import datetime
import time
from db_operations import (
    upsert_nse_stock,
    upsert_bse_stock,
    upsert_nse_index
)


class StockDataBot:
    def __init__(self):
        self.nse_session = requests.Session()
        self.bse_session = requests.Session()
        self.setup_sessions()
        self.data_cache = {
            'nse': {},
            'bse': {},
            'last_updated': None
        }
    
    def setup_sessions(self):
        """Setup session headers for NSE and BSE"""
        
        self.nse_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'Referer': 'https://www.nseindia.com/',
            'Connection': 'keep-alive'
        }
        self.nse_session.headers.update(self.nse_headers)
        
        
        try:
            self.nse_session.get('https://www.nseindia.com/', timeout=10)
        except Exception as e:
            print(f"NSE session initialization error: {e}")
    
    def get_nse_quote(self, symbol):
        """Get NSE stock quote"""
        try:
            url = f'https://www.nseindia.com/api/quote-equity?symbol={symbol}'
            response = self.nse_session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return {
                    'symbol': symbol,
                    'exchange': 'NSE',
                    'price': data.get('priceInfo', {}).get('lastPrice'),
                    'open': data.get('priceInfo', {}).get('open'),
                    'high': data.get('priceInfo', {}).get('intraDayHighLow', {}).get('max'),
                    'low': data.get('priceInfo', {}).get('intraDayHighLow', {}).get('min'),
                    'volume': data.get('preOpenMarket', {}).get('totalTradedVolume'),
                    'change': data.get('priceInfo', {}).get('change'),
                    'pChange': data.get('priceInfo', {}).get('pChange')
                }
        except Exception as e:
            print(f"Error fetching NSE data for {symbol}: {e}")
            return None
    
    def get_nse_indices(self):
        """Get NSE market indices"""
        try:
            url = 'https://www.nseindia.com/api/allIndices'
            response = self.nse_session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                indices = {}
                for idx in data.get('data', []):
                    name = idx.get('index')
                    indices[name] = {
                        'last': idx.get('last'),
                        'change': idx.get('variation'),
                        'pChange': idx.get('percentChange'),
                        'open': idx.get('open'),
                        'high': idx.get('high'),
                        'low': idx.get('low')
                    }
                return indices
        except Exception as e:
            print(f"Error fetching NSE indices: {e}")
            return None
    
    def get_bse_quote(self, scrip_code):
        """Get BSE stock quote - using correct API structure"""
        try:
            url = f'https://api.bseindia.com/BseIndiaAPI/api/GetScripHeaderData/w?Debtflag=&scripcode={scrip_code}&seriesid='
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Referer': 'https://www.bseindia.com/',
                'Accept': 'application/json'
            }
            response = self.bse_session.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                
                curr_rate = data.get('CurrRate', {})
                company = data.get('Cmpname', {})
                header = data.get('Header', {})
                
                
                ltp = curr_rate.get('LTP', '0')
                chg = curr_rate.get('Chg', '0').replace('+', '')
                pchg = curr_rate.get('PcChg', '0').replace('+', '')
                
                return {
                    'scrip_code': scrip_code,
                    'exchange': 'BSE',
                    'name': company.get('FullN'),
                    'price': float(ltp) if ltp else None,
                    'change': float(chg) if chg else None,
                    'pChange': float(pchg) if pchg else None,
                    'prev_close': float(header.get('PrevClose', 0)) if header.get('PrevClose') else None,
                    'open': float(header.get('Open', 0)) if header.get('Open') else None,
                    'high': float(header.get('High', 0)) if header.get('High') else None,
                    'low': float(header.get('Low', 0)) if header.get('Low') else None,
                    'timestamp': header.get('Ason')
                }
        except Exception as e:
            print(f"Error fetching BSE data for {scrip_code}: {e}")
        
        return None
    
    def update_data(self, nse_symbols=None, bse_scrips=None):
        """Update cached data from both exchanges"""
        print("Updating market data...")
        
        
        indices = self.get_nse_indices()
        if indices:
            self.data_cache['nse']['indices'] = indices

            
            for name, data in indices.items():
                upsert_nse_index(name, data)

        
        
        if nse_symbols:
            for symbol in nse_symbols:
                quote = self.get_nse_quote(symbol)
                if quote:
                    self.data_cache['nse'][symbol] = quote

                    
                    upsert_nse_stock(quote)

                time.sleep(0.5)

        
        
        if bse_scrips:
            for scrip in bse_scrips:
                quote = self.get_bse_quote(scrip)
                if quote:
                    self.data_cache['bse'][scrip] = quote

                    
                    upsert_bse_stock(quote)

                    print(f"✓ BSE {scrip} ({quote.get('name', 'Unknown')}) data fetched")
                else:
                    print(f"✗ Failed to fetch BSE {scrip}")
                time.sleep(0.5)

        
        self.data_cache['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        print(f"Data updated at {self.data_cache['last_updated']}")
    
    def query(self, question):
        """Answer questions based on cached data"""
        question_lower = question.lower()
        
        
        if self.data_cache['last_updated']:
            last_update = datetime.strptime(self.data_cache['last_updated'], '%Y-%m-%d %H:%M:%S')
            if (datetime.now() - last_update).seconds > 300:
                print("Data is stale. Please update data first.")
        
        
        if 'nifty' in question_lower or 'sensex' in question_lower:
            return self._query_indices(question_lower)
        
        
        for symbol in self.data_cache['nse']:
            if symbol != 'indices' and symbol.lower() in question_lower:
                return self._format_stock_response(self.data_cache['nse'][symbol])
        
        for scrip in self.data_cache['bse']:
            if str(scrip).lower() in question_lower:
                return self._format_stock_response(self.data_cache['bse'][scrip])
        
        return "I couldn't find relevant data for your query. Please be more specific or update the data."
    
    def _query_indices(self, question):
        """Handle index-related queries"""
        indices = self.data_cache['nse'].get('indices', {})
        if 'nifty 50' in question or 'nifty50' in question:
            data = indices.get('NIFTY 50')
            if data:
                return f"NIFTY 50: {data['last']}, Change: {data['change']} ({data['pChange']}%), High: {data['high']}, Low: {data['low']}"
        
        if 'bank nifty' in question or 'banknifty' in question:
            data = indices.get('NIFTY BANK')
            if data:
                return f"NIFTY BANK: {data['last']}, Change: {data['change']} ({data['pChange']}%), High: {data['high']}, Low: {data['low']}"
        
        
        result = "Major Indices:\n"
        for idx_name in ['NIFTY 50', 'NIFTY BANK', 'NIFTY IT']:
            if idx_name in indices:
                data = indices[idx_name]
                result += f"{idx_name}: {data['last']} ({data['pChange']:+.2f}%)\n"
        return result
    
    def _format_stock_response(self, data):
        """Format stock data for response"""
        if not data:
            return "No data available"
        
        symbol_display = data.get('name') or data.get('symbol') or data.get('scrip_code')
        response = f"{symbol_display} on {data['exchange']}:\n"
        response += f"Price: ₹{data['price']}\n"
        if data.get('change') is not None:
            response += f"Change: {data['change']} ({data.get('pChange', 0):+.2f}%)\n"
        if data.get('open'):
            response += f"Open: ₹{data['open']}\n"
        if data.get('high') and data.get('low'):
            response += f"High: ₹{data['high']}, Low: ₹{data['low']}\n"
        if data.get('volume'):
            response += f"Volume: {data['volume']:,}\n"
        return response


# Example usage
if __name__ == "__main__":
    
    bot = StockDataBot()
    
    
    nse_symbols = ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK']
    bse_scrips = ['500325', '532540', '500209']  # RELIANCE, TCS, INFY on BSE
    
    
    bot.update_data(nse_symbols=nse_symbols, bse_scrips=bse_scrips)
    
    
    print("\n" + "="*50)
    print(bot.query("What is the price of RELIANCE?"))
    print("\n" + "="*50)
    print(bot.query("Show me NIFTY 50"))
    print("\n" + "="*50)
    print(bot.query("TCS stock price"))
    print("\n" + "="*50)
    
    
    print("BSE Data Check:")
    for scrip in bse_scrips:
        if scrip in bot.data_cache['bse']:
            print(bot._format_stock_response(bot.data_cache['bse'][scrip]))
            print("-" * 50)
        else:
            print(f"No data for BSE scrip {scrip}")
            print("-" * 50)