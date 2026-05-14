import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import pytz
import streamlit as st
import re

# Streamlit Title
st.title("Stacked Area Chart - Cumulative Installs by Category")

# Load Dataset

df = pd.read_csv("Play Store Data.csv")

# Data Cleaning

# Remove duplicates
df.drop_duplicates(inplace=True)

# Convert Reviews to numeric
df['Reviews'] = pd.to_numeric(df['Reviews'], errors='coerce')

# Convert Rating to numeric
df['Rating'] = pd.to_numeric(df['Rating'], errors='coerce')

# Clean Installs column
df['Installs'] = (
        df['Installs']
        .astype(str)
        .str.replace(',', '')
        .str.replace('+', '', regex=False)
    )
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

# Clean Size column
def convert_size(size):
        if 'M' in str(size):
            return float(size.replace('M', ''))
        elif 'k' in str(size):
            return float(size.replace('k', '')) / 1024
        else:
            return np.nan

df['Size_MB'] = df['Size'].apply(convert_size)

  
# Apply Filters

 # Rating >= 4.2
df = df[df['Rating'] >= 4.2]

# App names without numbers
df = df[~df['App'].str.contains(r'\d', regex=True, na=False)]

# Categories starting with T or P
df = df[df['Category'].str.startswith(('T', 'P'), na=False)]

    # Reviews > 1000
df = df[df['Reviews'] > 1000]

# Size between 20 MB and 80 MB
df = df[(df['Size_MB'] >= 20) & (df['Size_MB'] <= 80)]

# Create Fake Date Column
# (Only if dataset has no date column)

np.random.seed(42)

df['Date'] = pd.date_range(
        start='2024-01-01',
        periods=len(df),
        freq='D'
    )

# Convert to month
df['Month'] = df['Date'].dt.to_period('M').astype(str)


# Group Data

grouped = df.groupby(['Month', 'Category'])['Installs'].sum().reset_index()

pivot_df = grouped.pivot(
        index='Month',
        columns='Category',
        values='Installs'
    ).fillna(0)


# Cumulative Installs

cumulative_df = pivot_df.cumsum()

# Translate Legend Labels

translations = {
        'Travel & Local': 'Voyage et Local',
        'Productivity': 'Productividad',
        'Photography': '写真'
    }

cumulative_df.rename(columns=translations, inplace=True)


# Detect >25% MoM Growth

growth_df = pivot_df.pct_change()

# Any category growth > 25%
highlight_months = growth_df[(growth_df > 0.25).any(axis=1)].index

# Plot

fig, ax = plt.subplots(figsize=(14, 8))

colors = plt.cm.tab20.colors[:len(cumulative_df.columns)]

    # Base stacked area chart
ax.stackplot(
        cumulative_df.index,
        cumulative_df.T,
        labels=cumulative_df.columns,
        alpha=0.7,
        colors=colors
    )

# Highlight months with >25% growth
for month in highlight_months:
        ax.axvspan(month, month, color='red', alpha=0.25)

    # Labels and Styling

ax.set_title(
        "Cumulative Installs Over Time by Category",
        fontsize=16
    )

ax.set_xlabel("Month")
ax.set_ylabel("Cumulative Installs")

ax.legend(
        title="Categories",
        bbox_to_anchor=(1.05, 1),
        loc='upper left'
    )

plt.xticks(rotation=45)
plt.tight_layout()


# Time Restriction (4 PM to 6 PM IST)

ist = pytz.timezone('Asia/Kolkata')
current_hour = datetime.now(ist).hour

if 17 <= current_hour < 19:
    st.pyplot(fig)

else:
    st.warning(
        "This visualization is available only between 4 PM IST and 6 PM IST."
    )