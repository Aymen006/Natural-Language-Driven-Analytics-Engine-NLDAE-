"""Visualization helpers (placeholder).
Use plotly or matplotlib to create charts for the conversational responses.
"""
import plotly.express as px


def sample_timeseries(df, x_col, y_col):
    fig = px.line(df, x=x_col, y=y_col, title="Sample timeseries")
    return fig
