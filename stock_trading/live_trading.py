import datetime
from flask import Flask, request, render_template, send_file
#import finnhub pip install finnhub-python
import os
from dotenv import load_dotenv #pip install python-dotenv
import matplotlib
matplotlib.use('Agg') #So tkinter doesnt try opening up the plot in a tkinter window
import matplotlib.pyplot as plt
import io
import requests

load_dotenv()
#finnhub_client = finnhub.Client(api_key=os.getenv("FINNHUB_KEY"))
API_KEY = os.getenv("POLYGON_KEY")

def stock_viewer():
    ticker = request.args.get("ticker", "").upper()
    return render_template("portfolio_live.html", ticker=ticker)

def stock_chart():
    ticker = request.args.get("ticker", "").upper()
    if not ticker:
        return "Please provide a stock ticker."

    try:
        today = datetime.date.today()
        last_week = today - datetime.timedelta(days=7)
        formatted_start_date = last_week.strftime("%Y-%m-%d")
        formatted_end_date = today.strftime("%Y-%m-%d")

        BASE_URL = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/1/day/{formatted_start_date}/{formatted_end_date}?adjusted=true&apiKey={API_KEY}"
        response = requests.get(BASE_URL)
        data = response.json()

        # Check if API call was successful
        if "results" not in data or not data["results"]:
            return f"Error: '{ticker}' is not a valid stock ticker or no data is available."

        results = data["results"]
        dates = [datetime.datetime.fromtimestamp(item["t"] / 1000).strftime('%Y-%m-%d') for item in results]
        prices = [item["c"] for item in results]

        if not dates or not prices:
            return f"Error: No historical data available for '{ticker}'."

        plt.figure(figsize=(8, 4))
        plt.plot(dates, prices, marker='o', linestyle='-', color='blue', label=ticker)
        plt.xticks(rotation=45, fontsize=8)
        plt.xlabel("Date")
        plt.ylabel("Closing Price (USD)")
        plt.title(f"{ticker} Stock Price Over the Past Week")
        plt.legend()
        plt.grid()

        img = io.BytesIO()
        plt.savefig(img, format="png", bbox_inches="tight")
        img.seek(0)
        plt.close()
        return send_file(img, mimetype="image/png")

    except Exception as e:
        return f"Error fetching stock data: {str(e)}"
