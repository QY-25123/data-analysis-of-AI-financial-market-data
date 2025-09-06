#%% Library Import
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
import seaborn as sns
import matplotlib.ticker as mticker
from dash import dcc, html, Input, Output, Dash, dash_table
import plotly.graph_objects as go
from plotly.subplots import make_subplots
#%%
df_all = pd.read_csv("ai_finmarket.csv")
df_nona = df_all.dropna()

numeric_cols = ["R&D_Spending_USD_Mn", "AI_Revenue_USD_Mn", "AI_Revenue_Growth_%", "Stock_Impact_%"]
df = df_all
#%% Scatter matrix plot
fig = px.scatter_matrix(
    df,
    dimensions=numeric_cols,
    color="Company",  # Different companies get different colors
    hover_data=["Date", "Event"],  # Extra info when hovering
    title="Scatter Matrix of R&D, Revenue, Growth, and Stock Impact"
)

#%% Make it look nicer
fig.update_traces(diagonal_visible=False)  # hide histogram on diagonals
fig.update_layout(width=900, height=900)

fig.show()

important = ['R&D_Spending_USD_Mn', 'AI_Revenue_USD_Mn']

#%% Summary Statistics
print(f"Mean:\n {df_all.groupby('Company')[important].mean()}\n")
print(f"Max:\n {df_all.groupby('Company')[important].max()}\n")
print(f"Min:\n {df_all.groupby('Company')[important].min()}\n")

#%%
df = df_nona
x_col = important[0]; y_col = important[1]

fig = px.scatter(
    df,
    x=x_col,
    y=y_col,
    title="Amount of companies spending on R&D v.s The amount the companies generate",
    size_max=20,
)

fig.update_traces(marker=dict(size=8, line=dict(width=0.5, color="black")))
fig.show()

print(df.Event.value_counts())
pivot_t = df.pivot_table(values=important[1], index='Event', columns='Company', aggfunc='mean')
pivot_t

#%% Data
data = {
    "Company": ["OpenAI", "Google", "Meta"],
    "R&D Spending": [7.2496, 115.8886, 72.4153],
    "AI Revenue": [2.5904, 77.8808, 51.9085],
    "ROI": [0.3573, 0.6720, 0.7168],
}
df = pd.DataFrame(data)
sns.set_theme(style="white")

fig, ax1 = plt.subplots(figsize=(8.5, 5))
width = 0.43
x = range(len(df))

# Use yellow and orange for bars
bars1 = ax1.bar([i - width/2 for i in x], df["R&D Spending"],
                width=width, label="Average R&D Spending", color="gold")
bars2 = ax1.bar([i + width/2 for i in x], df["AI Revenue"],
                width=width, label="Average AI Revenue", color="darkorange")

ax1.set_xlabel("Company")
ax1.set_ylabel("Amount")
ax1.set_xticks(x)
ax1.set_xticklabels(df["Company"])
ax1.yaxis.set_major_locator(plt.MultipleLocator(20))  # ticks every 20 units
ax1.grid(which='major', axis='y', linestyle='--', color='gray')
ax1.legend(loc="upper left", frameon=False)

#%% Line for ROI
ax2 = ax1.twinx()
# sns.lineplot(x=x, y=df["ROI"], marker="o", color=sns.color_palette("Set1")[1],
#              linewidth=2, ax=ax2, label="ROI")
sns.lineplot(
    x=x, y=df["ROI"],
    marker="o", color="black",   # 🔴 set line to red
    linewidth=1.5, ax=ax2, label="ROI"
)
ax2.set_ylim(0.34, df["ROI"].max()*1.15)
ax2.set_ylabel("")
ax2.yaxis.set_major_locator(plt.MultipleLocator(0.1))
ax2.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))   # y-axis percentage
ax2.legend(loc="upper right", frameon=False)

#%% Annotate bars
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.annotate(f"{height:.2f}",
                     xy=(bar.get_x() + bar.get_width() / 2, height),
                     xytext=(0, 5), textcoords="offset points",
                     ha='center', va='bottom', fontsize=8)
