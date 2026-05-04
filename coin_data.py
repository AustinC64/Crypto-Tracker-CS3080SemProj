"""Author: Zanyar Zohourian Shahzadi
Date: 2025-07-19
License: CC BY-NC-SA 4.0
Description: Gets coin price and order book data from Coinbase API

Editied by Austin Cuellar on 2026-05-01 to add live data fetching for Crypto_Plotter.py
"""
import requests
import pandas as pd
import time

def get_coin_price(coin='btc'):
    url = f"https://api.coinbase.com/v2/prices/{coin.upper()}-USD/spot"
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raises an HTTPError for bad responses
        data = response.json()
        price = float(data['data']['amount'])
        return price
    except (requests.RequestException, ValueError, KeyError) as e:
        raise Exception(f"Error fetching {coin.upper()} price: {e}")

def depth_chart(coin='btc'):
    # Coinbase API URL for order book
    url = f"https://api.exchange.coinbase.com/products/{coin.upper()}-USD/book"

    # Parameters: level=2 for top 50 bids and asks
    params = {"level": 2}

    # Send GET request
    response = requests.get(url, params=params)

    if response.status_code == 200:
        order_book = response.json()

        # Print bids and askss']:
        df_bids = pd.DataFrame(order_book['bids'], columns=['price', 'size', 'num-orders'])
        df_asks = pd.DataFrame(order_book['asks'], columns=['price', 'size', 'num-orders'])
        # convert to float
        df_bids['price'] = df_bids['price'].astype(float)
        df_bids['size'] = df_bids['size'].astype(float)
        df_asks['price'] = df_asks['price'].astype(float)
        df_asks['size'] = df_asks['size'].astype(float)

        # wait 1 minute and fetch price using
        print(f"Fetching {coin.upper()} price after 1 minute...")
        time.sleep(60)
        price = get_coin_price(coin)
        print(f"{coin.upper()} Price after 1 minute: {price}")

        # create a list from the means
        data = {
            'Mean Bids Price': df_bids['price'].mean(),
            'Mean Bids Size': df_bids['size'].mean(),
            'Mean Asks Price': df_asks['price'].mean(),
            'Mean Asks Size': df_asks['size'].mean(),
            'Price After 1min': price
        }
        df_save = pd.DataFrame(data, index=[0])
        # append if exists
        try:
            df_existing = pd.read_csv(f'{coin}_order_book_summary.csv')
            df_save = pd.concat([df_existing, df_save], ignore_index=True)
        except FileNotFoundError:
            pass
        df_save.to_csv(f'{coin}_order_book_summary.csv', index=False)






def depth_chart_live(coin='btc'):
    # Coinbase API URL for order book
    url = f"https://api.exchange.coinbase.com/products/{coin.upper()}-USD/book"

    # Parameters: level=1 for best bid and ask only
    params = {"level": 1}

    # Send GET request
    response = requests.get(url, params=params)

    if response.status_code == 200:
        order_book = response.json()

        best_bid = float(order_book['bids'][0][0])
        best_ask = float(order_book['asks'][0][0])

        # Fetch last completed trade price from ticker
        ticker_url = f"https://api.exchange.coinbase.com/products/{coin.upper()}-USD/ticker"
        ticker_response = requests.get(ticker_url)
        ticker_response.raise_for_status()
        last_price = float(ticker_response.json()['price'])

        return [best_bid, best_ask, last_price]





if __name__ == "__main__":
    coin_choice = input("Enter the coin you want to fetch data for (Default: btc, Other options: eth, shib, etc.): ").strip().lower()
    while True:
        depth_chart(coin_choice)
