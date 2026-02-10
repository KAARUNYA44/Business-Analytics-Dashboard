import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from mlxtend.frequent_patterns import apriori, association_rules
import warnings

warnings.filterwarnings('ignore')

def run_clustering_superstore():
    print("Running Customer Segmentation (Superstore)...")
    try:
        df = pd.read_csv("cleaned_superstore.csv")
        df['Order Date'] = pd.to_datetime(df['Order Date'])
        max_date = df['Order Date'].max()
        
        rfm = df.groupby("Customer ID").agg({
            "Order Date": lambda x: (max_date - x.max()).days,
            "Order ID": "nunique",
            "Sales": "sum",
            "Profit": "sum"
        }).reset_index()
        
        rfm.rename(columns={
            "Order Date": "Recency", 
            "Order ID": "Frequency", 
            "Sales": "Monetary"
        }, inplace=True)
        
        scaler = StandardScaler()
        scaled_data = scaler.fit_transform(rfm[["Recency", "Frequency", "Monetary", "Profit"]])
        
        kmeans = KMeans(n_clusters=4, random_state=42)
        rfm["Cluster"] = kmeans.fit_predict(scaled_data)
        
        rfm.to_csv("superstore_clusters.csv", index=False)
        print("Superstore Clustering complete.")
    except Exception as e:
        print(f"Error in Superstore Clustering: {e}")

def run_forecasting_superstore():
    print("Running Sales Forecasting (Superstore - Holt-Winters)...")
    try:
        df = pd.read_csv("cleaned_superstore.csv")
        df['Order Date'] = pd.to_datetime(df['Order Date'])
        
        monthly_sales = df.set_index('Order Date').resample('M')['Sales'].sum()
        
        model = ExponentialSmoothing(monthly_sales, seasonal='add', seasonal_periods=12, freq='M').fit()
        forecast_values = model.forecast(12)
        
        last_date = monthly_sales.index[-1]
        forecast_dates = pd.date_range(start=last_date + pd.DateOffset(months=1), periods=12, freq='M')
        
        forecast_df = pd.DataFrame({
            "Date": forecast_dates,
            "Forecast": forecast_values.values
        })
        
        forecast_df.to_csv("superstore_forecast.csv", index=False)
        print("Superstore Forecasting complete.")
    except Exception as e:
        print(f"Error in Superstore Forecasting: {e}")

def run_market_basket_analysis():
    print("Running Market Basket Analysis (Online Retail)...")
    try:
        df = pd.read_csv("cleaned_online_retail.csv")
        
        # Filter (France is standard for speed)
        basket = (df[df['Country'] =="France"]
                  .groupby(['InvoiceNo', 'Description'])['Quantity']
                  .sum().unstack().reset_index().fillna(0)
                  .set_index('InvoiceNo'))
        
        def encode_units(x):
            return 1 if x >= 1 else 0
        
        basket_sets = basket.applymap(encode_units)
        
        frequent_itemsets = apriori(basket_sets, min_support=0.07, use_colnames=True)
        
        if not frequent_itemsets.empty:
            rules = association_rules(frequent_itemsets, metric="lift", min_threshold=1)
            
            # Clean up frozenset strings for better visualization
            rules['antecedents'] = rules['antecedents'].apply(lambda x: list(x)[0] if len(x) > 0 else "None")
            rules['consequents'] = rules['consequents'].apply(lambda x: list(x)[0] if len(x) > 0 else "None")
            
            rules.to_csv("market_basket_rules.csv", index=False)
            print("Market Basket Analysis complete.")
        else:
            print("No frequent itemsets found with current support level.")
            
    except Exception as e:
        print(f"Error in Market Basket Analysis: {e}")

if __name__ == "__main__":
    run_clustering_superstore()
    run_forecasting_superstore()
    run_market_basket_analysis()
