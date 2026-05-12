from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from sklearn import metrics
from werkzeug.security import generate_password_hash, check_password_hash
import json, os, pandas as pd
from models.transaction import Transaction
from services.data_processor import DataProcessor

app = Flask(__name__)
app.secret_key = "veritrust_secure_2026"
processor = DataProcessor()
USERS_FILE = 'users.json'
CURRENCY_SYMBOLS = {'USD': '$', 'INR': '₹', 'EUR': '€'}

def load_users():
    if not os.path.exists(USERS_FILE): return {}
    with open(USERS_FILE, 'r') as f: return json.load(f)

def save_user(username, pw_hash):
    users = load_users()
    users[username] = pw_hash
    with open(USERS_FILE, 'w') as f: json.dump(users, f)

@app.route('/')
def index():
    # This is your new public landing page
    return render_template('index.html')

@app.route('/login')
def login():
    # This is now the dedicated login page
    return render_template('login.html')
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user = request.form.get('username')
        save_user(user, generate_password_hash(request.form.get('password')))
        return redirect(url_for('login', message="Success!"))
    return render_template('register.html')

@app.route('/authenticate', methods=['POST'])
def authenticate():
    user = request.form.get('username')
    users = load_users()
    if user in users and check_password_hash(users[user], request.form.get('password')):
        processor.reset()
        session.update({'logged_in': True, 'username': user, 'amount_limit': 10000, 'z_limit': 3})
        return redirect(url_for('dashboard'))
    return render_template('login.html', error="Invalid credentials")

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not session.get('logged_in'): return redirect(url_for('login'))
    page = request.args.get('page', 'overview')
    
    if request.method == 'POST':
        if 'currency' in request.form: session['currency'] = request.form.get('currency')
        if 'file' in request.files:
            file = request.files['file']
            if file.filename.endswith('.csv'): processor.load_from_dataframe(pd.read_csv(file))
            
    symbol = CURRENCY_SYMBOLS.get(session.get('currency', 'USD'), '$')
    metrics = processor.get_metrics()
    audit = open('fraud_alerts.log').readlines()[-20:] if os.path.exists('fraud_alerts.log') else []
    
    # Prep Scatter Data
    scatter_points = []
    if not metrics.get('is_empty'):
        for _, row in processor.df.tail(100).iterrows():
            scatter_points.append({'x': row['amount'], 'y': float(row['z_score']), 'is_fraud': bool(row['is_fraud'])})

    # Inside your dashboard() function in app.py
    trend_data = [120, 190, 150, 220, 180, 250, 210]  # Mock volume for the week

    return render_template('dashboard.html', 
                           metrics=metrics, 
                           page=page, 
                           curr=symbol, 
                           curr_code=session.get('currency', 'USD'), 
                           username=session['username'], 
                           audit_logs=audit, 
                           scatter_points=scatter_points,
                           trend_data=trend_data)

@app.route('/load_demo', methods=['POST'])
def load_demo():
    processor.load_demo_data()
    return redirect(url_for('dashboard'))

@app.route('/update_settings', methods=['POST'])
def update_settings():
    session['amount_limit'] = float(request.form.get('amount_limit', 10000))
    session['z_limit'] = float(request.form.get('z_limit', 3))
    processor._analyze(amount_limit=session['amount_limit'], z_limit=session['z_limit'])
    return redirect(url_for('dashboard', page='config'))

@app.route('/export_report')
def export_report():
    if processor.df.empty: return "No data", 400
    return processor.df[processor.df['is_fraud']].to_csv(index=False), 200, {
        'Content-Type': 'text/csv', 'Content-Disposition': 'attachment; filename=fraud_report.csv'}

@app.route('/api/check', methods=['POST'])
def check():
    data = request.json
    tx = Transaction(tx_id='MANUAL', account_id='000', amount=float(data['amount']))
    return jsonify(processor.check_live_transaction(tx, session['amount_limit'], session['z_limit']))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)