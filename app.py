from flask import Flask, render_template, request, redirect
import psycopg2
import re
import requests
from datetime import datetime

app = Flask(__name__)

conn = psycopg2.connect(
    dbname="tidetracker",
    user="postgres",
    host="localhost"
)

@app.route("/")                                     #endpoint 1: viser tidevand i webapp
def home():
    cur = conn.cursor()

    cur.execute("SELECT * FROM tides;")             #ingen data pt fordi gammelt table slettet
    tides = cur.fetchall()

    cur.execute("SELECT * FROM temperatures;")      
    temperatures = cur.fetchall()

    cur.close()

    return render_template(
        "index.html", 
        tides=tides,                                #viser vandstand
        temperatures=temperatures                   #viser temperatur
    )

@app.route("/add", methods=["POST"])                #endpoint 2: henter data
def add_tide():
    location = request.form["location"]
    water_level = request.form["water_level"]

    pattern = r"^[A-Za-zÆØÅæøå\s]{2,50}$"           #regex for location

    if not re.match(pattern, location):
        return "Invalid location"
    
    level_pattern = r"^-?\d+(\.\d+)?$"               #regex for vandstand

    if not re.match(level_pattern, water_level):
        return "Invalid tide height"

    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO tides (location, water_level_cm, tide_time)
        VALUES (%s, %s, NOW())
        """,
        (location, water_level)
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
        INSERT INTO temperatures (location, temperature, measurement_time)
        VALUES (%s, %s, %s)
        """,
        ("Copenhagen", current_temperature, current_time)           #gemmer nu temp i eget table :/
    )

    conn.commit()

    cur.close()

    return redirect("/")

@app.route("/parse-and-store")                      #endpoint 5: parse og gem
def parse_and_store():

    raw_data = """                                  
    202601010132	-10.1
    202601010736	6.7
    202601011335	-11.1
    202601012015	13.1
    202601020211	-9.6
    202601020806	6.9
    202601021419	-11.4
    """

    lines = raw_data.strip().split("\n")            #de første par linjer i dmi data

    pattern = r"(\d{12})\s+(-?\d+\.\d+)"

    cur = conn.cursor()

    for line in lines:
        line = line.strip()
        match = re.match(pattern, line)

        if match:

            timestamp_str = match.group(1)
            water_level = float(match.group(2))

            tide_time = datetime.strptime(
                timestamp_str,
                "%Y%m%d%H%M"
            )

            cur.execute(
                """
                INSERT INTO tides
                (location, water_level_cm, tide_time)
                VALUES (%s, %s, %s)
                """,
                ("Copenhagen Harbor", water_level, tide_time)
            )

    conn.commit()

    cur.close()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
