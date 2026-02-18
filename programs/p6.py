from sqlalchemy import create_engine
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import os

# ---------- Create folders if they don't exist ----------
os.makedirs("charts", exist_ok=True)
os.makedirs("data", exist_ok=True)

# ---------- Database connection ----------
# Connect to your database
engine = create_engine("mssql+pyodbc://localhost/ride_sharing?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

st.set_page_config(page_title="Ride Sharing Analysis", layout="wide")
st.title("🚖 Ride Sharing Data Analysis Dashboard")

# ---------- KPI Section ----------
total_rides = pd.read_sql("SELECT COUNT(*) as cnt FROM rides", engine)['cnt'][0]
avg_price = pd.read_sql("SELECT AVG(price) as avg FROM rides WHERE price > 0", engine)['avg'][0]
most_popular_source = pd.read_sql(
    "SELECT TOP 1 source FROM rides GROUP BY source ORDER BY COUNT(*) DESC", engine
)['source'][0]

col1, col2, col3 = st.columns(3)
col1.metric("🚗 Total Rides", f"{total_rides:,}")
col2.metric("💰 Average Price", f"${avg_price:.2f}")
col3.metric("📍 Most Popular Source", most_popular_source)

# ---------- Tabs ----------
tabs = st.tabs([
    "Price vs Distance", "Avg Price per Cab Type", "Surge Multiplier vs Price",
    "Driver Rating vs Rides", "Popular Source Locations", "Rides by Weekday",
    "Avg Price by Hour", "Most Popular Ride Types"
])

# ---------- QUERY 1 ----------
with tabs[0]:
    df = pd.read_sql("SELECT distance, price FROM rides WHERE distance > 0 AND price > 0", engine)

    fig, ax = plt.subplots()
    ax.scatter(df['distance'], df['price'], alpha=0.3, label='Rides')
    z = np.polyfit(df['distance'], df['price'], 1)
    p = np.poly1d(z)
    ax.plot(df['distance'], p(df['distance']), "r--", label="Trend line")
    ax.set_xlabel("Distance (miles)")
    ax.set_ylabel("Price (USD)")
    ax.set_title("Price vs Distance")
    ax.legend()
    ax.grid(True)
    st.pyplot(fig)

    interp = pd.DataFrame({
        "Distance": ["Short (<5 mi)", "Medium (5-10 mi)", "Long (>10 mi)"],
        "Trend": ["Low Price", "Increasing", "Higher Price"],
        "Insight": [
            "Short trips usually cost less.",
            "Price rises steadily with distance.",
            "Longer trips are predictably more expensive."
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    # Save chart + CSV
    fig.savefig("charts/query1_price_vs_distance.png")
    interp.to_csv("data/query1_price_vs_distance.csv", index=False)

# ---------- QUERY 2 ----------
with tabs[1]:
    df = pd.read_sql("""
        SELECT r.cab_type, AVG(r.price) AS avg_price
        FROM rides r
        WHERE r.price IS NOT NULL AND r.price > 0
        GROUP BY r.cab_type
        ORDER BY avg_price DESC
    """, engine)

    fig, ax = plt.subplots()
    ax.bar(df['cab_type'], df['avg_price'], color='purple', edgecolor='black')
    ax.set_xlabel("Cab Type")
    ax.set_ylabel("Average Price (USD)")
    ax.set_title("Average Price per Cab Type")
    ax.grid(True, axis='y')
    st.pyplot(fig)

    interp = pd.DataFrame({
        "Cab Type": ["Premium", "Standard", "Budget"],
        "Avg Price (USD)": ["High", "Medium", "Low"],
        "Insight": [
            "Premium service with higher rates",
            "Balanced cost and comfort",
            "Low-cost rides for frequent trips"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query2_avg_price_cabtype.png")
    interp.to_csv("data/query2_avg_price_cabtype.csv", index=False)

# ---------- QUERY 3 ----------
with tabs[2]:
    df = pd.read_sql("""
        SELECT surge_multiplier, AVG(price) AS avg_price
        FROM rides
        WHERE price IS NOT NULL AND price > 0
        GROUP BY surge_multiplier
        ORDER BY surge_multiplier
    """, engine)

    fig, ax = plt.subplots()
    colors = ['orange', 'skyblue', 'green', 'purple', 'red', 'gray', 'cyan']
    df.plot(kind='bar', x='surge_multiplier', y='avg_price',
            ax=ax, color=colors[:len(df)], edgecolor='black')
    ax.set_xlabel("Surge Multiplier")
    ax.set_ylabel("Average Price (USD)")
    ax.set_title("Average Price per Surge Multiplier")
    st.pyplot(fig)

    interp = pd.DataFrame({
        "Surge Multiplier": ["1.0", "1.5", "2.0", "3.0"],
        "Avg Price Trend": ["Normal", "Slight Increase", "High", "Very High"],
        "Insight": [
            "Base fare without surge",
            "Moderate demand increase",
            "High demand period pricing",
            "Peak-time or urgent rides"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query3_surge_vs_price.png")
    interp.to_csv("data/query3_surge_vs_price.csv", index=False)

# ---------- QUERY 4 ----------
with tabs[3]:
    df = pd.read_sql("""
        SELECT d.rating, COUNT(*) AS num_rides
        FROM rides r
        JOIN drivers d ON r.driver_id = d.driver_id
        WHERE d.rating IS NOT NULL
        GROUP BY d.rating
        ORDER BY d.rating
    """, engine)

    fig, ax = plt.subplots()
    ax.bar(df['rating'].astype(str), df['num_rides'], color='teal', edgecolor='black')
    ax.set_xlabel("Driver Rating")
    ax.set_ylabel("Number of Rides")
    ax.set_title("Distribution of Rides by Driver Rating")
    plt.xticks(rotation=45)
    st.pyplot(fig)

    interp = pd.DataFrame({
        "Rating": ["4.9+", "4.7-4.8", "4.5-4.6", "<4.5"],
        "Popularity": ["Very High", "High", "Medium", "Low"],
        "Insight": [
            "Elite drivers with top ratings",
            "Reliable and popular drivers",
            "Average service quality",
            "Below average — may deter riders"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query4_driver_rating.png")
    interp.to_csv("data/query4_driver_rating.csv", index=False)

# ---------- QUERY 5 ----------
with tabs[4]:
    df = pd.read_sql("""
        SELECT source, COUNT(*) AS total_rides
        FROM rides
        WHERE source IS NOT NULL
        GROUP BY source
        ORDER BY total_rides DESC
    """, engine)

    fig, ax = plt.subplots(figsize=(10, 6))
    df_sorted = df.sort_values(by='total_rides', ascending=True)
    ax.barh(df_sorted['source'], df_sorted['total_rides'], color='salmon', edgecolor='black')
    ax.set_xlabel("Total Rides")
    ax.set_ylabel("Source Location")
    ax.set_title("Top Pickup Locations by Ride Count")
    st.pyplot(fig)

    top5 = df.head(5)
    interp = pd.DataFrame({
        "Source Location": top5['source'],
        "Popularity": ["#1", "#2", "#3", "#4", "#5"],
        "Insight": [
            "Most frequent pickup location",
            "Very popular starting point",
            "Busy traffic pickup zone",
            "High residential demand",
            "Commuter-heavy location"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query5_popular_source.png")
    interp.to_csv("data/query5_popular_source.csv", index=False)

# ---------- QUERY 6 ----------
with tabs[5]:
    df = pd.read_sql("""
        SELECT weekday, COUNT(*) AS total_rides
        FROM rides
        GROUP BY weekday
        ORDER BY total_rides DESC
    """, engine)

    fig, ax = plt.subplots()
    df.plot(kind='bar', x='weekday', y='total_rides', ax=ax, color='pink', edgecolor='black')
    ax.set_xlabel("Weekday")
    ax.set_ylabel("Number of Rides")
    ax.set_title("Total Rides by Day of the Week")
    st.pyplot(fig)

    interp = pd.DataFrame({
        "Weekday": ["Friday", "Monday", "Saturday", "Sunday", "Wednesday"],
        "Trend": ["Peak", "High", "Moderate", "Low", "Low"],
        "Insight": [
            "End-of-week travel surge",
            "Work week start demand",
            "Weekend leisure trips",
            "Lower weekend demand",
            "Mid-week lull"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query6_rides_by_weekday.png")
    interp.to_csv("data/query6_rides_by_weekday.csv", index=False)

# ---------- QUERY 7 ----------
with tabs[6]:
    df = pd.read_sql("""
        SELECT hour, AVG(price) AS avg_price
        FROM rides
        WHERE price IS NOT NULL AND price > 0
        GROUP BY hour
        ORDER BY hour
    """, engine)

    fig, ax = plt.subplots()
    df.plot(kind='line', x='hour', y='avg_price', ax=ax, marker='o', color='darkred')
    ax.set_xlabel("Hour of the Day")
    ax.set_ylabel("Average Price (USD)")
    ax.set_title("Price Fluctuation Throughout the Day")
    st.pyplot(fig)

    interp = pd.DataFrame({
        "Time Period": ["Morning (6-9)", "Daytime (10-16)", "Evening Peak (17-20)", "Late Night (21-5)"],
        "Price Trend": ["High", "Moderate", "High", "Low"],
        "Insight": [
            "Morning commute surge",
            "Steady demand during day",
            "Evening peak travel",
            "Lower demand late night"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query7_avg_price_hour.png")
    interp.to_csv("data/query7_avg_price_hour.csv", index=False)

# ---------- QUERY 8 ----------
with tabs[7]:
    df = pd.read_sql("""
        SELECT name, COUNT(*) AS ride_count
        FROM rides
        GROUP BY name
        ORDER BY ride_count DESC
    """, engine)

    fig, ax = plt.subplots()
    df.plot(kind='bar', x='name', y='ride_count', ax=ax, color='steelblue', edgecolor='black')
    ax.set_xlabel("Ride Type")
    ax.set_ylabel("Number of Rides")
    ax.set_title("Popularity of Ride Types")
    st.pyplot(fig)

    top5 = df.head(5)
    interp = pd.DataFrame({
        "Ride Type": top5['name'],
        "Rank": ["#1", "#2", "#3", "#4", "#5"],
        "Insight": [
            "Most preferred ride type",
            "Very popular choice",
            "Frequently booked option",
            "Common for short trips",
            "Well-used but less frequent"
        ]
    })
    st.subheader("🔍 Interpretation Table")
    st.dataframe(interp)

    fig.savefig("charts/query8_popular_ride_type.png")
    interp.to_csv("data/query8_popular_ride_type.csv", index=False)
