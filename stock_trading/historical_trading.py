from flask import request, send_file, render_template
import matplotlib.pyplot as plt
import io
import datetime
import requests
import os
import base64

API_KEY = os.getenv("POLYGON_KEY")

def stock_viewer_historical():
    ticker = request.args.get("ticker", "").upper()
    if not ticker:
        return render_template("portfolio_historical.html", error="Please provide a valid stock ticker.")

    try:
        price = get_stock_price_historical(ticker)
        return render_template("portfolio_historical.html", ticker=ticker, stock_price=price)
    except Exception as e:
        return render_template("portfolio_historical.html", error=f"Error fetching stock data: {str(e)}")


def stock_chart_historical():
    ticker = request.args.get("ticker", "").upper()
    if not ticker:
        return "Please provide a stock ticker."

    try:
        start_date = "2024-01-01"  # Fixed start date (Jan 1, 2024)
        end_date = (datetime.datetime.strptime(start_date, "%Y-%m-%d") + datetime.timedelta(days=30)).strftime(
            "%Y-%m-%d")
        BASE_URL = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/1/day/{start_date}/{end_date}?adjusted=true&apiKey={API_KEY}"
        response = requests.get(BASE_URL)
        data = response.json()

        if "results" not in data or not data["results"]:
            return f"Error: No data available for '{ticker}'."

        results = data["results"]
        prices = [item["c"] for item in results]
        days = list(range(1, len(prices) + 1))

        plt.style.use("seaborn-darkgrid")
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.plot(days, prices, marker='o', linestyle='-', color='#4A90E2', linewidth=2, label=ticker)

        plt.xlabel("Days")
        plt.ylabel("Closing Price (USD)")
        plt.title(f"{ticker} Stock Price Last 30 days")
        plt.grid()

        img = io.BytesIO()
        plt.savefig(img, format="png", bbox_inches="tight")
        img.seek(0)
        plt.close()
        
        # return send_file(img, mimetype="image/png")
        
        # Encode to base64
        encoded_img = base64.b64encode(img.read()).decode("utf-8")
        return encoded_img

    except Exception as e:
        return f"Error fetching stock data: {str(e)}"


def get_stock_price_historical(ticker):
    start_date = "2024-01-01"
    end_date = (datetime.datetime.strptime(start_date, "%Y-%m-%d") + datetime.timedelta(days=30)).strftime("%Y-%m-%d")

    BASE_URL = f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/1/day/{start_date}/{end_date}?adjusted=true&apiKey={API_KEY}"
    response = requests.get(BASE_URL)
    data = response.json()

    if "results" not in data or not data["results"]:
        return None
    results = data["results"]
    current_price = results[-1]["c"] if results else None
    return current_price
