from flask import Flask, render_template, request, redirect
import psycopg2
import re
import requests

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

    pattern = r"^[A-Za-zÆØÅæøå\s]{2,50}$"           #regex for location

    if not re.match(pattern, location):
        return "Invalid location"
    
    height_pattern = r"^\d+(\.\d+)?$"               #regex for vandstand

    if not re.match(height_pattern, tide_height):
        return "Invalid tide height"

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

@app.route("/fetch")                                #endpoint 3: hent json-data
def fetch_data():

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast?latitude=55.6761&longitude=12.5683&current=temperature_2m"
    )

    data = response.json()

    return {
        "current_time": data["current"]["time"],
        "current_temperature": data["current"]["temperature_2m"]
    }

@app.route("/fetch-and-store")                      #endpoint 4: hent og gem data
def fetch_and_store():

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast?latitude=55.6761&longitude=12.5683&current=temperature_2m"
    )

    data = response.json()

    current_time = data["current"]["time"]
    current_temperature = data["current"]["temperature_2m"]

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO tides (location, tide_height, measurement_time)
        VALUES (%s, %s, %s)
        """,
        ("Copenhagen", current_temperature, current_time)           #gemmer temp på tidevands plads :/
    )

    conn.commit()

    cur.close()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
