from flask import Flask, render_template, request, redirect
import sqlite3
import qrcode
import os

app = Flask(__name__)

DB = "database.db"

# Create database if not exists
def init_db():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS qr_codes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT,
        qr_image TEXT
    )
    ''')

    conn.commit()
    conn.close()

init_db()

# Home page
@app.route('/')
def index():
    return render_template('index.html')


# Generate QR
@app.route('/generate', methods=['POST'])
def generate():

    url = request.form['url']

    filename = url.replace("https://","").replace("http://","").replace("/","") + ".png"
    filepath = "static/qr_codes/" + filename

    img = qrcode.make(url)
    img.save(filepath)

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("INSERT INTO qr_codes (url, qr_image) VALUES (?,?)",(url,filepath))

    conn.commit()
    conn.close()

    return redirect('/view')


# View stored QR
@app.route('/view')
def view():

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM qr_codes")
    data = cursor.fetchall()

    conn.close()

    return render_template("view.html", data=data)


# Delete QR
@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect(DB)
    cursor = conn.cursor()

    cursor.execute("DELETE FROM qr_codes WHERE id=?",(id,))

    conn.commit()
    conn.close()

    return redirect('/view')


if __name__ == "__main__":
    app.run(debug=True)