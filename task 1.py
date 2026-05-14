import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import pytz
import streamlit as st


#load dataset
df = pd.read_csv('Play Store Data.csv')

#cleaning Rating
df['Rating']=pd.to_numeric(df['Rating'], errors='coerce')

#reviews
df['reviews']=pd.to_numeric(df['Reviews'], errors='coerce')

#convert installs
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

#convert price
df['Price'] = pd.to_numeric(df['Price'], errors ='coerce')

#convert last updated
df['Last Updated']= pd.to_datetime(df['Last Updated'], errors='coerce')

#convert size
def convert_size(size):
    if 'M' in str(size):
        return float(size.replace('M',''))
    elif 'k' in str(size):
        return float(size.replace('k','')) / 1024
    else:
        return np.nan

df['Size'] = df['Size'].apply(convert_size)

#adding filters
df = df[
    (df['Rating'] >= 4) & (df['Size'] >=10) & (df['Last Updated'].dt.month == 1)
]

#top categories
top_categories = (
    df.groupby('Category')['Installs']
    .sum()
    .sort_values(ascending= False)
    .head(10)
    .index
)

df = df[df['Category'].isin(top_categories)]

#aggregate data
grouped = df.groupby('Category').agg({
    'Rating': 'mean',
    'Reviews': 'sum'
}).reset_index()

#time conditon
ist = pytz.timezone('Asia/kolkata')
current_time = datetime.now(ist)

if 15 <= current_time.hour < 17:
    print("Showing chart (3 PM - 5 PM IST)")
   

#matplotlib
    x = np.arange(len(grouped['Category']))
    width = 0.35

    plt.figure(figsize=(12,6))

    plt.bar(x - width/2, grouped['Rating'], width, label='Avg Rating')
    plt.bar(x + width/2, grouped['Reviews'], width, label='Total Reviews')

    plt.xticks(x, grouped['Category'], rotation=45)
    plt.xlabel("Category")
    plt.ylabel("Values")
    plt.title("Top 10 Categories: Rating vs Reviews")
    plt.legend()

    plt.tight_layout()
    plt.show()

    plt.pyplot()

else:
    print("Chart available only between 3 PM to 5 PM IST")