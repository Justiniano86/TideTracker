from flask import Flask, render_template
import psycopg2

app = Flask(__name__)

conn = psycopg2.connect(
    dbname="tidetracker",
    user="postgres",
    host="localhost"
)

@app.route("/")
def home():
    cur = conn.cursor()

    cur.execute("SELECT * FROM tides;")

    tides = cur.fetchall()

    cur.close()

    return render_template("index.html", tides=tides)

if __name__ == "__main__":
    app.run(debug=True)
    