Student:        Josephine Justiniano
KU-id:          pwd201
Github link:    https://github.com/Justiniano86/TideTracker


TideTracker is a small Flask-based web application that displays tide predictions for Danish harbors
using real tidal data from the Danish Meteorological Institute (DMI).

The application parses structured tide tables, stores the predictions in a PostgreSQL database, and 
dynamically displays the current tide situation, including:

- current tide prediction
- rising or falling tide status
- time until the next tide
- live temperature data from Open-Meteo

The system currently supports multiple (two) harbors through dynamic database queries and a harbor 
selection interface.


PROJECT REQUIREMENTS
--------------------------------
[*] uses git
[*] has ER-diagram (see tidetracker_presentation.pdf)
[*] ER-diagram is faithful to the datamodel
[*] has compilation/execution instructions (below)
[*] uses an SQL-database
[*] has regex
[*] app runs and works
[*] AI-declaration


CREATE AND ACTIVATE A VIRTUAL ENVIRONMENT
(optional but recommended)
------------------------------------------

    python -m venv venv


ACTIVATE THE ENVIRONMENT
------------------------------------------
Mac/Linux:

    source venv/bin/activate

Windows:

    venv\Scripts\activate


INSTALL DEPENDENCIES
--------------------------------
Run:

    pip install -r requirements.txt



CREATE DATABASE
--------------------------------
Open PostgreSQL and create the database:

    CREATE DATABASE tidetracker;


CONNECT TO THE DATABASE
-------------------------------

    psql tidetracker


CREATE THE tides TABLE
-------------------------------

CREATE TABLE tides (
    id SERIAL PRIMARY KEY,
    location TEXT,
    water_level_cm REAL,
    tide_time TIMESTAMP,
    UNIQUE(location, tide_time)
);


RUN TIDETRACKER
-------------------------------

Run the Flask application:

    python app.py


OPEN APP IN BROWSER
-------------------------------

    http://127.0.0.1:5000


INTERACTION INSTRUCTIONS
Select a harbor from the dropdown menu to display tide predictions for that location.

The app displays:
- current tide prediction
- whether the tide is rising or falling
- time until the next tide event
- current live temperature in Copenhagen

Tide data is automatically parsed and inserted into the database during startup.
