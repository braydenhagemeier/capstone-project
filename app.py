import bcrypt
from flask import Flask, render_template, request, jsonify
from stock_trading.live_trading import stock_viewer, stock_chart, get_stock_price
from stock_trading.historical_trading import stock_viewer_historical, stock_chart_historical, get_stock_price_historical
from user_management.auth import user_sign_up, user_log_in, client
from stock_trading.transactions import buy_stock, reset, update_live_stock_price, sell_stock
from flask import session
from bson import ObjectId
import threading
import time

# Sets template folder to working directory
# Thats where it looks for index.html
app = Flask(__name__)
app.secret_key = "dajsnfipsdbfpiahfosndfias" #I made this up

app.add_url_rule('/stock_viewer', 'stock_viewer', stock_viewer, methods=["GET"])
app.add_url_rule('/stock_chart', 'stock_chart', stock_chart)
app.add_url_rule('/stock_viewer_historical', 'stock_viewer_historical', stock_viewer_historical, methods=["GET"])
app.add_url_rule('/stock_chart_historical', 'stock_chart_historical', stock_chart_historical)
app.add_url_rule('/user_sign_up', 'user_sign_up', user_sign_up, methods=["POST"])
app.add_url_rule('/user_log_in', 'user_log_in', user_log_in, methods=["POST"])
app.add_url_rule('/reset', 'reset', reset)


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/portfolio_live')
def portfolio_live():
    email = session.get('email')
    if not email:
        return render_template('index.html', error_message="Please log in first.")

    db = client["Capstone-DB"]
    users_collection = db["my_collection"]
    user = users_collection.find_one({"email": email})
    if not user:
        return render_template('index.html', error_message="User not found.")

    purchases = user.get("purchases", [])
    cash = round(user.get("cash", 0), 2)
    total_invested = round(user.get("p_total", 0), 2)
    # total_value = round(cash + total_invested, 2)
    current_portfolio_value = 0
    for stock in purchases:
        current_portfolio_value += stock["live_price"] * stock["quantity"]
    percent_change = 0
    if total_invested > 0:
        percent_change = round(((current_portfolio_value - total_invested) / total_invested) * 100, 2)
        
    total_value = round(current_portfolio_value + cash, 2)

    return render_template('portfolio_live.html', purchases=purchases, cash=cash, total_invested=total_invested, total_value=total_value, percent_change=percent_change)

@app.route('/portfolio_historical')
def portfolio_historical():
    purchases = 0
    cash = 0
    total_invested = 0
    total_value = 0
    percent_change = 0
    return render_template('portfolio_historical.html', purchases=purchases, cash=cash, total_invested=total_invested, total_value=total_value, percent_change=percent_change)

@app.route('/mode_select')
def mode_select():
    return render_template('mode_select.html')

@app.route('/stock_search')
def stock_search():
    ticker = request.args.get('ticker', "").upper()
    price = get_stock_price(ticker) if ticker else None
    stock_chart_base64 = stock_chart(ticker) if ticker else None
    
    return render_template('stock_search.html', ticker=ticker, stock_price=price, stock_chart_base64=stock_chart_base64)

@app.route('/stock_search_h')
def stock_search_h():
    ticker = request.args.get('ticker', "").upper()
    price = get_stock_price_historical(ticker) if ticker else None
    stock_chart_base64 = stock_chart_historical() if ticker else None
        
    return render_template('stock_search_h.html', ticker=ticker, stock_price=price, stock_chart_base64=stock_chart_base64)

@app.route('/buy_stock', methods=['POST'])
def buy_stock_route():
    ticker = request.form.get('ticker', "").upper()
    quantity = request.form.get('quantity', type=int)
    result = buy_stock(ticker, quantity) 

    return render_template('stock_search.html', ticker=ticker, message=result.get("success", result.get("error")), purchase_success=True)

@app.route('/sell_stock', methods=['POST'])
def sell_stock_route():
    data = request.get_json()
    ticker = data.get('ticker', "").upper()
    quantity = data.get('quantity')
    result = sell_stock(ticker, quantity)
    return jsonify(result)

def run_price_updater():
    while True:
        # print(f"Fetching stock prices at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        update_live_stock_price()
        time.sleep(600)  # Sleep for 10 minutes (600 seconds)
        # time.sleep(300)

# Start the background thread
threading.Thread(target=run_price_updater, daemon=True).start()

if __name__ == "__main__":
    app.run(debug=False)
