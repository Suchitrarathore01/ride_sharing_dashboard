from sqlalchemy import create_engine
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np

# Connect to your database
engine = create_engine("mssql+pyodbc://localhost/ride_sharing?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

# ---------------- Query 1: Price vs Distance ----------------
query1 = """
SELECT distance, price 
FROM rides 
WHERE distance > 0 AND price > 0
"""
df1 = pd.read_sql(query1, engine)

st.title("Price vs Distance")

fig1, ax1 = plt.subplots()
ax1.scatter(df1['distance'], df1['price'], alpha=0.3, label='Rides')
z = np.polyfit(df1['distance'], df1['price'], 1)
p = np.poly1d(z)
ax1.plot(df1['distance'], p(df1['distance']), "r--", label="Trend line")
ax1.set_xlabel("Distance (miles)")
ax1.set_ylabel("Price (USD)")
ax1.set_title("Price vs Distance")
ax1.legend()
ax1.grid(True)
st.pyplot(fig1)

st.subheader("🔍 Interpretation Table")
interp1 = pd.DataFrame({
    "Distance": ["Short (<5 mi)", "Medium (5-10 mi)", "Long (>10 mi)"],
    "Trend": ["Low Price", "Increasing", "Higher Price"],
    "Insight": [
        "Short trips usually cost less.",
        "Price rises steadily with distance.",
        "Longer trips are predictably more expensive."
    ]
})
st.dataframe(interp1)

# ---------------- Query 2: Average Price per Cab Type ----------------
query2 = """
SELECT r.cab_type, AVG(r.price) AS avg_price
FROM rides r
WHERE r.price IS NOT NULL AND r.price > 0
GROUP BY r.cab_type
ORDER BY avg_price DESC;
"""
df2 = pd.read_sql(query2, engine)

st.title("Average Ride Price by Cab Type")
fig2, ax2 = plt.subplots()
ax2.bar(df2['cab_type'], df2['avg_price'], color='purple', edgecolor='black')
ax2.set_xlabel("Cab Type")
ax2.set_ylabel("Average Price (USD)")
ax2.set_title("Average Price per Cab Type")
ax2.grid(True, axis='y')
st.pyplot(fig2)

st.subheader("🔍 Interpretation Table")
interp2 = pd.DataFrame({
    "Cab Type": df2['cab_type'],
    "Avg Price (USD)": df2['avg_price'],
    "Insight": [
        "Possibly premium service",
        "Standard service",
        "Budget-friendly or frequent rides",
        "Business-oriented pricing"
    ][:len(df2)]
})
st.dataframe(interp2)

# ---------------- Query 3: Surge Multiplier vs Average Price ----------------
query3=""" SELECT surge_multiplier,avg(price) as avg_price
from rides as r
where  r.price is NOT NULL and r.price >0
group by surge_multiplier
order by surge_multiplier;
"""
surge_df=pd.read_sql(query3,engine)

st.title("Surge Multiplier vs Average Price")

fig, ax = plt.subplots()
# surge_df.plot(kind='bar', ax=ax, color='orange', edgecolor='black')
# Generate a color list for each bar (can be customized)
colors = ['orange', 'skyblue', 'green', 'purple', 'red', 'gray', 'cyan']

# Plotting the bar chart with different colors per bar
surge_df.plot(kind='bar', ax=ax, color=colors[:len(surge_df)], edgecolor='black')
ax.set_xlabel("Surge Multiplier")
ax.set_ylabel("Average Price (USD)")
ax.set_title("Average Price per Surge Multiplier")
st.pyplot(fig)

# Interpretation
st.markdown("""
### 🔍 Interpretation Table

| Surge Multiplier | Avg Price (USD) | Insight |
|------------------|------------------|---------|
| 1.0              | ~$16             | Normal pricing |
| 2.0              | ~$39             | Higher demand & surge effect |
| 2.5              | ~$30             | Slight dip — fewer rides? |
| 3.0              | ~$41             | Premium rides still in demand |

- Prices **increase** with surge multipliers, showing higher demand or fewer available drivers.
- **Even at 3.0 surge**, users are still paying, which may indicate urgency or no alternatives.
""")
# ---------------- Query 4:  Average Driver Rating Distribution ----------------



query4 = """
SELECT 
    d.rating,
    COUNT(*) AS num_rides
FROM rides r
JOIN drivers d ON r.driver_id = d.driver_id
WHERE d.rating IS NOT NULL
GROUP BY d.rating
ORDER BY d.rating;
"""

# Read into DataFrame
df4 = pd.read_sql(query4, engine)

# Plotting
st.title("Driver Rating vs Number of Rides")

fig, ax = plt.subplots()
ax.bar(df4['rating'].astype(str), df4['num_rides'], color='teal', edgecolor='black')
ax.set_xlabel("Driver Rating")
ax.set_ylabel("Number of Rides")
ax.set_title("Distribution of Rides by Driver Rating")
plt.xticks(rotation=45)
st.pyplot(fig)

#  Interpretation Table
interp4 = pd.DataFrame({
    "Rating": df4['rating'],
    "No. of Rides": df4['num_rides'],
    "Insight": [
        "Good service, high demand",
        "Popular rating among drivers",
        "Reliable drivers",
        "Possibly newer drivers",
        "Low rating — fewer bookings",
        "Very rare drivers with high ratings"
    ][:len(df4)]
})

st.subheader("🔍 Interpretation Table")
st.dataframe(interp4)
#5 :most popular source location -------------------


# Step 2: SQL Query - Most Popular Source Locations
query5 = """
SELECT source, COUNT(*) AS total_rides
FROM rides
WHERE source IS NOT NULL
GROUP BY source
ORDER BY total_rides DESC;
"""

# Step 3: Read into DataFrame
df5 = pd.read_sql(query5, engine)

# Step 4: Streamlit Title
st.title("Most Popular Source Locations")

# Step 5: Horizontal Bar Chart
fig, ax = plt.subplots(figsize=(10, 6))
df5_sorted = df5.sort_values(by='total_rides', ascending=True)  # So bars go top to bottom
ax.barh(df5_sorted['source'], df5_sorted['total_rides'], color='salmon', edgecolor='black')
ax.set_xlabel("Total Rides")
ax.set_ylabel("Source Location")
ax.set_title("Top Pickup Locations by Ride Count")
plt.tight_layout()

# Step 6: Show chart
st.pyplot(fig)

# Step 7: Interpretation Table
# You can modify insights based on the actual names in your top sources
top_sources = df5.head(5)  # Only top 5 for insights

insights = [
    "Most frequent pickup spot",
    "Popular residential zone",
    "High traffic pickup area",
    "Frequent starting point for airport rides",
    "Common in rush hours"
]

interp5 = pd.DataFrame({
    "Source Location": top_sources['source'],
    "Total Rides": top_sources['total_rides'],
    "Insight": insights[:len(top_sources)]
})

st.subheader("🔍 Interpretation Table")
st.dataframe(interp5)


# ---------------- query 6 : ride volume by week day -------------------
query6 = """
SELECT weekday, COUNT(*) AS total_rides
FROM rides
GROUP BY weekday
ORDER BY total_rides DESC;
"""
df6 = pd.read_sql(query6, engine)

st.title("Ride Volume by Weekday")

fig, ax = plt.subplots()
df6.plot(kind='bar', x='weekday', y='total_rides', ax=ax, color='pink', edgecolor='black')
ax.set_xlabel("Weekday")
ax.set_ylabel("Number of Rides")
ax.set_title("Total Rides by Day of the Week")
st.pyplot(fig)

def classify_insight(rating):
    if rating >= 4.8:
        return "Excellent drivers"
    elif rating >= 4.6:
        return "Good service"
    elif rating >= 4.4:
        return "Needs improvement"
    else:
        return "Low rated drivers"

interp4 = df4.copy()
interp4['Insight'] = interp4['rating'].apply(classify_insight)
st.subheader("🔍 Interpretation Table")
st.dataframe(interp4)

# #------------------------------query 7:average price per hour---------------------------
query7 = """
SELECT hour, AVG(price) AS avg_price
FROM rides
WHERE price IS NOT NULL AND price > 0
GROUP BY hour
ORDER BY hour;
"""
df7 = pd.read_sql(query7, engine)

st.title("Average Ride Price by Hour")

fig, ax = plt.subplots()
df7.plot(kind='line', x='hour', y='avg_price', ax=ax, marker='o', color='darkred')
ax.set_xlabel("Hour of the Day")
ax.set_ylabel("Average Price (USD)")
ax.set_title("Price Fluctuation Throughout the Day")
st.pyplot(fig)

# Interpretation Table
interp7 = df7.copy()
interp7['Insight'] = interp7['hour'].apply(lambda x: "High demand hour" if x in [8, 9, 17, 18] else "Low/Normal traffic")
st.subheader("🔍 Interpretation Table")
st.dataframe(interp7)
# # #-----------------------------query 8: most popular ride_type-------------
query8 = """
SELECT name, COUNT(*) AS ride_count
FROM rides
GROUP BY name
ORDER BY ride_count DESC;
"""
df8 = pd.read_sql(query8, engine)

st.title("Most Popular Ride Types")

fig, ax = plt.subplots()
df8.plot(kind='bar', x='name', y='ride_count', ax=ax, color='steelblue', edgecolor='black')
ax.set_xlabel("Ride Type")
ax.set_ylabel("Number of Rides")
ax.set_title("Popularity of Ride Types")
st.pyplot(fig)

# Interpretation Table
interp8 = df8.copy()
interp8['Insight'] = "Highly used ride option"
st.subheader("🔍 Interpretation Table")
st.dataframe(interp8)
