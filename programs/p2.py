import pandas as pd
from sqlalchemy import create_engine

# Create SQLAlchemy engine
engine = create_engine("mssql+pyodbc://localhost/ride_sharing?driver=ODBC+Driver+17+for+SQL+Server&trusted_connection=yes")

# Load data using Pandas
rides_df = pd.read_sql("SELECT * FROM rides", engine)
drivers_df = pd.read_sql("SELECT * FROM drivers", engine)
cab_type_df = pd.read_sql("SELECT * FROM cab_type", engine)
ride_type_df = pd.read_sql("SELECT * FROM ride_type", engine)
test_table_df = pd.read_sql("SELECT * FROM test_table", engine)
zones_df = pd.read_sql("SELECT * FROM zones", engine)
print("Loaded rides and drivers data successfully")
print(rides_df.head())
print(rides_df.info())
print(rides_df.describe())

print(drivers_df.head())
