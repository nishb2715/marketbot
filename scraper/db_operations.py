from datetime import datetime
from db import get_connection

def upsert_nse_stock(data):
    conn = get_connection()
    cur = conn.cursor()

    query = """
    INSERT INTO nse_stocks
    (symbol, price, open, high, low, volume, change, pchange, last_updated)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (symbol)
    DO UPDATE SET
        price = EXCLUDED.price,
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        volume = EXCLUDED.volume,
        change = EXCLUDED.change,
        pchange = EXCLUDED.pchange,
        last_updated = EXCLUDED.last_updated;
    """

    cur.execute(query, (
        data["symbol"],
        data["price"],
        data["open"],
        data["high"],
        data["low"],
        data["volume"],
        data["change"],
        data["pChange"],
        datetime.now()
    ))

    conn.commit()
    cur.close()
    conn.close()


def upsert_bse_stock(data):
    conn = get_connection()
    cur = conn.cursor()

    query = """
    INSERT INTO bse_stocks
    (scrip_code, name, price, open, high, low, change, pchange, last_updated)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (scrip_code)
    DO UPDATE SET
        name = EXCLUDED.name,
        price = EXCLUDED.price,
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        change = EXCLUDED.change,
        pchange = EXCLUDED.pchange,
        last_updated = EXCLUDED.last_updated;
    """

    cur.execute(query, (
        data["scrip_code"],
        data["name"],
        data["price"],
        data["open"],
        data["high"],
        data["low"],
        data["change"],
        data["pChange"],
        datetime.now()
    ))

    conn.commit()
    cur.close()
    conn.close()



def upsert_nse_index(name, data):
    conn = get_connection()
    cur = conn.cursor()

    query = """
    INSERT INTO nse_indices
    (index_name, last, open, high, low, change, pchange, last_updated)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    ON CONFLICT (index_name)
    DO UPDATE SET
        last = EXCLUDED.last,
        open = EXCLUDED.open,
        high = EXCLUDED.high,
        low = EXCLUDED.low,
        change = EXCLUDED.change,
        pchange = EXCLUDED.pchange,
        last_updated = EXCLUDED.last_updated;
    """

    cur.execute(query, (
        name,
        data["last"],
        data["open"],
        data["high"],
        data["low"],
        data["change"],
        data["pChange"],
        datetime.now()
    ))

    conn.commit()
    cur.close()
    conn.close()
