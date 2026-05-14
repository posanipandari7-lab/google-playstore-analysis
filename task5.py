import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import pytz
import streamlit as st


plt.rcParams['font.family'] = 'Nirmala UI'

#  title
st.title("Bubble Chart Analysis: App Size vs Rating")

# LOAD DATASETS
df = pd.read_csv('Play Store Data.csv')
reviews_df = pd.read_csv('googleplaystore_user_reviews.csv')

# DATA CLEANING
# Clean Installs column
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

# Clean Reviews column
df['Reviews'] = pd.to_numeric(df['Reviews'], errors='coerce')

# Clean Rating column
df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')

# Clean Size column
df['Size'] = df['Size'].str.replace('M', '', regex=False)
df['Size'] = df['Size'].replace('Varies with device', np.nan)
df['Size'] = pd.to_numeric(df['Size'], errors='coerce')

# USER REVIEWS CLEANING

reviews_df['Sentiment_Subjectivity'] = pd.to_numeric(
    reviews_df['Sentiment_Subjectivity'],
    errors='coerce'
)

subjectivity_df = reviews_df.groupby('App')['Sentiment_Subjectivity'].mean().reset_index()

# Merge both datasets
df = pd.merge(df, subjectivity_df, on='App', how='left')

# FILTER CONDITIONS

required_categories = [
    'GAME',
    'BEAUTY',
    'BUSINESS',
    'COMICS',
    'COMMUNICATION',
    'DATING',
    'ENTERTAINMENT',
    'SOCIAL',
    'EVENTS'
]

df = df[
    (df['Rating'] > 3.5) &
    (df['Category'].isin(required_categories)) &
    (df['Reviews'] > 500) &
    (~df['App'].str.contains('S', case=False, na=False)) &
    (df['Sentiment_Subjectivity'] > 0.5) &
    (df['Installs'] > 50000)
]

# TRANSLATE CATEGORY NAMES

def translate_category(cat):

    if cat == 'BEAUTY':
        return 'सौंदर्य'     # Hindi

    elif cat == 'BUSINESS':
        return 'வணிகம்'     # Tamil

    elif cat == 'DATING':
        return 'Dating (Deutsch)'   # German

    else:
        return cat

df['Category'] = df['Category'].apply(translate_category)

# CREATE BUBBLE CHART

fig, ax = plt.subplots(figsize=(14,8))

for category in df['Category'].unique():

    data = df[df['Category'] == category]

  
    if category == 'GAME':
        bubble_color = 'pink'
    else:
        bubble_color = None

    ax.scatter(
        data['Size'],
        data['Rating'],
        s=data['Installs'] / 1000,     # Bubble size
        alpha=0.6,
        label=category,
        color=bubble_color
    )

# GRAPH LABELS

ax.set_title("Relationship Between App Size and Rating")
ax.set_xlabel("App Size (MB)")
ax.set_ylabel("Average Rating")

ax.legend()

# TIME RESTRICTION (5 PM to 7 PM IST)


ist = pytz.timezone('Asia/Kolkata')
current_hour = datetime.now(ist).hour

if 17 <= current_hour < 19:
    st.pyplot(fig)

else:
    st.warning("This graph is available only between 5 PM IST and 7 PM IST")