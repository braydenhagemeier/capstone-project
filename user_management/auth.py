from pymongo.mongo_client import MongoClient #pip install pymongo
from pymongo.server_api import ServerApi
from dotenv import load_dotenv 
import os
from flask import request, render_template
#pip install bcrypt
import bcrypt

load_dotenv()

uri = os.getenv("MONGO_URI")
# Create a new client and connect to the server
client = MongoClient(uri, server_api=ServerApi('1'))


def user_sign_up():
    email = request.args.get("email", "")
    password = request.args.get("password", "")
    re_password = request.args.get("re-password", "")
    
    if password != re_password:
        error_message = "Passwords do not match, please try again."
        return render_template('register.html', error_message=error_message)

    # print(f"Email: {email}")
    # print(f"Password: {password}")
    # print(f"Re-Entered Password: {re_password}")

    db = client["Capstone-DB"]
    collection = db["my_collection"]
        
    existing_user = collection.find_one({"email": email})
    if existing_user:
        error_message = "Email already registered. Please log in."
        return render_template("register.html", error_message=error_message)
    
    hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())
    
    user_data = {
        "email": email,
        "password": hashed_password.decode("utf-8")  # Store as a string
    }
    collection.insert_one(user_data)


    
    # for doc in collection.find():
    #     print(doc)
    
    return render_template("mode_select.html")


def user_log_in():
    email = request.args.get("email", "")
    password = request.args.get("password", "")
    
    # print(f"Email: {email}")
    # print(f"Password: {password}")
    
    db = client["Capstone-DB"]
    collection = db["my_collection"]
    
    for doc in collection.find():
        print(doc)
        
    return render_template("mode_select.html")
