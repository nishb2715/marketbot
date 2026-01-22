import requests

def fetch_nse_data():
    url = "https://www.nseindia.com/api/equity-stockIndices?index=NIFTY%2050"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Accept": "application/json",
        "Referer": "https://www.nseindia.com",
        "Accept-Language": "en-US,en;q=0.9"
    }

    session = requests.Session()

    
    session.get("https://www.nseindia.com", headers=headers, timeout=10)

    
    response = session.get(url, headers=headers, timeout=10)

    data = response.json()

    nifty = data["data"][0]

    return {
        "index": "NIFTY 50",
        "last_price": nifty["lastPrice"],
        "change": nifty["change"]
    }



if __name__ == "__main__":
    print(fetch_nse_data())