#%% Annotate ROI line
# for i, val in enumerate(df["ROI"]):
#     ax2.annotate(f"{val*100:.0f}%",  # show percentage
#                  xy=(x[i], val), xytext=(0, 6),
#                  textcoords="offset points", ha="center",
#                  color=sns.color_palette("Set1")[1])
for i, val in enumerate(df["ROI"]):
    ax2.annotate(f"{val*100:.0f}%",  # show percentage
                 xy=(x[i], val), xytext=(0, 6),
                 textcoords="offset points", ha="center",
                 color="black")

plt.title("R&D Spending vs AI Revenue and ROI", fontsize=14, weight="bold")
plt.tight_layout()
plt.show()

#%%
fig = make_subplots(specs=[[{"secondary_y": True}]])

# Bars: R&D Spending
fig.add_trace(
    go.Bar(
        x=df["Company"],
        y=df["R&D Spending"],
        name="R&D Spending",
        marker=dict(line=dict(width=0.5, color="black")),
        hovertemplate="Company: %{x}<br>R&D Spending: %{y:.2f}<extra></extra>",
    ),
    secondary_y=False,
)

#%% Bars: AI Revenue
fig.add_trace(
    go.Bar(
        x=df["Company"],
        y=df["AI Revenue"],
        name="AI Revenue",
        marker=dict(line=dict(width=0.5, color="black")),
        hovertemplate="Company: %{x}<br>AI Revenue: %{y:.2f}<extra></extra>",
    ),
    secondary_y=False,
)

#%% Line: ROI (secondary axis)
fig.add_trace(
    go.Scatter(
        x=df["Company"],
        y=df["ROI"],
        name="ROI",
        mode="lines+markers",
        line=dict(width=2),
        marker=dict(size=8),
        hovertemplate="Company: %{x}<br>ROI: %{y:.2f}<extra></extra>",
    ),
    secondary_y=True,
)

#%% ---- Layout / Styling ----
fig.update_layout(
    title=dict(text="R&D Spending vs AI Revenue and ROI", x=0.5),
    barmode="group",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5),
    margin=dict(l=60, r=60, t=70, b=40),
    template="plotly_white",
)

fig.update_xaxes(title_text="Company")

# Left y-axis for amounts
fig.update_yaxes(title_text="Amount (USD Mn)", secondary_y=False, showgrid=True)

# Right y-axis for ROI
fig.update_yaxes(title_text="ROI", secondary_y=True, showgrid=False)

#%% ---- Value labels on bars ----
for col, name in [("R&D Spending", "R&D Spending"), ("AI Revenue", "AI Revenue")]:
    for x, y in zip(df["Company"], df[col]):
        fig.add_annotation(
            x=x, y=y,
            text=f"{y:.2f}",
            showarrow=False,
            yshift=8,
            font=dict(size=10),
            # Anchor to the correct axis (left y-axis)
            xref="x", yref="y"
        )

#%% ---- Value labels on ROI points (secondary axis) ----
for x, y in zip(df["Company"], df["ROI"]):
    fig.add_annotation(
        x=x, y=y,
        text=f"{y:.2f}",
        showarrow=False,
        yshift=10,
        font=dict(size=10, color="#1f77b4"),  # optional color tweak
        xref="x", yref="y2"  # refer to secondary y-axis
    )

fig.show()

df = df_all.copy()
df["Stock_Impact_%"] = pd.to_numeric(df["Stock_Impact_%"], errors="coerce")


print("Event classification")
event_all = df["Event"].value_counts()
print(event_all)

event_group_avg_all = (
    df.groupby("Event")["Stock_Impact_%"]
      .mean()
      .sort_values(ascending=True)
)

print("Event classification (Top 7)：")
event_top7 = df["Event"].value_counts().head(7)
print(event_top7)

