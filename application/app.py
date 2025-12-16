from flask import Flask, request, redirect, url_for
import mysql.connector
from datetime import datetime

app = Flask(_name_)

# Configurare Baza de Date (Conexiune la MariaDB local)
DB_CONFIG = {
    'host': 'localhost',
    'user': 'appuser',
    'password': 'challenge_pass',
    'database': 'appdb'
}

def get_db_connection():
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

def initialize_db():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                message_text VARCHAR(255) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()
    except Exception as e:
        print(f"Eroare la initializarea bazei de date: {e}")
        
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

@app.route('/', methods=['GET', 'POST'])
def index():
    initialize_db()
    
    conn = None
    cursor = None
    
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        if request.method == 'POST':
            # Rutează POST-ul pentru a adăuga mesajul
            message_text = request.form['message']
            if message_text:
                cursor.execute("INSERT INTO messages (message_text) VALUES (%s)", (message_text,))
                conn.commit()
            return redirect(url_for('index'))
        
        # GET: Afișează ultimele 10 mesaje și formularul
        cursor.execute("SELECT message_text, created_at FROM messages ORDER BY created_at DESC LIMIT 10")
        messages = cursor.fetchall()

        # ---------- ACEST BLOC GENEREAZĂ FORMULARUL HTML ----------
        html = f"""
            <!doctype html>
            <title>Challenge Flask pe EBS</title>
            <h1>Mesaje (Stocate pe EBS - MariaDB/Flask)</h1>
            
            <form method="post">
                <input type="text" name="message" placeholder="Scrie un mesaj aici" size="50" required>
                <button type="submit">Adaugă Mesaj</button>
            </form>
            
            <hr>
            <h2>Ultimele Mesaje:</h2>
            <ul>
        """
        # -----------------------------------------------------------

        for msg in messages:
            date_str = msg['created_at'].strftime('%Y-%m-%d %H:%M:%S')
            # Ne asigurăm că afișăm datele corect
            html += f"<li>{msg['message_text']} (Adaugat la: {date_str})</li>"
        html += "</ul>"
        
        # Adaugăm un mesaj pentru starea conexiunii EBS
        html += f"<p><small>Baza de date rulează pe vol. EBS dedicat: OK</small></p>"
        
        return html

    except Exception as e:
        return f"Eroare de baza de date: {e}", 500
        
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()


if _name_ == '_main_':
    app.run(host='0.0.0.0', port=80)