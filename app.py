from flask import Flask, render_template
from stock_trading.live_trading import stock_viewer, stock_chart
from user_management.auth import user_sign_up


# Sets template folder to working directory
# Thats where it looks for index.html
app = Flask(__name__)

app.add_url_rule('/stock_viewer', 'stock_viewer', stock_viewer, methods=["GET"])
app.add_url_rule('/stock_chart', 'stock_chart', stock_chart)

app.add_url_rule('/user_sign_up', 'user_sign_up', user_sign_up, methods=["GET"])

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/register')  
def register():
    return render_template('register.html')

@app.route('/portfolio_live')
def portfolio_live():
    return render_template('portfolio_live.html')

@app.route('/mode_select')
def mode_select():
    return render_template('mode_select.html')

if __name__ == "__main__":
    app.run(debug=False)