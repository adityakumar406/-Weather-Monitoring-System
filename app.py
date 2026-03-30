import os
import requests
from datetime import datetime
from flask import Flask, render_template, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'fallback-secret-key')

# OpenWeatherMap API configuration
API_KEY = os.getenv('OPENWEATHER_API_KEY')
BASE_URL = "https://api.openweathermap.org/data/2.5"

# Store weather data in memory (for demo - use database in production)
weather_history = []

def get_weather_data(city, units='metric'):
    """Fetch current weather data from OpenWeatherMap"""
    try:
        if not API_KEY:
            raise ValueError("API key not found. Set OPENWEATHER_API_KEY in .env")

        # Get city coordinates
        geo_url = f"https://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
        geo_response = requests.get(geo_url)
        geo_response.raise_for_status()
        geo_data = geo_response.json()

        if not geo_data:
            return None

        lat, lon = geo_data[0]['lat'], geo_data[0]['lon']

        # Get current weather
        weather_url = f"{BASE_URL}/weather?lat={lat}&lon={lon}&appid={API_KEY}&units={units}"
        weather_response = requests.get(weather_url)
        weather_response.raise_for_status()
        current_data = weather_response.json()

        # Get 5-day forecast
        forecast_url = f"{BASE_URL}/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units={units}"
        forecast_response = requests.get(forecast_url)
        forecast_response.raise_for_status()
        forecast_data = forecast_response.json()

        return {
            'current': current_data,
            'forecast': forecast_data
        }

    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None

def save_weather_data(city, data):
    """Save weather data to memory"""
    timestamp = datetime.now().isoformat()
    weather_entry = {
        'city': city,
        'timestamp': timestamp,
        'data': data
    }

    weather_history.append(weather_entry)

    # Keep only last 50 entries
    if len(weather_history) > 50:
        weather_history.pop(0)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', weather_data=weather_history)

@app.route('/api/weather/<city>')
def get_weather(city):
    """API endpoint to get weather data"""
    data = get_weather_data(city)

    if data:
        save_weather_data(city, data)
        return jsonify(data)

    return jsonify({'error': 'City not found'}), 404

@app.route('/api/history')
def get_history():
    """API endpoint for historical data"""
    return jsonify(weather_history[-24:])  # Last 24 entries

if __name__ == '__main__':
    app.run(debug=True)