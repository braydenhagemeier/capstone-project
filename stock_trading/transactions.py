from stock_trading.live_trading import get_stock_price
from datetime import datetime
from pymongo.mongo_client import MongoClient #pip install pymongo
from pymongo.server_api import ServerApi
from bson.objectid import ObjectId
import os
from flask import session, render_template
from dotenv import load_dotenv 
load_dotenv()

uri = os.getenv("MONGO_URI")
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

    # if "cash" not in user:
    #     print("Error: 'cash' field missing in user document")
    #     return {"error": "User data is incomplete."}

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
                    "price": price,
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

