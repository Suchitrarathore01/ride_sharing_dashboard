# from sqlalchemy import create_engine
# import pandas as pd

# # Create connection to your SQL Server database
# engine = create_engine("mssql+pyodbc://localhost/ride_sharing?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")
# import matplotlib.pyplot as plt
# import numpy as np

# # Read the cleaned CSV (or replace with SQL read if you're pulling from DB)
# df = pd.read_csv("cab_rides_cleaned.csv")  # Make sure this file has 'price' and 'distance' columns

# # Drop rows with missing or zero values in distance or price
# df = df.dropna(subset=['price', 'distance'])
# df = df[(df['distance'] > 0) & (df['price'] > 0)]

# # Create scatter plot
# plt.figure(figsize=(12, 6))
# plt.scatter(df['distance'], df['price'], alpha=0.3, label='Rides')

# # Fit a linear regression line (1st degree polynomial)
# z = np.polyfit(df['distance'], df['price'], 1)
# p = np.poly1d(z)
# plt.plot(df['distance'], p(df['distance']), "r--", label="Trend line")

# # Titles and labels
# plt.title("Price vs Distance")
# plt.xlabel("Distance (miles)")
# plt.ylabel("Price (USD)")
# plt.legend()
# plt.grid(True)
# plt.tight_layout()
# # Show plot
# plt.show()

# query2=""" SELECT 
#     r.cab_type AS cab_type_name,
#     AVG(r.price) AS avg_price
# FROM rides r
# WHERE r.price IS NOT NULL AND r.price > 0
# GROUP BY r.cab_type
# ORDER BY avg_price DESC;
# """
# cab_avg_df = pd.read_sql(query2, engine)

# plt.figure(figsize=(8,5))
# plt.bar(cab_avg_df['cab_type_name'], cab_avg_df['avg_price'], color='skyblue')

# plt.title("Average Ride Price per Cab Type")
# plt.xlabel("Cab Type")
# plt.ylabel("Average Price (USD)")
# plt.grid(axis='y')
# plt.tight_layout()
# plt.show()

# query3=""" SELECT surge_multiplier,avg(price) as avg_price
# from rides as r
# where  r.price is NOT NULL and r.price >0
# group by surge_multiplier
# order by surge_multiplier;
# """
# surge_df=pd.read_sql(query3,engine)

# plt.figure(figsize=(8,9))
# plt.plot(surge_df['surge_multiplier'], surge_df['avg_price'], marker='o', linestyle='-', color='orange')

# plt.title("Surge Multiplier vs Average Price")
# plt.xlabel("Surge Multiplier")
# plt.ylabel("Average Price (USD)")
# plt.grid(True)
# plt.tight_layout()
# plt.show()