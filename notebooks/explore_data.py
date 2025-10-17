import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# %% Load the dataset
df = pd.read_csv(
    'data/data.csv',
    parse_dates=['timestamp_utc', 'availability_timestamp'],
)

df = df.sort_values(by='timestamp_utc')
df

# %% Unique values in each availability column
vals = [
    *df['details_large'].unique().tolist(),
    *df['details_medium'].unique().tolist(),
    *df['details_small'].unique().tolist(),
]
unique_vals = set(vals)
unique_vals

df.melt(
    value_vars=['details_small', 'details_medium', 'details_large'],
    var_name='size',
    value_name='availbility',
)

# %% Overall counts
fig, ax = plt.subplots()
sns.countplot(
    data=df.melt(
        value_vars=['details_small', 'details_medium', 'details_large'],
        var_name='size',
        value_name='availbility',
    ),
    x='size',
    hue='availbility',
    ax=ax,
)

fig.show()

# %% Plot availability over time
# encode availability as numeric
availability_map = {
    'VERY_LOW': 0,
    'LOW': 1,
    'NORMAL': 2,
}
df['details_small_num'] = df['details_small'].map(availability_map)
df['details_medium_num'] = df['details_medium'].map(availability_map)
df['details_large_num'] = df['details_large'].map(availability_map)

fig, ax = plt.subplots(figsize=(15, 5))
sns.lineplot(
    data=df.melt(
        id_vars=['timestamp_utc'],
        value_vars=['details_small_num', 'details_medium_num', 'details_large_num'],
        value_name='availability_num',
    ),
    x='timestamp_utc',
    y='availability_num',
    hue='variable',
    ax=ax,
)

fig.show()
