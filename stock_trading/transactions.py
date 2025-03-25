from stock_trading.live_trading import get_stock_price
from datetime import datetime
from pymongo.mongo_client import MongoClient #pip install pymongo
from pymongo.server_api import ServerApi
from bson.objectid import ObjectId
import os
from flask import session, render_template
from dotenv import load_dotenv 
import requests
load_dotenv()

uri = os.getenv("MONGO_URI")
t_uri = os.getenv("TIINGO_API")
client = MongoClient(uri, server_api=ServerApi('1'))

def buy_stock(ticker, quantity):
    ticker = ticker.upper()
    price = get_stock_price(ticker)  
    total_cost = price * quantity
    
    email = session['email']
    
    db = client["Capstone-DB"]
    users_collection = db["my_collection"]
    user = users_collection.find_one({"email": email})
    
    user_id = str(user["_id"])  
    user_id_object = ObjectId(user_id)

    user = users_collection.find_one({"_id": user_id_object})

    if not user:
        return {"error": "User not found"}

    if user["cash"] < total_cost:
        print(f"Insufficient funds: User has ${user['cash']}, needs ${total_cost}")
        return {"error": "Insufficient funds"}

    users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {
            "$push": {
                "purchases": {
                    "ticker": ticker,
                    "quantity": quantity,
                    "price_bought": price,
                    "live_price": price,
                    "date": datetime.utcnow()
                }
            },
            "$inc": {"cash": -total_cost,
            "p_total": total_cost}
        }
    )

    # print(f"Bought {quantity} shares of {ticker} at ${price:.2f}. New cash balance: {user['cash'] - total_cost}")
    return {"success": f"Bought {quantity} shares of {ticker} at ${price:.2f} each."}


def reset():
    email = session['email']
    
    db = client["Capstone-DB"]
    users_collection = db["my_collection"]
    user = users_collection.find_one({"email": email})
    
    user_id = str(user["_id"])  
    user_id_object = ObjectId(user_id)

    user = users_collection.find_one({"_id": user_id_object})

    if not user:
        return {"error": "User not found"}
    
    users_collection.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"cash": 10000, "p_total": 0, "purchases": []}}
    )
    
    return render_template("mode_select.html")



def update_live_stock_price():
    
    db = client["Capstone-DB"]
    users_collection = db["my_collection"]

    BASE_URL = "https://api.tiingo.com/iex/"
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Token {t_uri}"
    }
    users = users_collection.find({}, {"purchases": 1})

    # Collect unique tickers from all purchases
    tickers = set()
    for user in users:
        for purchase in user.get("purchases", []):
            tickers.add(purchase["ticker"])

    if not tickers:
        # print("No tickers to update.")
        return

    tickers = list(tickers)
    batch_size = 100  
    for i in range(0, len(tickers), batch_size):
        batch = tickers[i:i+batch_size]
        tickers_str = ",".join(batch)
        url = f"{BASE_URL}?tickers={tickers_str}&token={t_uri}"
        
        response = requests.get(url, headers=headers)

        if response.status_code != 200:
            # print(f"Error: {response.status_code}, {response.text}")
            return
        
        try:
            data = response.json()
            price_map = {stock["ticker"]: stock["tngoLast"] for stock in data if "tngoLast" in stock}

            # Update live_price in MongoDB
            for user in users_collection.find({}, {"purchases": 1}):
                updated_purchases = []
                for purchase in user.get("purchases", []):
                    ticker = purchase["ticker"]
                    if ticker in price_map:
                        purchase["live_price"] = price_map[ticker]
                    updated_purchases.append(purchase)
                
                # Update user's purchases in the database
                users_collection.update_one(
                    {"_id": user["_id"]},
                    {"$set": {"purchases": updated_purchases}}
                )
            # print(f"Updated live prices for batch: {batch}")
        
        except requests.exceptions.JSONDecodeError:
            print("Invalid JSON response.")

