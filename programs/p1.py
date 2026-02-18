import pandas as pd

df = pd.read_csv(r"C:\Users\Hp\OneDrive\Desktop\project2\cab_rides.csv\cab_rides.csv")
print("File loaded successfully")

df.columns = [col.strip().lower().replace(' ', '_') for col in df.columns]


df = df.dropna(subset=['price'])

df['datetime'] = pd.to_datetime(df['time_stamp'], unit='ms')

df['hour'] = df['datetime'].dt.hour
df['day'] = df['datetime'].dt.day
df['weekday'] = df['datetime'].dt.day_name()

df.to_csv('cab_rides_cleaned.csv', index=False)
print("Cleaned dataset saved as 'cab_rides_cleaned.csv'")
