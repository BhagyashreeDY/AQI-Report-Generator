"""
Charts & Visualization Module
Plotly-based charts for the Streamlit dashboard
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

CATEGORY_COLOR_MAP = {
    "Good":         "#00c853",
    "Satisfactory": "#F9A825",
    "Moderate":     "#FF6F00",
    "Poor":         "#D32F2F",
    "Very Poor":    "#6A1B9A",
    "Severe":       "#4E0020",
    "No Data":      "#BDBDBD",
}

CATEGORY_ORDER = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe", "No Data"]


def aqi_gauge(aqi_value: float, city: str) -> go.Figure:
    """Speedometer-style AQI gauge."""
    color = "#00c853"
    if aqi_value > 400:   color = "#4E0020"
    elif aqi_value > 300: color = "#6A1B9A"
    elif aqi_value > 200: color = "#D32F2F"
    elif aqi_value > 100: color = "#FF6F00"
    elif aqi_value > 50:  color = "#F9A825"

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=aqi_value,
        title={"text": f"AQI — {city}", "font": {"size": 16}},
        gauge={
            "axis": {"range": [0, 500], "tickwidth": 1},
            "bar": {"color": color},
            "steps": [
                {"range": [0, 50],    "color": "#E8F5E9"},
                {"range": [50, 100],  "color": "#FFF9C4"},
                {"range": [100, 200], "color": "#FFE0B2"},
                {"range": [200, 300], "color": "#FFCDD2"},
                {"range": [300, 400], "color": "#E1BEE7"},
                {"range": [400, 500], "color": "#F8BBD0"},
            ],
            "threshold": {
                "line": {"color": "black", "width": 3},
                "thickness": 0.75,
                "value": aqi_value,
            },
        },
    ))
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=20),
                      paper_bgcolor="rgba(0,0,0,0)", font_color="#FAFAFA")
    return fig


def category_distribution_pie(df: pd.DataFrame) -> go.Figure:
    """Pie chart of AQI category distribution."""
    valid = df[df['Data_Available'] & df['AQI_numeric'].notna()]
    counts = valid['Category'].value_counts().reset_index()
    counts.columns = ['Category', 'Count']

    fig = px.pie(
        counts,
        names='Category',
        values='Count',
        color='Category',
        color_discrete_map=CATEGORY_COLOR_MAP,
        title="Station-wise AQI Category Distribution",
        hole=0.4,
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    fig.update_layout(
        height=350,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#FAFAFA",
        legend=dict(font=dict(color="#FAFAFA")),
    )
    return fig


def top_cities_bar(city_df: pd.DataFrame, n: int = 20) -> go.Figure:
    """Horizontal bar chart of top N most polluted cities."""
    top = city_df.head(n).sort_values('AQI_Mean')
    colors = [CATEGORY_COLOR_MAP.get(c, "#BDBDBD") for c in top['Category']]

    fig = go.Figure(go.Bar(
        x=top['AQI_Mean'],
        y=top['City'],
        orientation='h',
        marker_color=colors,
        text=top['AQI_Mean'].astype(str),
        textposition='outside',
        hovertemplate="<b>%{y}</b><br>AQI: %{x}<extra></extra>",
    ))
    fig.update_layout(
        title=f"Top {n} Most Polluted Cities (Mean AQI)",
        xaxis_title="Mean AQI",
        yaxis_title="City",
        height=max(350, n * 22),
        margin=dict(l=20, r=60, t=50, b=40),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#FAFAFA",
        xaxis=dict(gridcolor="#444"),
        yaxis=dict(gridcolor="#444"),
    )
    return fig


def state_heatmap(state_df: pd.DataFrame) -> go.Figure:
    """Bar chart of state-wise mean AQI."""
    colors = [CATEGORY_COLOR_MAP.get(c, "#BDBDBD") for c in state_df['Category']]

    fig = go.Figure(go.Bar(
        x=state_df['State'],
        y=state_df['AQI_Mean'],
        marker_color=colors,
        text=state_df['AQI_Mean'].astype(str),
        textposition='outside',
        hovertemplate="<b>%{x}</b><br>Mean AQI: %{y}<extra></extra>",
    ))
    fig.update_layout(
        title="State-wise Mean AQI Overview",
        xaxis_title="State",
        yaxis_title="Mean AQI",
        height=420,
        margin=dict(l=20, r=20, t=50, b=120),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#FAFAFA",
        xaxis=dict(tickangle=45, gridcolor="#444"),
        yaxis=dict(gridcolor="#444"),
    )
    return fig


def aqi_histogram(df: pd.DataFrame) -> go.Figure:
    """Distribution histogram of AQI values."""
    valid = df[df['Data_Available'] & df['AQI_numeric'].notna()]
    fig = px.histogram(
        valid,
        x='AQI_numeric',
        nbins=30,
        color_discrete_sequence=["#5C6BC0"],
        title="Distribution of AQI Values Across All Stations",
        labels={"AQI_numeric": "AQI Value"},
    )
    # Add colored region annotations
    shapes = [
        dict(type="rect", x0=0,   x1=50,  y0=0, y1=1, yref="paper", fillcolor="#00c853", opacity=0.08, line_width=0),
        dict(type="rect", x0=50,  x1=100, y0=0, y1=1, yref="paper", fillcolor="#F9A825", opacity=0.08, line_width=0),
        dict(type="rect", x0=100, x1=200, y0=0, y1=1, yref="paper", fillcolor="#FF6F00", opacity=0.08, line_width=0),
        dict(type="rect", x0=200, x1=300, y0=0, y1=1, yref="paper", fillcolor="#D32F2F", opacity=0.08, line_width=0),
        dict(type="rect", x0=300, x1=500, y0=0, y1=1, yref="paper", fillcolor="#6A1B9A", opacity=0.08, line_width=0),
    ]
    fig.update_layout(
        shapes=shapes,
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#FAFAFA",
        xaxis=dict(gridcolor="#444"),
        yaxis=dict(gridcolor="#444", title="Number of Stations"),
    )
    return fig


def category_count_bar(df: pd.DataFrame) -> go.Figure:
    """Category-wise station count bars."""
    valid = df[df['Data_Available'] & df['AQI_numeric'].notna()]
    counts = valid['Category'].value_counts().reindex(CATEGORY_ORDER, fill_value=0).reset_index()
    counts.columns = ['Category', 'Count']
    counts = counts[counts['Count'] > 0]

    colors = [CATEGORY_COLOR_MAP.get(c, "#BDBDBD") for c in counts['Category']]
    fig = go.Figure(go.Bar(
        x=counts['Category'],
        y=counts['Count'],
        marker_color=colors,
        text=counts['Count'],
        textposition='outside',
    ))
    fig.update_layout(
        title="Stations per AQI Category",
        height=320,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="#FAFAFA",
        xaxis=dict(gridcolor="#444"),
        yaxis=dict(gridcolor="#444"),
        margin=dict(l=20, r=20, t=50, b=40),
    )
    return fig
