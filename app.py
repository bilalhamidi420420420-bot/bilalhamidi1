
from flask import Flask, request, jsonify, g, render_template, redirect, url_for
import os, sqlite3, uuid, time
from auth import create_token, verify_token, hash_password, verify_password
from data_fetcher import fetch_klines_okx
from indicators import compute_indicators
from strategies import vote_signal

DB = os.path.join(os.path.dirname(__file__), "hb.db")

def get_db():
    db = getattr(g, "_db", None)
    if db is None:
        db = g._db = sqlite3.connect(DB, check_same_thread=False)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    sql = open(os.path.join(os.path.dirname(__file__),"schema.sql")).read()
    db.executescript(sql)
    db.commit()

app = Flask(__name__, template_folder="templates", static_folder="static")

@app.before_first_request
def setup():
    if not os.path.exists(DB):
        init_db()

@app.teardown_appcontext
def close_db(exc):
    db = getattr(g, "_db", None)
    if db: db.close()

@app.route('/')
def home():
    return jsonify({'service':'HB Trading Signal API','status':'ok'})

@app.route('/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    email = data.get('email'); password = data.get('password')
    if not email or not password:
        return jsonify({'error':'email/password required'}),400
    db = get_db()
    exists = db.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
    if exists:
        return jsonify({'error':'user_exists'}),400
    pw = hash_password(password)
    token = str(uuid.uuid4())
    db.execute("INSERT INTO users (email,password,token,subscription,license_key,created_at) VALUES (?,?,?,?,?,?)",
               (email,pw,token,'free','',int(time.time())))
    db.commit()
    return jsonify({'status':'ok','token': token})

@app.route('/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email'); password = data.get('password')
    if not email or not password:
        return jsonify({'error':'email/password required'}),400
    db = get_db()
    row = db.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
    if not row or not verify_password(password, row['password']):
        return jsonify({'error':'invalid_credentials'}),401
    token = create_token({'sub': row['email']}, minutes=60)
    return jsonify({'status':'ok','token': token, 'subscription': row['subscription'], 'license_key': row['license_key']})

@app.route('/analyze', methods=['GET','POST'])
def analyze():
    auth = request.headers.get('Authorization','')
    token = None
    if auth.startswith('Bearer '): token = auth.split(' ',1)[1]
    if not token or not verify_token(token):
        return jsonify({'error':'unauthorized'}),401
    params = request.args if request.method=='GET' else request.get_json() or {}
    symbol = params.get('symbol','BTC-USDT-SWAP')
    timeframe = params.get('timeframe','15m')
    limit = int(params.get('limit',200))
    try:
        df = fetch_klines_okx(symbol=symbol, interval=timeframe, limit=limit)
    except Exception as e:
        return jsonify({'error':'fetch_failed','detail':str(e)}),502
    ind = compute_indicators(df)
    vote = vote_signal(ind)
    return jsonify({'symbol':symbol,'timeframe':timeframe,'indicators':ind,'vote':vote})

@app.route('/admin')
def admin_index():
    db = get_db()
    users = db.execute("SELECT id,email,subscription,license_key,created_at FROM users").fetchall()
    return render_template('admin.html', users=users)

@app.route('/admin/generate_license', methods=['POST'])
def generate_license():
    email = request.form.get('email')
    db = get_db()
    license_key = 'LIC-' + uuid.uuid4().hex[:16].upper()
    db.execute("UPDATE users SET license_key=? WHERE email=?", (license_key, email))
    db.commit()
    return redirect(url_for('admin_index'))

if __name__ == '__main__':
    port = int(os.environ.get('PORT',8000))
    app.run(host='0.0.0.0', port=port)
