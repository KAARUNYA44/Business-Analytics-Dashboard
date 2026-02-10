# Integrated Business Analytics System

This project is a complete implementation of a Business Analytics System using a Superstore dataset.
It includes data cleaning, customer segmentation using K-Means clustering, sales forecasting using Linear Regression, and an interactive Streamlit dashboard.

## Project Structure

- `requirements.txt`: List of dependencies.
- `data_analysis.py`: Script to load, clean, and prepare data. (Synthesizes Profit/Quantity if missing).
- `model.py`: Script to run Machine Learning models (K-Means & Regression) and save results.
- `app.py`: Streamlit application for the interactive dashboard.
- `superstore.csv`: Raw dataset (renamed from train.csv).
- `cleaned_superstore.csv`: Processed dataset.
- `customer_segments.csv`: Output of clustering.
- `sales_forecast.csv`: Output of forecasting.

## Setup Instructions

1.  **Install Dependencies**
    Open a terminal in this folder and run:
    ```bash
    pip install -r requirements.txt
    ```
    OR manually:
    ```bash
    pip install pandas numpy matplotlib seaborn scikit-learn streamlit
    ```

2.  **Prepare Data**
    Run the data analysis script to clean the data:
    ```bash
    python data_analysis.py
    ```
    *Note: If your dataset lacks Profit or Quantity columns, this script generates them for demonstration.*

3.  **Run Models**
    Generate customer segments and sales forecasts:
    ```bash
    python model.py
    ```

4.  **Launch Dashboard**
    Start the interactive dashboard:
    ```bash
    streamlit run app.py
    ```

## Features

- **Overview**: KPIs (Total Sales, Profit, Orders) and Sales by Category.
- **Sales Analytics**: Monthly sales trends and sales by region.
- **Customer Segmentation**: Clusters customers based on spending and profitability.
- **Forecasting**: Predicts sales for the next 6 months.
