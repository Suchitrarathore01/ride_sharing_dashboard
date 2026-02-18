import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine

# ================== STREAMLIT CONFIG ==================
st.set_page_config(
    page_title="🚖 Ride Sharing Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================== CUSTOM STYLING ==================
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #f0f8ff, #ffffff);
    font-family: "Segoe UI", sans-serif;
}
h1 {
    text-align: center;
    color: #2c3e50;
}
.stMetric {
    background-color: white;
    border-radius: 12px;
    padding: 10px;
    box-shadow: 0px 2px 6px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

# ================== DATABASE CONNECTION ==================
engine = create_engine(
    "mssql+pyodbc://localhost/ride_sharing?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes"
)

# ================== LOAD DATA ==================
@st.cache_data
def load_data(query):
    return pd.read_sql(query, engine)

# ================== SIDEBAR FILTERS ==================
st.sidebar.title("📊 Dashboard Filters")
price_range = st.sidebar.slider("Price Range ($):", 0, 200, (0, 50))

# ================== QUERY 1: Price vs Distance ==================
query1 = f"""
SELECT distance, price FROM rides
WHERE distance > 0 AND price > 0 AND price BETWEEN {price_range[0]} AND {price_range[1]};
"""
df1 = load_data(query1)
st.header("1️⃣ Price vs Distance")
fig1 = px.scatter(df1, x='distance', y='price', color='price', 
                  color_continuous_scale='Viridis', opacity=0.7, 
                  hover_data=['distance', 'price'], title="Price vs Distance")
st.plotly_chart(fig1, use_container_width=True)

# ================== QUERY 2: Average Price by Cab Type ==================
query2 = """
SELECT cab_type, AVG(price) AS avg_price FROM rides
WHERE price > 0 GROUP BY cab_type ORDER BY avg_price DESC;
"""
df2 = load_data(query2)
st.header("2️⃣ Average Price by Cab Type")
fig2 = px.bar(df2, x='cab_type', y='avg_price', color='avg_price', 
              color_continuous_scale='Blues', title="Average Price per Cab Type")
st.plotly_chart(fig2, use_container_width=True)

# ================== QUERY 3: Surge Multiplier vs Average Price ==================
query3 = """
SELECT surge_multiplier, AVG(price) AS avg_price
FROM rides WHERE price > 0
GROUP BY surge_multiplier ORDER BY surge_multiplier;
"""
df3 = load_data(query3)
st.header("3️⃣ Surge Multiplier vs Average Price")
fig3 = px.bar(df3, x='surge_multiplier', y='avg_price', color='avg_price', 
              color_continuous_scale='Oranges', title="Price vs Surge Multiplier")
st.plotly_chart(fig3, use_container_width=True)

# ================== QUERY 4: Driver Rating Distribution ==================
query4 = """
SELECT d.rating, COUNT(*) AS num_rides
FROM rides r
JOIN drivers d ON r.driver_id = d.driver_id
WHERE d.rating IS NOT NULL
GROUP BY d.rating ORDER BY d.rating;
"""
df4 = load_data(query4)
st.header("4️⃣ Driver Rating Distribution")
fig4 = px.bar(df4, x='rating', y='num_rides', color='num_rides',
              color_continuous_scale='Teal', title="Driver Rating vs Number of Rides")
st.plotly_chart(fig4, use_container_width=True)

# ================== QUERY 5: Top Pickup Locations ==================
query5 = """
SELECT TOP 10 source, COUNT(*) AS total_rides
FROM rides GROUP BY source ORDER BY total_rides DESC;
"""
df5 = load_data(query5)
st.header("5️⃣ Top Pickup Locations")
fig5 = px.bar(df5, x='source', y='total_rides', color='total_rides', 
              color_continuous_scale='Reds', title="Top 10 Pickup Locations")
st.plotly_chart(fig5, use_container_width=True)

# ================== QUERY 6: Ride Volume by Weekday ==================
query6 = """
SELECT weekday, COUNT(*) AS total_rides
FROM rides GROUP BY weekday ORDER BY total_rides DESC;
"""
df6 = load_data(query6)
st.header("6️⃣ Ride Volume by Weekday")
fig6 = px.bar(df6, x='weekday', y='total_rides', color='total_rides', 
              color_continuous_scale='Pinkyl', title="Rides by Day of the Week")
st.plotly_chart(fig6, use_container_width=True)

# ================== QUERY 7: Average Price by Hour ==================
query7 = """
SELECT hour, AVG(price) AS avg_price
FROM rides WHERE price > 0
GROUP BY hour ORDER BY hour;
"""
df7 = load_data(query7)
st.header("7️⃣ Average Price by Hour")
fig7 = px.line(df7, x='hour', y='avg_price', markers=True, line_shape='spline',
               color_discrete_sequence=['darkred'], title="Average Price Throughout the Day")
st.plotly_chart(fig7, use_container_width=True)

# ================== QUERY 8: Most Popular Ride Types ==================
query8 = """
SELECT name, COUNT(*) AS ride_count
FROM rides
GROUP BY name ORDER BY ride_count DESC;
"""
df8 = load_data(query8)
st.header("8️⃣ Most Popular Ride Types")
fig8 = px.pie(df8, names='name', values='ride_count', color_discrete_sequence=px.colors.sequential.Agsunset,
              title="Ride Type Popularity")
st.plotly_chart(fig8, use_container_width=True)