event_group_avg = (
    df.groupby("Event")["Stock_Impact_%"]
      .mean()
      .sort_values(ascending=True)
      .head(7)
)
print("\nEvent mean Stock Impact：")
print(event_group_avg_all)
print("\nEvent mean Stock Impact (Top 7)：")
print(event_group_avg)
nan_event_mean = df.loc[df["Event"].isna(), "Stock_Impact_%"].mean()
event_happen_mean = df.loc[df["Event"].notna(), "Stock_Impact_%"].mean()
print("\nMean Stock Impact when Event is NaN:", nan_event_mean)
print("Mean Stock Impact when Event happens (any type):", event_happen_mean)

#%%
event_group_avg = (
    df.groupby("Event")["Stock_Impact_%"]
      .mean()
      .reset_index()
      .sort_values("Stock_Impact_%", ascending=True)
      .head(7)
)

plt.figure(figsize=(8, 5))
plt.bar(event_group_avg["Event"], event_group_avg["Stock_Impact_%"])
plt.xticks(rotation=45, ha="right")
plt.xlabel("Event Type")
plt.ylabel("Average Stock Impact (%)")
plt.title("Average Stock Impact by Event Type")
plt.tight_layout()
plt.show()

#%% high R&D and positive AI Growth
df = df_all.copy()
rd_median = df["R&D_Spending_USD_Mn"].median()

mask = (df["R&D_Spending_USD_Mn"] > rd_median) & (df["AI_Revenue_Growth_%"] > 0)
filtered_df = df[mask]

print("high R&D spending & positive AI Revenue Growth：", filtered_df.shape[0])
print(filtered_df[["Date", "Company", "R&D_Spending_USD_Mn", "AI_Revenue_Growth_%", "Stock_Impact_%", "Event"]].head())

avg_stock_impact = filtered_df["Stock_Impact_%"].mean()
avg_all = df["Stock_Impact_%"].mean()

print("high R&D spending & positive AI Growth：", avg_stock_impact)
print("all stock impact：", avg_all)

#%% high R&D spending and event is not na
df = df_all.copy()

df["R&D_Spending_USD_Mn"] = pd.to_numeric(df["R&D_Spending_USD_Mn"], errors="coerce")
df["Stock_Impact_%"] = pd.to_numeric(df["Stock_Impact_%"], errors="coerce")

rd_median = df["R&D_Spending_USD_Mn"].median()
mask = (df["R&D_Spending_USD_Mn"] > rd_median) & (df["Event"].notna())

subset = df[mask]
others  = df[~mask]

mean_subset = subset["Stock_Impact_%"].mean()
mean_others = others["Stock_Impact_%"].mean()
n_subset    = subset["Stock_Impact_%"].notna().sum()
n_others    = others["Stock_Impact_%"].notna().sum()
delta       = mean_subset - mean_others

print(f"R&D median (USD Mn): {rd_median:.4g}")
print(f"[High R&D & Has Event] n={n_subset}, mean Stock_Impact_% = {mean_subset:.4g}")
print(f"[Others] n={n_others}, mean Stock_Impact_% = {mean_others:.4g}")
print(f"Difference (subset - others): {delta:.4g} percentage points")

#%%
external_stylesheets = [
    "https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css",
    "https://fonts.googleapis.com/css?family=Roboto:400,700&display=swap"
]

app = Dash(__name__, external_stylesheets=external_stylesheets)

financial_attributes = ["R&D_Spending_USD_Mn", "AI_Revenue_USD_Mn", "AI_Revenue_Growth_%", "Stock_Impact_%"]

company_options = [{'label': comp, 'value': comp} for comp in df['Company'].unique()]

company_color_map = {
    "OpenAI": "#1f77b4",
    "Google": "#FFD700",
    "Meta":   "#2ca02c"
}

def get_company_color_sequence(companies):
    color_seq = []
    for comp in companies:
        color_seq.append(company_color_map.get(comp, None))
    return [c for c in color_seq if c is not None] if any(color_seq) else None

