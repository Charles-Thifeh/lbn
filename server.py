from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3, os, datetime

app = Flask(__name__)
CORS(app)

DB_PATH = os.path.join(os.path.dirname(__file__), 'registrations.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS registrations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conference TEXT NOT NULL,
                name TEXT NOT NULL,
                whatsapp TEXT NOT NULL,
                email TEXT NOT NULL,
                expectation TEXT,
                submitted_at TEXT NOT NULL
            )
        ''')
        conn.commit()

@app.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    required = ['conference','name','whatsapp','email']
    for f in required:
        if not data.get(f):
            return jsonify({'success': False, 'error': f'Missing field: {f}'}), 400
    now = datetime.datetime.utcnow().isoformat()
    with get_db() as conn:
        conn.execute(
            'INSERT INTO registrations (conference, name, whatsapp, email, expectation, submitted_at) VALUES (?,?,?,?,?,?)',
            (data['conference'], data['name'], data['whatsapp'], data['email'], data.get('expectation',''), now)
        )
        conn.commit()
    return jsonify({'success': True, 'message': 'Registration saved!'})

@app.route('/api/registrations', methods=['GET'])
def get_registrations():
    conference = request.args.get('conference', '')
    with get_db() as conn:
        if conference:
            rows = conn.execute('SELECT * FROM registrations WHERE conference=? ORDER BY submitted_at DESC', (conference,)).fetchall()
        else:
            rows = conn.execute('SELECT * FROM registrations ORDER BY submitted_at DESC').fetchall()
    return jsonify([dict(r) for r in rows])

@app.route('/api/stats', methods=['GET'])
def get_stats():
    with get_db() as conn:
        total = conn.execute('SELECT COUNT(*) as c FROM registrations').fetchone()['c']
        by_conf = conn.execute('SELECT conference, COUNT(*) as c FROM registrations GROUP BY conference').fetchall()
    return jsonify({'total': total, 'by_conference': [dict(r) for r in by_conf]})

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5050, debug=False)
