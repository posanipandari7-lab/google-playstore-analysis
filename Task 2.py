import pandas as pd
import numpy as np
from datetime import datetime
import pytz
import plotly.express as px

df = pd.read_csv('Play Store Data.csv')



#clean Installs
df['Installs'] = df['Installs'].str.replace('[+,]', '', regex=True)
df['Installs'] = pd.to_numeric(df['Installs'], errors='coerce')

#filter installs
df = df[df['Installs']>1_000_000]

#remove unwanted categories
df = df[~df['Category'].str.startswith(('A','C','G','S'))]

#top 5 categories
top5 =(
     df.groupby('Category')['Installs']
     .sum()
     .nlargest(5)
     .index
)
#filter top5
df = df[df['Category'].isin(top5)]

#add Country column 
df['Country'] = 'india'

#aggregate data
map_data = df.groupby('Country')['Installs'].sum().reset_index()

#time condition
ist = pytz.timezone('Asia/kolkata')
current_time = datetime.now(ist).hour

if 18 <= current_time < 20:
    fig = px.choropleth(map_data,
                        locations="Country",
                        locationmode='country names',
                        color="Installs",
                        title="Global Installs")
    fig.show()
else:
    print("Map available only between 6 PM to 8 PM IST")