app.layout = html.Div([
    html.Div([
        html.H2("AI Financial Market Interactive Dashboard", className="mb-4", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 700, "color": "#2c3e50"}),
        html.Div([
            html.Label("X Axis:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500}),
            dcc.Dropdown(id='x-axis', options=[{'label': col.replace('_', ' ').replace('%', ' (%)').replace('USD Mn', ' (USD Mn)'), 'value': col} for col in financial_attributes], value="R&D_Spending_USD_Mn", className="mb-2"),
            html.Label("Y Axis:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500}),
            dcc.Dropdown(id='y-axis', options=[{'label': col.replace('_', ' ').replace('%', ' (%)').replace('USD Mn', ' (USD Mn)'), 'value': col} for col in financial_attributes], value="AI_Revenue_USD_Mn", className="mb-2"),
            html.Label("Companies:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500, "marginTop": "10px"}),
            dcc.Dropdown(
                id='scatter-company',
                options=company_options,
                value=[comp['value'] for comp in company_options],
                multi=True,
                className="mb-2"
            ),
        ], className="col-md-6 col-lg-4"),
        html.Div([
            dcc.Graph(id='scatter-plot', style={"height": "400px"})
        ], className="col-md-6 col-lg-8"),
    ], className="row g-4 align-items-center mb-5"),
    html.Hr(),
    html.Div([
        html.H3("Distribution Analysis", className="mb-3", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 700, "color": "#2c3e50"}),
        html.Div([
            html.Label("Attribute:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500}),
            dcc.Dropdown(
                id='violin-y',
                options=[{'label': col.replace('_', ' ').replace('%', ' (%)').replace('USD Mn', ' (USD Mn)'), 'value': col} for col in financial_attributes],
                value="Stock_Impact_%",
                className="mb-2"
            ),
            html.Label("Companies:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500, "marginTop": "10px"}),
            dcc.Dropdown(
                id='violin-company',
                options=company_options,
                value=[comp['value'] for comp in company_options],
                multi=True,
                className="mb-2"
            ),
        ], className="col-md-6 col-lg-4"),
        html.Div([
            dcc.Graph(id='violin-plot', style={"height": "400px"})
        ], className="col-md-6 col-lg-8"),
    ], className="row g-4 align-items-center"),
    html.Hr(),
    html.Div([
        html.H3("Time Series Analysis", className="mb-3", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 700, "color": "#2c3e50"}),
        html.Div([
            html.Label("Attribute:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500}),
            dcc.Dropdown(
                id='time-series-attribute',
                options=[{'label': col.replace('_', ' ').replace('%', ' (%)').replace('USD Mn', ' (USD Mn)'), 'value': col} for col in financial_attributes],
                value="AI_Revenue_USD_Mn",
                className="mb-2"
            ),
            html.Label("Companies:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500, "marginTop": "10px"}),
            dcc.Dropdown(
                id='time-series-company',
                options=company_options,
                value=[comp['value'] for comp in company_options],
                multi=True,
                className="mb-2"
            ),
        ], className="col-md-6 col-lg-4"),
        html.Div([
            dcc.Graph(id='time-series-plot', style={"height": "400px"})
        ], className="col-md-6 col-lg-8"),
    ], className="row g-4 align-items-center"),
    html.Hr(),
    html.Div([
        html.H3("Company News Events", className="mb-3", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 700, "color": "#2c3e50"}),
        html.Div([
            html.Label("Select Company:", style={"fontFamily": "Roboto, sans-serif", "fontWeight": 500}),
            dcc.Dropdown(
                id='news-company-dropdown',
                options=company_options,
                value=df['Company'].unique()[0],
                className="mb-3"
            ),
            dash_table.DataTable(
                id='news-table',
                columns=[
                    {"name": "Date", "id": "Date"},
                    {"name": "Event", "id": "Event"}
                ],
                data=[],
                style_table={'overflowX': 'auto'},
                style_cell={
                    'fontFamily': 'Roboto, sans-serif',
                    'fontSize': '15px',
                    'whiteSpace': 'normal',
                    'height': 'auto',
                    'textAlign': 'left'
                },
                style_header={
                    'backgroundColor': '#e9ecef',
                    'fontWeight': 'bold'
                },
                style_data_conditional=[
                    {
                        'if': {'row_index': 'odd'},
                        'backgroundColor': '#f8f9fa'
                    }
                ],
                page_size=10
            ),
            html.Div(id='news-table-message', style={"marginTop": "10px", "color": "#888"})
        ], className="col-md-8 col-lg-6"),
    ], className="row g-4 align-items-center"),
], style={"fontFamily": "Roboto, sans-serif", "backgroundColor": "#f8f9fa", "padding": "32px"})

@app.callback(
    Output('scatter-plot', 'figure'),
    Input('x-axis', 'value'),
    Input('y-axis', 'value'),
    Input('scatter-company', 'value')
)
def update_scatter(x, y, companies):
    if not companies:
        fig = px.scatter(title="No companies selected")
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig
    filtered_df = df[df['Company'].isin(companies)]
    color_discrete_map = {k: v for k, v in company_color_map.items() if k in filtered_df['Company'].unique()}
    fig = px.scatter(
        filtered_df,
        x=x,
        y=y,
        color="Company",
        template="simple_white",
        title=f"{y.replace('_', ' ')} vs {x.replace('_', ' ')}",
        color_discrete_map=color_discrete_map if color_discrete_map else None
    )
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    return fig

@app.callback(
    Output('violin-plot', 'figure'),
    Input('violin-y', 'value'),
    Input('violin-company', 'value')
)
def update_violin(y, companies):
    if not companies:
        fig = px.violin(title="No companies selected")
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig
    filtered_df = df[df['Company'].isin(companies)]
    color_discrete_map = {k: v for k, v in company_color_map.items() if k in filtered_df['Company'].unique()}
    fig = px.violin(
        filtered_df,
        y=y,
        x="Company",
        color="Company",
        box=True,
        points="all",
        template="simple_white",
        title=f"Distribution of {y.replace('_', ' ')}",
        color_discrete_map=color_discrete_map if color_discrete_map else None
    )
    fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
    return fig

@app.callback(
    Output('time-series-plot', 'figure'),
    Input('time-series-attribute', 'value'),
    Input('time-series-company', 'value')
)
def update_time_series(attribute, companies):
    if not companies:
        fig = px.line(title="No companies selected")
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig
    filtered_df = df[df['Company'].isin(companies)].copy()
    if 'Date' in filtered_df.columns:
        filtered_df['Date'] = pd.to_datetime(filtered_df['Date'])
        filtered_df = filtered_df.sort_values(['Company', 'Date'])
        color_discrete_map = {k: v for k, v in company_color_map.items() if k in filtered_df['Company'].unique()}
        fig = px.line(
            filtered_df,
            x='Date',
            y=attribute,
            color="Company",
            title=f"{attribute.replace('_', ' ')} Over Time",
            template="simple_white",
            color_discrete_map=color_discrete_map if color_discrete_map else None
        )
        fig.update_layout(margin=dict(l=20, r=20, t=40, b=20))
        return fig
    return px.line(title="No Date data available")

@app.callback(
    [Output('news-table', 'data'),
     Output('news-table-message', 'children')],
    [Input('news-company-dropdown', 'value')]
)
def update_news_table(company):
    if 'Event' in df.columns and 'Date' in df.columns:
        event_df = df[(df['Company'] == company) & (df['Event'].notnull()) & (df['Event'].astype(str).str.strip() != '')][['Date', 'Event']]
        if not event_df.empty:
            event_df = event_df.sort_values('Date')
            return event_df.to_dict('records'), ""
        return [], f"No news events available for {company}."
    if 'Event' in df.columns:
        event_df = df[(df['Company'] == company) & (df['Event'].notnull()) & (df['Event'].astype(str).str.strip() != '')][['Event']]
        if not event_df.empty:
            event_df['Date'] = ""
            event_df = event_df[['Date', 'Event']]
            return event_df.to_dict('records'), ""
        return [], f"No news events available for {company}."
    return [], "No 'Event' column found in the dataframe."

app.run_server()
print("Dash app running at http://127.0.0.1:8050/")