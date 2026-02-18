from sqlalchemy import create_engine
import pandas as pd
import streamlit as st

# Create connection to your SQL Server database
engine = create_engine("mssql+pyodbc://localhost/ride_sharing?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")
import matplotlib.pyplot as plt
import numpy as np
query3=""" SELECT surge_multiplier,avg(price) as avg_price
from rides as r
where  r.price is NOT NULL and r.price >0
group by surge_multiplier
order by surge_multiplier;
"""
surge_df=pd.read_sql(query3,engine)

st.title("Surge Multiplier vs Average Price")

fig, ax = plt.subplots()
surge_df.plot(kind='bar', ax=ax, color='orange', edgecolor='black')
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