"""Weather widgets utility"""
import streamlit as st

def display_weather_widget(location):
    """Display weather widget"""
    st.info("Weather data for: " + str(location))

def get_weather_forecast(location):
    """Get weather forecast"""
    return {"temp": 25, "humidity": 70}
