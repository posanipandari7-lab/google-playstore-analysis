import pandas as pd
import numpy as np
from datetime import datetime
import pytz
import plotly.express as px
import matplotlib.pyplot as plt


df = pd.read_csv('Play Store Data.csv')

# Convert columns
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')
df['Price'] = df['Price'].str.replace('$', '', regex=True)
df['Price'] = pd.to_numeric(df['Price'], errors='coerce')
df['Size'] = df['Size'].str.replace('M', '', regex=True)
df['Size'] = pd.to_numeric(df['Size'], errors='coerce')

# Android version (take first number)
df['Android Ver'] = df['Android Ver'].str.extract('(\d+\.\d+)').astype(float)

#aplly filter
df['Revenue'] = df['Installs'] * df['Price']

df = df[
    (df['Installs']>=10000)&
    (df['Revenue']>=10000)&
    (df['Android Ver']<4.0)&
    (df['Size']>15)&
    (df['Content Rating'] == 'Everyone')&
    (df['App'].str.len() <= 30)
]

#paid
df['Type'] = df['Type'].replace({'Free':'Free','Paid': 'Paid'})

#group data

grouped = df.groupby(['Category', 'Type']).agg({
    'Installs': 'mean',
    'Revenue': 'mean'
}).reset_index()

# Revenue (First axis)
fig,ax1 = plt.subplots()

for t in grouped['Type'].unique():

        data = grouped[grouped['Type'] == t]
        ax1.plot(data['Category'], data['Installs'], label=f"{t} Installs")

ax1.set_ylabel("Average Installs")

# Revenue (second axis)
ax2 = ax1.twinx()
for t in grouped['Type'].unique():
    data = grouped[grouped['Type'] == t]
    ax2.plot(data['Category'], data['Revenue'], linestyle='dashed', label=f"{t} Revenue")

ax2.set_ylabel("Average Revenue")

plt.title("Free vs Paid Apps Analysis")

# time condition
ist = pytz.timezone('Asia/Kolkata')
current_hour = datetime.now(ist).hour

if 13 <= current_hour < 14:
    plt.show()
else:
    print("Graph available only between 1 PM and 2 PM IST")