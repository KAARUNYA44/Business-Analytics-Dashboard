import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import networkx as nx
import matplotlib.pyplot as plt

st.set_page_config(page_title="Integrated Business Analytics", layout="wide", initial_sidebar_state="expanded")

# Custom CSS
st.markdown("""
<style>
    /* Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #1E2229;
        border: 1px solid #333;
        padding: 15px;
        border-radius: 8px;
        color: white;
    }
    div[data-testid="stMetric"] label {
        color: #00B4D8 !important;
    }
    /* Headers */
    h1, h2, h3 {
        color: #E0E0E0;
    }
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Data Loading with Error Handling
# --------------------------------------------------------------------------
@st.cache_data
def load_data():
    data = {}
    try:
        df_ss = pd.read_csv("cleaned_superstore.csv")
        df_ss['Order Date'] = pd.to_datetime(df_ss['Order Date'])
        df_ss['Ship Date'] = pd.to_datetime(df_ss['Ship Date'])
        data['superstore'] = df_ss
    except Exception as e:
        data['superstore_error'] = str(e)
        
    try:
        data['clusters'] = pd.read_csv("superstore_clusters.csv")
    except Exception as e:
        data['clusters_error'] = str(e)

    try:
        data['forecast'] = pd.read_csv("superstore_forecast.csv")
    except Exception as e:
        data['forecast_error'] = str(e)
        
    try:
        data['mba'] = pd.read_csv("market_basket_rules.csv")
    except Exception as e:
        data['mba_error'] = str(e)

    try:
        retail = pd.read_csv("cleaned_online_retail.csv")
        data['retail'] = retail.sample(5000) if len(retail) > 5000 else retail
    except Exception as e:
        data['retail_error'] = str(e)
        
    return data

data = load_data()
df_ss = data.get('superstore')
df_clusters = data.get('clusters')
df_forecast = data.get('forecast')
df_mba = data.get('mba')
df_retail = data.get('retail')

# --------------------------------------------------------------------------
# Sidebar & Navigation
# --------------------------------------------------------------------------
st.sidebar.title("🚀 Business Intelligence")
module = st.sidebar.radio("Navigation", [
    "Overview (KPI Dashboard)", 
    "Sales Analytics", 
    "Customer Segmentation", 
    "Predictive Forecasting",
    "Market Basket Analysis",
    "Unstructured Data (Text)"
])
st.sidebar.info("System v2.1 | Data Mining Project")

if st.sidebar.button("Clear Cache & Refresh"):
    st.cache_data.clear()
    st.rerun()

# --------------------------------------------------------------------------
# Main Content
# --------------------------------------------------------------------------

if module == "Overview (KPI Dashboard)":
    st.title("Executive Overview")
    if df_ss is not None:
        try:
            # Check for columns
            if "Delivery Days" not in df_ss.columns:
                df_ss["Delivery Days"] = (df_ss["Ship Date"] - df_ss["Order Date"]).dt.days
            
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Revenue", f"${df_ss['Sales'].sum():,.0f}")
            c2.metric("Net Profit", f"${df_ss['Profit'].sum():,.0f}")
            c3.metric("Total Orders", f"{df_ss['Order ID'].nunique()}")
            c4.metric("Avg Delivery", f"{df_ss['Delivery Days'].mean():.1f} Days")
            
            st.markdown("---")
            
            c1, c2 = st.columns(2)
            with c1:
                st.subheader("Sales by Region")
                fig = px.treemap(df_ss, path=['Region', 'State'], values='Sales', color='Sales', color_continuous_scale='Teal')
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                st.subheader("Profit by Category")
                fig2 = px.sunburst(df_ss, path=['Category', 'Sub-Category'], values='Profit', color='Profit', color_continuous_scale='RdBu')
                st.plotly_chart(fig2, use_container_width=True)
        except Exception as e:
            st.error(f"Error rendering Overview: {e}")
    else:
        st.error(f"Superstore data not found. Error: {data.get('superstore_error')}")

elif module == "Sales Analytics":
    st.title("Sales Trends")
    if df_ss is not None:
        try:
            daily = df_ss.groupby("Order Date")["Sales"].sum().reset_index().sort_values("Order Date")
            daily["MA30"] = daily["Sales"].rolling(30).mean()
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=daily["Order Date"], y=daily["Sales"], name="Daily Sales", opacity=0.3))
            fig.add_trace(go.Scatter(x=daily["Order Date"], y=daily["MA30"], name="30-Day Trend", line=dict(color='#00B4D8', width=3)))
            fig.update_layout(template="plotly_dark", height=400, title="Sales Trend with Moving Average")
            st.plotly_chart(fig, use_container_width=True)
            
            c1, c2 = st.columns(2)
            with c1:
                fig_box = px.box(df_ss, x="Segment", y="Sales", color="Segment", template="plotly_dark", title="Sales Distribution by Segment")
                st.plotly_chart(fig_box, use_container_width=True)
            with c2:
                heat = df_ss.groupby(['Year', 'MonthName'])['Sales'].sum().reset_index()
                # Sort months correctly
                months = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
                heat['MonthName'] = pd.Categorical(heat['MonthName'], categories=months, ordered=True)
                heat = heat.sort_values(['Year', 'MonthName'])
                
                fig_heat = px.density_heatmap(heat, x="MonthName", y="Year", z="Sales", title="Seasonality Heatmap", template="plotly_dark", color_continuous_scale="Viridis")
                st.plotly_chart(fig_heat, use_container_width=True)
        except Exception as e:
            st.error(f"Error in Sales Analytics: {e}")
            
elif module == "Customer Segmentation":
    st.title("Customer Segmentation")
    if df_clusters is not None:
        try:
            c1, c2 = st.columns([3, 1])
            with c1:
                fig = px.scatter_3d(df_clusters, x='Recency', y='Frequency', z='Monetary', color='Cluster', 
                                    template="plotly_dark", title="RFM 3D Clusters")
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                st.write("Cluster Profiles")
                st.dataframe(df_clusters.groupby("Cluster")[["Recency", "Frequency", "Monetary"]].mean())
        except Exception as e:
            st.error(f"Error in Segmentation: {e}")
    else:
        st.error("Cluster data missing.")

elif module == "Predictive Forecasting":
    st.title("Forecasting")
    if df_forecast is not None and df_ss is not None:
        try:
            history = df_ss.groupby(pd.Grouper(key='Order Date', freq='M'))['Sales'].sum().reset_index()
            history.rename(columns={"Order Date": "Date"}, inplace=True)
            history['Type'] = 'History'
            
            forecast = df_forecast.rename(columns={"Forecast": "Sales"})
            forecast['Date'] = pd.to_datetime(forecast['Date'])
            forecast['Type'] = 'Forecast'
            
            full = pd.concat([history, forecast])
            fig = px.line(full, x='Date', y='Sales', color='Type', template="plotly_dark", title="Holt-Winters Seasonal Forecast")
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.error(f"Error in Forecasting: {e}")

elif module == "Market Basket Analysis":
    st.title("Market Basket Analysis")
    if df_mba is not None:
        try:
            min_lift = st.slider("Min Lift", 1.0, 10.0, 3.0)
            rules = df_mba[df_mba['lift'] > min_lift]
            
            # Simple Network
            G = nx.from_pandas_edgelist(rules, source='antecedents', target='consequents', edge_attr='lift')
            fig, ax = plt.subplots(figsize=(8, 6))
            pos = nx.spring_layout(G, k=0.5)
            nx.draw(G, pos, with_labels=True, node_color='#00B4D8', node_size=1000, font_size=8, ax=ax)
            st.pyplot(fig)
            
            st.dataframe(rules)
        except Exception as e:
            st.error(f"Error in MBA: {e}")

elif module == "Unstructured Data (Text)":
    st.title("Text Mining")
    if df_retail is not None:
        try:
            text = " ".join(str(d) for d in df_retail['Description'].dropna())
            wordcloud = WordCloud(width=800, height=400, background_color='#0E1117', colormap='cool').generate(text)
            fig, ax = plt.subplots()
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig)
        except Exception as e:
            st.error(f"Error in Text Mining: {e}")
