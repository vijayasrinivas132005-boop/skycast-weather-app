"""
╔══════════════════════════════════════════════════════════╗
║              SKYCAST WEATHER PLATFORM                    ║
║           Flask Backend Application                      ║
╚══════════════════════════════════════════════════════════╝
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from utils.weather_service import WeatherService
from utils.background_selector import BackgroundSelector
from utils.analytics import WeatherAnalytics
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'skycast_weather_intelligence_2024_secure_key'

# Initialize services
weather_service = WeatherService()
bg_selector = BackgroundSelector()
analytics = WeatherAnalytics()


@app.route('/')
def index():
    """Landing page with preview weather cards"""
    try:
        # Preview cities for landing page
        preview_cities = ['London', 'New York', 'Tokyo', 'Bangalore']
        preview_weather = []
        
        for city in preview_cities:
            weather = weather_service.get_current_weather(city)
            if weather:
                preview_weather.append(weather)
        
        return render_template('index.html', preview_weather=preview_weather)
    except Exception as e:
        print(f"Error in index route: {e}")
        return render_template('index.html', preview_weather=[])


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page with authentication"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Simple authentication (in production, use proper auth)
        if email and password:
            session['user'] = email
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
    
    return render_template('login.html')


@app.route('/dashboard')
def dashboard():
    """Main weather dashboard"""
    # Get city from query params or use default
    city = request.args.get('city', 'London')
    
    try:
        # Fetch comprehensive weather data
        current_weather = weather_service.get_current_weather(city)
        hourly_forecast = weather_service.get_hourly_forecast(city)
        daily_forecast = weather_service.get_daily_forecast(city)
        air_quality = weather_service.get_air_quality(city)
        
        if current_weather:
            # Select appropriate background
            background = bg_selector.get_background(current_weather['condition'])
            
            return render_template(
                'dashboard.html',
                weather=current_weather,
                hourly=hourly_forecast,
                daily=daily_forecast,
                air_quality=air_quality,
                background=background,
                city=city
            )
        else:
            return "Error fetching weather data", 500
    except Exception as e:
        print(f"Error in dashboard: {e}")
        return "Service unavailable", 500


@app.route('/forecast')
def forecast():
    """7-day detailed forecast page"""
    city = request.args.get('city', 'London')
    
    try:
        current_weather = weather_service.get_current_weather(city)
        daily_forecast = weather_service.get_daily_forecast(city)
        hourly_forecast = weather_service.get_hourly_forecast(city)
        
        if current_weather and daily_forecast:
            background = bg_selector.get_background(current_weather['condition'])
            
            return render_template(
                'forecast.html',
                weather=current_weather,
                daily=daily_forecast,
                hourly=hourly_forecast,
                background=background,
                city=city
            )
        else:
            return "Error fetching forecast data", 500
    except Exception as e:
        print(f"Error in forecast: {e}")
        return "Service unavailable", 500


@app.route('/alerts')
def alerts():
    """Weather alerts and warnings page"""
    city = request.args.get('city', 'London')
    
    try:
        current_weather = weather_service.get_current_weather(city)
        alerts_data = weather_service.get_weather_alerts(city)
        
        if current_weather:
            background = bg_selector.get_background(current_weather['condition'])
            
            return render_template(
                'alerts.html',
                weather=current_weather,
                alerts=alerts_data,
                background=background,
                city=city
            )
        else:
            return "Error fetching alerts", 500
    except Exception as e:
        print(f"Error in alerts: {e}")
        return "Service unavailable", 500


@app.route('/analytics')
def analytics_page():
    """Weather analytics and trends page"""
    city = request.args.get('city', 'London')
    
    try:
        current_weather = weather_service.get_current_weather(city)
        hourly_forecast = weather_service.get_hourly_forecast(city)
        daily_forecast = weather_service.get_daily_forecast(city)
        
        if current_weather and hourly_forecast:
            # Generate analytics
            trends = analytics.generate_trends(hourly_forecast, daily_forecast)
            background = bg_selector.get_background(current_weather['condition'])
            
            return render_template(
                'analytics.html',
                weather=current_weather,
                trends=trends,
                background=background,
                city=city
            )
        else:
            return "Error generating analytics", 500
    except Exception as e:
        print(f"Error in analytics: {e}")
        return "Service unavailable", 500


@app.route('/search')
def search():
    """Search for city weather"""
    city = request.form.get('city') or request.args.get('city', 'London')
    return redirect(url_for('dashboard', city=city))


@app.route('/api/weather/<city>')
def api_weather(city):
    """API endpoint for weather data"""
    try:
        weather = weather_service.get_current_weather(city)
        if weather:
            return jsonify(weather)
        else:
            return jsonify({'error': 'City not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('index'))


if __name__ == '__main__':
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║              🌤️  SKYCAST ACTIVATED  🌤️                  ║
    ║                                                          ║
    ║         Smart Weather Forecasting Platform              ║
    ║              Real-Time Intelligence                      ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    
    🌍 Application URL: http://127.0.0.1:5000
    🔍 Weather Service: ACTIVE
    📊 Analytics Engine: ENABLED
    🛡️ API Integration: READY
    
    Press Ctrl+C to stop the server
    """)
    
    app.run(debug=True, host='127.0.0.1', port=5000)
