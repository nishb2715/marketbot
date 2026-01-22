from db import get_connection

class MarketBot:

    def __init__(self):
        self.conn = get_connection()

    def answer(self, question: str):
        q = question.lower()

        #INDEX QUERIES
        if "nifty" in q or "bank nifty" in q:
            return self._handle_index_query(q)

        #BSE QUERIES
        if "bse" in q:
            return self._handle_bse_query(q)

        #NSE QUERIES
        return self._handle_nse_query(q)

    #INDEX
    def _handle_index_query(self, q):
        cur = self.conn.cursor()

        if "bank" in q:
            index = "NIFTY BANK"
        elif "it" in q:
            index = "NIFTY IT"
        else:
            index = "NIFTY 50"

        cur.execute(
            "SELECT last, change, pchange, high, low FROM nse_indices WHERE index_name=%s",
            (index,)
        )
        row = cur.fetchone()

        if not row:
            return "Index data not available."

        last, change, pchange, high, low = row
        return (
            f"{index}:\n"
            f"Last: {last}\n"
            f"Change: {change} ({pchange}%)\n"
            f"High: {high}, Low: {low}"
        )

    #NSE
    def _handle_nse_query(self, q):
        cur = self.conn.cursor()

        cur.execute("""
            SELECT symbol, price, change, pchange, high, low
            FROM nse_stocks
        """)
        rows = cur.fetchall()

        for symbol, price, change, pchange, high, low in rows:
            if symbol.lower() in q:
                return (
                    f"{symbol} (NSE):\n"
                    f"Price: ₹{price}\n"
                    f"Change: {change} ({pchange}%)\n"
                    f"High: ₹{high}, Low: ₹{low}"
                )

        return "Stock not found in NSE database."

    #BSE
    def _handle_bse_query(self, q):
        cur = self.conn.cursor()

        cur.execute("""
            SELECT name, price, change, pchange, high, low
            FROM bse_stocks
        """)
        rows = cur.fetchall()

        for name, price, change, pchange, high, low in rows:
            if name.lower().split()[0] in q:
                return (
                    f"{name} (BSE):\n"
                    f"Price: ₹{price}\n"
                    f"Change: {change} ({pchange}%)\n"
                    f"High: ₹{high}, Low: ₹{low}"
                )

        return "Stock not found in BSE database."




if __name__ == "__main__":
    bot = MarketBot()

    while True:
        q = input("\nAsk a market question (or type exit): ")
        if q.lower() == "exit":
            break
        print("\n" + bot.answer(q))
