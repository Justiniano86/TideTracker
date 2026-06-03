from flask import Flask, render_template, request, redirect
import psycopg2

app = Flask(__name__)

conn = psycopg2.connect(
    dbname="tidetracker",
    user="postgres",
    host="localhost"
)

@app.route("/")                                     #endpoint 1: viser tidevand i webapp
def home():
    cur = conn.cursor()

    cur.execute("SELECT * FROM tides;")

    tides = cur.fetchall()

    cur.close()

    return render_template("index.html", tides=tides)

@app.route("/add", methods=["POST"])                #endpoint 2: henter data
def add_tide():
    location = request.form["location"]
    tide_height = request.form["tide_height"]

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO tides (location, tide_height, measurement_time)
        VALUES (%s, %s, NOW())
        """,
        (location, tide_height)
    )

    conn.commit()

    cur.close()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
