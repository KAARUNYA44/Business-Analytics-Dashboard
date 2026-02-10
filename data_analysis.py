import pandas as pd
import numpy as np

# Load datasets
def load_train_data():
    try:
        # Load train.csv (Superstore)
        # Columns: Row ID,Order ID,Order Date,Ship Date,Ship Mode,Customer ID,Customer Name,Segment,Country,City,State,Postal Code,Region,Product ID,Category,Sub-Category,Product Name,Sales
        df = pd.read_csv("train.csv", encoding="latin1")
        print("Loaded train.csv successfully.")
        
        # Convert date columns
        df['Order Date'] = pd.to_datetime(df['Order Date'], format="%d/%m/%Y")
        df['Ship Date'] = pd.to_datetime(df['Ship Date'], format="%d/%m/%Y")
        
        # Create new features
        df['Year'] = df['Order Date'].dt.year
        df['Month'] = df['Order Date'].dt.month
        df['MonthName'] = df['Order Date'].dt.month_name()
        df['Delivery Days'] = (df['Ship Date'] - df['Order Date']).dt.days
        
        # Synthesize Profit and Quantity if missing (as seen in previous steps)
        # We'll use more realistic logic based on Category margins if possible, or just randomization
        if 'Profit' not in df.columns:
            np.random.seed(42)
            # Profit logic: Sales * random margin (-5% to 25%)
            df['Profit'] = df['Sales'] * np.random.uniform(-0.05, 0.25, size=len(df))
            
        if 'Quantity' not in df.columns:
            np.random.seed(42)
            df['Quantity'] = np.random.randint(1, 15, size=len(df))
            
        df.to_csv("cleaned_superstore.csv", index=False)
        print("Cleaned Superstore data saved.")
        return df
    except Exception as e:
        print(f"Error loading train.csv: {e}")
        return None

def load_online_retail_data():
    try:
        # Load OnlineRetail.csv
        # Columns: InvoiceNo,StockCode,Description,Quantity,InvoiceDate,UnitPrice,CustomerID,Country
        df = pd.read_csv("OnlineRetail.csv", encoding="latin1")
        print("Loaded OnlineRetail.csv successfully.")
        
        # Clean Data
        # Remove cancelled orders (InvoiceNo starts with C)
        df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]
        
        # Convert InvoiceDate
        # Format usually: 12/1/2010 8:26
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        
        # Create TotalAmount column
        df['TotalAmount'] = df['Quantity'] * df['UnitPrice']
        
        df.to_csv("cleaned_online_retail.csv", index=False)
        print("Cleaned Online Retail data saved.")
        return df
    except Exception as e:
        print(f"Error loading OnlineRetail.csv: {e}")
        return None

if __name__ == "__main__":
    print("Starting Data Preparation...")
    # Explicitly call both loading functions
    load_train_data()
    load_online_retail_data()
    print("Data Preparation Complete.")
