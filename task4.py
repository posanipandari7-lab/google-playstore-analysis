import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import pytz
import streamlit as st

# Font support for Hindi + Tamil
plt.rcParams['font.family'] = 'Nirmala UI'

st.title("Time Series Installs Trend by Category")

#load dataset++--8888
df = pd.read_csv('Play Store Data.csv')

#data cleaning 

df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

#Reviews
df['Reviews'] = pd.to_numeric(df['Reviews'], errors = 'coerce')

#convert date
df['Last Updated'] = pd.to_datetime(df['Last Updated'],errors = 'coerce')

#apply condition 
df = df[
    (df['Reviews'] > 500)&                                    
    (~df['App'].str.startswith(('X','Y','Z')))&
    (~df['App'].str.contains('S',case=False, na=False))&
    (df['Category'].str.startswith(('E', 'C','B')))
]

#translate categories
def translate_category(cat):
    if cat == "BEAUTY":
        return "सौंदर्य"
    elif cat == "BUSINESS":
        return "வணிகம்"
    elif cat == "DATING":
        return "Dating (German)"
    else:
        return cat
    
df['Category'] = df['Category'].apply(translate_category)

#create time 

df['Month'] = df['Last Updated'].dt.to_period('M')
grouped = df.groupby(['Month', 'Category'])['Installs'].sum().reset_index()

#convert month for plot

grouped['Month'] = grouped['Month'].astype(str)
grouped['Month'] = pd.to_datetime(grouped['Month'])

#calculate growth
grouped['Growth'] = grouped.groupby('Category')['Installs'].pct_change()

#plot
fig, ax = plt.subplots()

for cat in grouped['Category'].unique():
    data = grouped[grouped['Category']== cat]

    ax.plot(data['Month'], data['Installs'], label=cat)

   #highlight >20% growth
    high_growth = data['Growth'] > 0.20

    ax.fill_between(
       data['Month'],
       data['Installs'],
       where = high_growth,
       alpha=0.3
       
       )

ax.set_title("Installs Trend with High Growth Highlight ")
ax.set_xlabel("time")
ax.set_ylabel("Total Installs")
ax.legend()

#time condition
ist = pytz.timezone('Asia/Kolkata')
current_hour = datetime.now(ist).hour

if 15 <= current_hour < 16:
   st.pyplot(fig)
else:
  st.warning("Graph available only between 3 pm 4 pm IST")

