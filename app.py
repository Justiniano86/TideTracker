from flask import Flask, render_template, request, redirect
import psycopg2
import re
import requests
from datetime import datetime, timedelta

app = Flask(__name__)

conn = psycopg2.connect(
    dbname="tidetracker",
    user="postgres",
    host="localhost"
)

@app.route("/")                                     #endpoint 1: landing page
def home():
    cur = conn.cursor()

    location = request.args.get(
        "location",
        "Københavns Havn"
    )

    cur.execute(
        """
        SELECT * FROM tides
        WHERE location = %s AND tide_time >= NOW() AT TIME ZONE 'Europe/Copenhagen'
        ORDER BY tide_time ASC
        LIMIT 2;
        """,
        (location,)
    )

    upcoming_tides = cur.fetchall()                 # viser vandstand og tid til næste tidevand
    current_tide = upcoming_tides[0]
    next_tide = upcoming_tides[1]

    time_until = next_tide[3] - datetime.now()

    total_seconds = int(time_until.total_seconds())

    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60

    if next_tide[2] > current_tide[2]:
        tide_trend = "The tide is rising 🌊"
    else:
        tide_trend = "The tide is falling 🌊"

    response = requests.get(
    "https://api.open-meteo.com/v1/forecast?latitude=55.6761&longitude=12.5683&current=temperature_2m"
    )

    weather_data = response.json()

    current_temperature = weather_data["current"]["temperature_2m"]     #viser aktuel temperatur i kbh
                                                                    #henter data fra open-meteo API
    cur.close()

    return render_template(
        "index.html",
        current_tide=current_tide,
        next_tide=next_tide,
        tide_trend=tide_trend,
        hours=hours,
        minutes=minutes,
        current_temperature=current_temperature
    )

def load_tide_data():                       #helper function to parse and store tides in table
     
    tide_sources = [

        ("copenhagen_tides_2026.txt", "Københavns Havn"),
        ("SjOdde_tides_2026.txt", "Sjællands Odde")

    ]
    
    pattern = r"(\d{12})\s+(-?\d+\.\d+)"

    cur = conn.cursor()

    for filename, location in tide_sources:

        with open(filename, "r") as file:
                raw_data = file.read()

        lines = raw_data.strip().split("\n")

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
                    ON CONFLICT (location, tide_time) DO NOTHING
                    """,
                    (location, water_level, tide_time)
                )

    conn.commit()

    cur.close()
    
@app.route("/parse-and-store")                      #endpoint 5: parse og gem
def parse_and_store():

    load_tide_data()

    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)
