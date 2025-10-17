#  Football Data Project — ETL & Streamlit Dashboard
This project was made to show my ability to build a complete data pipeline in Python. It extracts football data from the Football API, cleans it, loads it into a local SQLite database, and displays it with an interactive Streamlit dashboard.

## Setup
```bash
python -m venv .venv
. .venv/Scripts/activate
pip install -r requirements.txt
cp .env.example .env 
```

Edit the .env file and add your Football API key from API-FOOTBALL:

```bash
FOOTBALL_API_KEY=your_api_key_here
```
    
## Run the Project

Run the ETL pipeline

```bash
python main.py
```

## The script will ask for:

- a League ID
- a Team ID
- a Season (example: 2023)

Make sure the three values are coherent (the team must belong to the selected league), otherwise the extraction and cleaning will fail.

## Run the Streamlit dashboard

```bash
streamlit run streamlit_app.py
```
Then open your browser at http://localhost:8501


## Tech Stack

- Python 3.10+
- SQLite
- Streamlit
- Pandas & Altair
- python-dotenv

## Goal

A personal learning project to show my skills in:

Working with APIs and JSON data
Cleaning and storing data in a database
Building a modular ETL process
Creating a simple web dashboard for visualization