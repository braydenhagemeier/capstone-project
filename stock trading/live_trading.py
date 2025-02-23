from flask import Flask, request, render_template, Response
import finnhub #pip install finnhub-python
import os
from dotenv import load_dotenv #pip install python-dotenv
load_dotenv()
finnhub_client = finnhub.Client(api_key=os.getenv("FINNHUB_KEY"))


quote1 = finnhub_client.quote("AAPL")
print(quote1)
