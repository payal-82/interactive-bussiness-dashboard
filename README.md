# Interactive Business Dashboard 📊

An interactive business dashboard built with Streamlit, Pandas, and Plotly to analyze dataset metrics including revenue, demand, and ratings across various product categories and regions.

## Features

* **Interactive Filters**: Filter data by date ranges, product categories, regions, and ratings.
* **Key Performance Indicators (KPIs)**: View top-level metrics like Total Records, Total Revenue, Average Rating, and Total Categories.
* **Data Visualizations**: 
  * 📈 Demand Trends & Comparisons
  * 🌍 Regional Distributions
  * 🧩 Correlation Heatmaps
  * 🥧 Proportions & Revenue Share by Top Categories
* **Data Info**: Easily explore the underlying dataset's columns and their data types.
* **Data Export**: Download the filtered dataset directly from the sidebar as a CSV.

## Setup & Installation

1. Make sure you have Python installed.
2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

## Directory Structure

* `app.py`: The main Streamlit dashboard application script.
* `DATASET/Train.csv`: The primary dataset used for the dashboard analysis.
* `requirements.txt`: Python package dependencies.
