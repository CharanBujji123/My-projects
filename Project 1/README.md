# Data Analysis Dashboard

This project is a Python-based system that cleans messy datasets, analyzes trends, and presents insights via an interactive dashboard using Streamlit.

## Features
- **Data Generation:** Generates a sample messy dataset.
- **Data Cleaning:** Cleans missing values, handles duplicates, standardizes date formats and categories.
- **EDA (Exploratory Data Analysis):** A Jupyter notebook containing descriptive statistics and visualizations.
- **Interactive Dashboard:** Built with Streamlit and Plotly to explore the cleaned data through filters and interactive charts.

## Setup Instructions

### 1. Requirements
- Python 3.9+
- `pip`

### 2. Installation
Create a virtual environment and install the required dependencies:
```bash
python -m venv venv
# On Windows
.\venv\Scripts\activate
# On MacOS/Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Usage

#### Generate Data
To generate the initial messy dataset in `data/raw/`:
```bash
python generate_data.py
```

#### Clean Data
Run the data cleaner to process the raw data and save it to `data/processed/`:
```bash
python src/cleaner.py
```

#### Run Dashboard
Start the Streamlit dashboard:
```bash
streamlit run app/main.py
```
This will open the dashboard in your default web browser where you can interact with the charts, filter the dataset, and download the filtered results as a CSV.

#### Exploratory Data Analysis
To view the EDA notebook:
```bash
jupyter notebook notebooks/EDA.ipynb
```
