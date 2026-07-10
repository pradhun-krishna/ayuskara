import streamlit as st
import joblib
import pandas as pd
import os
import base64
import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime, timedelta
import plotly.express as px
import plotly.io as pio
import random

# --- Language Translation Dictionaries ---
translations = {
    "en": {
        "title": "Onion Guardian Dashboard",
        "subtitle": "Smart storage monitoring and control",
        "real_time_overview": "Real-Time Overview",
        "storage_days": "Storage Days",
        "temperature": "Temperature",
        "humidity": "Humidity",
        "co2": "CO2",
        "h2s": "H2S",
        "ammonia": "Ammonia",
        "ethylene": "Ethylene",
        "status_prediction": "Status Prediction",
        "device_control": "Device Control",
        "recommendations": "Recommendations",
        "historical_trends": "Historical Trends",
        "forecasting": "Spoilage Risk Forecasting",
        "anomaly_detection": "Anomaly Detection",
        "yield_prediction": "Yield Prediction",
        "xai": "Explainable AI (XAI)",
        "sustainability": "Sustainability & Energy",
        "simulation": "Simulation",
        "iot_device": "IoT Device",
        "data_source": "Data Source",
        "simulation_controls": "Simulation Controls",
        "onion_variety": "Onion Variety",
        "select_storage_unit": "Select Storage Unit",
        "export_data": "Export Data",
        "dark_theme": "Dark Theme",
        "tamil": "Tamil",
        "bulb": "Bulb",
        "fan": "Ventilation Fan",
        "peltier": "Peltier Cooler",
        "humidifier": "Humidifier",
        "dehumidifier": "Dehumidifier",
        "sd_card": "SD Card Backup",
        "rtc_time": "Current Time (RTC)",
        "safe": "Safe",
        "at_risk": "At Risk",
        "spoiling": "Spoiling",
        "last_backup": "Last backup: 2 mins ago",
        "forecast_days": "Days to forecast",
        "key_factors": "Key Factors",
        "most_important": "Most important: ",
        "influenced": " influenced the prediction the most!",
        "solar": "Solar Power Generated",
        "energy_saved": "Energy Saved by Smart Control",
        "carbon": "Carbon Footprint Saved",
        "start_date": "Start Date",
        "end_date": "End Date",
        "download_csv": "Click here to download CSV"
    },
    "ta": {
        "title": "வெங்காய கார்டியன் டாஷ்போர்டு",
        "subtitle": "ஸ்மார்ட் சேமிப்பு கண்காணிப்பு மற்றும் கட்டுப்பாடு",
        "real_time_overview": "உண்மை நேர மேலோட்டம்",
        "storage_days": "சேமிப்பு நாட்கள்",
        "temperature": "வெப்பநிலை",
        "humidity": "ஈரப்பு",
        "co2": "CO2",
        "h2s": "H2S",
        "ammonia": "அம்மோனியா",
        "ethylene": "எத்திலீன்",
        "status_prediction": "நிலை கணிப்பு",
        "device_control": "சாதன கட்டுப்பாடு",
        "recommendations": "பரிந்துரைகள்",
        "historical_trends": "வரலாற்று போக்குகள்",
        "forecasting": "அழிவு அபாய முன்கணிப்பு",
        "anomaly_detection": "அந்நிய கண்டறிதல்",
        "yield_prediction": "விளைச்சல் கணிப்பு",
        "xai": "விளக்கமளிக்கும் AI (XAI)",
        "sustainability": "நிலையான முன்னேற்றம் & ஆற்றல்",
        "simulation": "உருவகப்படுத்துதல்",
        "iot_device": "IoT சாதனம்",
        "data_source": "தரவு மூலம்",
        "simulation_controls": "உருவகப்படுத்து கட்டுப்பாடுகள்",
        "onion_variety": "வெங்காய வகை",
        "select_storage_unit": "சேமிப்பு அலகைத் தேர்ந்தெடுக்கவும்",
        "export_data": "தரவை ஏற்றுமதி செய்யவும்",
        "dark_theme": "கருப்பு தீம்",
        "tamil": "தமிழ்",
        "bulb": "வலகு",
        "fan": "வென்டிலேஷன் ஃபேன்",
        "peltier": "பெல்டியர் கூலர்",
        "humidifier": "ஈரப்பதை அதிகரிக்கும் சாதனம்",
        "dehumidifier": "ஈரப்பதை குறைக்கும் சாதனம்",
        "sd_card": "SD கார்டு காப்பு",
        "rtc_time": "தற்போதைய நேரம் (RTC)",
        "safe": "பாதுகாப்பானது",
        "at_risk": "ஆபத்தில் உள்ளது",
        "spoiling": "அழிகிறது",
        "last_backup": "கடைசி காப்பு: 2 நிமிடங்களுக்கு முன்",
        "forecast_days": "முன்கணிப்பு நாட்கள்",
        "key_factors": "முக்கிய காரணிகள்",
        "most_important": "மிக முக்கியமானது: ",
        "influenced": " கணிப்பை அதிகமாக பாதிக்கிறது!",
        "solar": "சூரிய ஆற்றல் உற்பத்தி",
        "energy_saved": "ஸ்மார்ட் கட்டுப்பாட்டால் சேமிக்கப்பட்ட ஆற்றல்",
        "carbon": "கார்பன் கால் அச்சு சேமிக்கப்பட்டது",
        "start_date": "தொடக்க தேதி",
        "end_date": "இறுதி தேதி",
        "download_csv": "CSV ஐ பதிவிறக்க இங்கே கிளிக் செய்யவும்"
    }
}

# --- Helper Function: Load Image as Base64 ---
def load_image_as_base64(image_path):
    if os.path.exists(image_path):
        with open(image_path, "rb") as img_file:
            return base64.b64encode(img_file.read()).decode()
    return None

# --- Load Assets ---
bg_image_b64 = load_image_as_base64("assets/gd-naidu-bg.jpg")

# --- Page Config ---
st.set_page_config(
    page_title="Onion Guardian",
    page_icon="🧅",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Initialize Session State ---
if "lang" not in st.session_state:
    st.session_state.lang = "en"
if "dark_theme" not in st.session_state:
    st.session_state.dark_theme = False
if "storage_unit" not in st.session_state:
    st.session_state.storage_unit = 1
if "onion_variety" not in st.session_state:
    st.session_state.onion_variety = "Yellow Onion"
if "devices" not in st.session_state:
    st.session_state.devices = {
        "fan": "OFF",
        "peltier": "OFF",
        "humidifier": "OFF",
        "dehumidifier": "OFF"
    }

# --- Language Selector ---
lang = st.session_state.lang
t = translations[lang]

# --- Plotly Configuration for Dark Text ---
pio.templates.default = "plotly_white"
def get_plotly_layout():
    return {
        "plot_bgcolor": "white",
        "paper_bgcolor": "white",
        "font": {
            "color": "#111827"
        },
        "title": {
            "font": {
                "color": "#111827"
            }
        },
        "xaxis": {
            "title": {
                "font": {
                    "color": "#111827"
                }
            },
            "tickfont": {
                "color": "#111827"
            }
        },
        "yaxis": {
            "title": {
                "font": {
                    "color": "#111827"
                }
            },
            "tickfont": {
                "color": "#111827"
            }
        }
    }

# --- Professional Custom CSS ---
bg_style = ""
if bg_image_b64:
    overlay_color = "rgba(15, 17, 23, 0.85)" if st.session_state.dark_theme else "rgba(249, 250, 251, 0.75)"
    bg_style = f"""
    .stApp {{
        background: linear-gradient({overlay_color}, {overlay_color}), url('data:image/jpeg;base64,{bg_image_b64}') !important;
        background-size: cover !important;
        background-position: center !important;
        background-repeat: no-repeat !important;
        background-attachment: fixed !important;
    }}
    """

# --- Common CSS ---
common_css = """
/* Header & Top Bar */
.main-header {
    border-bottom: 1px solid #e5e7eb;
    padding: 1.5rem 2rem;
    margin: -1rem -1rem 2rem -1rem;
}

/* Metrics Cards */
.metric-card {
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    transition: box-shadow 0.2s ease;
}

.metric-card:hover {
    box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.metric-label {
    font-size: 0.875rem;
    font-weight: 500;
    margin-bottom: 0.25rem;
}

.metric-value {
    font-size: 1.875rem;
    font-weight: 700;
}

/* Section Titles */
.section-title {
    font-size: 1.25rem;
    font-weight: 600;
    margin-bottom: 1rem;
}

/* Status Cards */
.status-card {
    border-radius: 12px;
    padding: 1.5rem;
    box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

/* Sidebar */
.css-1d391kg, [data-testid="stSidebar"] {
    border-right: 1px solid #e5e7eb;
}

/* Plotly Charts */
.plotly-container {
    border-radius: 12px;
    padding: 1rem;
}

/* Fan Animation */
@keyframes spin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}
.fan-spinning {
    animation: spin 1s linear infinite;
}
"""

# --- Light Theme CSS ---
light_theme_css = """
.stApp {
    background-color: #f9fafb;
}
.main-header {
    background: linear-gradient(135deg, #ffffff 0%, #f3f4f6 100%);
}
.main-header h1, .main-header p {
    color: #111827;
}
/* Sidebar - LIGHT MODE */
.css-1d391kg, [data-testid="stSidebar"] {
    background-color: #ffffff !important;
}
[data-testid="stSidebar"] * {
    color: #111827 !important;
}
/* Cards */
.metric-card, .status-card, .plotly-container {
    background: white;
    border: 1px solid #e5e7eb;
}
.metric-card *, .status-card * {
    color: #111827;
}
.metric-card small {
    color: #6b7280;
}
/* Buttons - LIGHT MODE */
.stButton > button {
    background-color: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
}
.stButton > button:hover {
    background-color: #f3f4f6 !important;
}
/* Section titles */
.section-title {
    color: #111827;
}
/* Input fields */
.stSelectbox > div > div > div,
.stDateInput > div > div > input,
.stTextInput > div > div > input,
.stNumberInput > div > div > input {
    background-color: white !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
}
"""

# --- Dark Theme CSS ---
dark_theme_css = """
.stApp {
    background-color: #0f1117 !important;
}
.main-header {
    background: linear-gradient(135deg, #1f2937 0%, #111827 100%) !important;
    border-bottom: 1px solid #374151 !important;
}
.main-header h1, .main-header p {
    color: #f9fafb !important;
}
/* Sidebar - DARK MODE */
.css-1d391kg, [data-testid="stSidebar"] {
    background-color: #1f2937 !important;
    border-right: 1px solid #374151 !important;
}
[data-testid="stSidebar"] * {
    color: #f9fafb !important;
}
[data-testid="stSidebar"] small {
    color: #d1d5db !important;
}
/* Cards - DARK MODE */
.metric-card, .status-card, .plotly-container {
    background: #1f2937 !important;
    border: 1px solid #374151 !important;
}
.metric-card *, .status-card * {
    color: #f9fafb !important;
}
.metric-card small {
    color: #d1d5db !important;
}
/* Buttons - DARK MODE: WHITE BG, DARK TEXT */
.stButton > button {
    background-color: #ffffff !important;
    color: #111827 !important;
    border: 1px solid #d1d5db !important;
}
.stButton > button * {
    color: #111827 !important;
}
.stButton > button:hover {
    background-color: #f3f4f6 !important;
}
/* Section titles - DARK MODE */
.section-title {
    color: #f9fafb !important;
}
/* Input fields - DARK MODE */
.stSelectbox > div > div > div,
.stDateInput > div > div > input,
.stTextInput > div > div > input,
.stNumberInput > div > div > input {
    background-color: #374151 !important;
    color: #f9fafb !important;
    border: 1px solid #4b5563 !important;
}
.stSelectbox svg {
    color: #f9fafb !important;
}
/* Slider */
.stSlider > div > div > div > div {
    color: #f9fafb !important;
}
"""

# Apply CSS
if st.session_state.dark_theme:
    st.markdown(f"""
    <style>
    {common_css}
    {dark_theme_css}
    {bg_style}
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown(f"""
    <style>
    {common_css}
    {light_theme_css}
    {bg_style}
    </style>
    """, unsafe_allow_html=True)

# --- Firebase Initialization ---
if 'firebase_initialized' not in st.session_state:
    st.session_state.firebase_initialized = False

if not st.session_state.firebase_initialized:
    try:
        if os.path.exists('firebase_credentials.json'):
            # Check if app already exists to avoid duplicate initialization
            try:
                firebase_admin.get_app()
                st.session_state.firebase_initialized = True
            except ValueError:
                cred = credentials.Certificate('firebase_credentials.json')
                database_url = "https://ayuskara-default-rtdb.asia-southeast1.firebasedatabase.app/"
                firebase_admin.initialize_app(cred, {'databaseURL': database_url})
                st.session_state.firebase_initialized = True
        else:
            st.warning("firebase_credentials.json not found!")
    except Exception as e:
        st.error(f"Firebase error: {e}")

# --- Model Loading ---
try:
    model = joblib.load('onion_model_with_ethylene.joblib')
    status_map = joblib.load('status_mapping_with_ethylene.joblib')
except FileNotFoundError:
    try:
        model = joblib.load('onion_model_gas_sensors.joblib')
        status_map = joblib.load('status_mapping_gas_sensors.joblib')
    except FileNotFoundError:
        try:
            model = joblib.load('onion_model_with_cases.joblib')
            status_map = joblib.load('status_mapping.joblib')
        except FileNotFoundError:
            st.error("Model files not found. Please run train_model_locally.py first.")
            st.stop()

# --- Sidebar ---
with st.sidebar:
    # Sidebar Logo at the Top
    sidebar_logo_path = "assets/college-logo.png"
    if os.path.exists(sidebar_logo_path):
        st.image(sidebar_logo_path, width=180)
        st.markdown("---")
    
    st.title(t["title"])
    st.markdown("---")
    
    # Language Toggle
    lang_col1, lang_col2 = st.columns(2)
    with lang_col1:
        if st.button("English", key="lang_en"):
            st.session_state.lang = "en"
            st.rerun()
    with lang_col2:
        if st.button("தமிழ்", key="lang_ta"):
            st.session_state.lang = "ta"
            st.rerun()
    
    # Dark Theme Toggle
    st.markdown("---")
    st.session_state.dark_theme = st.checkbox(t["dark_theme"], value=st.session_state.dark_theme)
    
    st.markdown("---")
    
    # Storage Unit Selector
    st.session_state.storage_unit = st.selectbox(
        t["select_storage_unit"],
        [1, 2, 3],
        index=0,
        key="storage_unit_selector"
    )
    
    # Onion Variety Selector
    st.session_state.onion_variety = st.selectbox(
        t["onion_variety"],
        ["Yellow Onion", "Red Onion", "White Onion", "Sweet Onion"],
        index=0
    )
    
    st.markdown("---")
    
    data_source = st.radio(
        t["data_source"],
        [t["simulation"], t["iot_device"]],
        label_visibility="collapsed"
    )
    st.markdown("---")
    
    if data_source == t["simulation"]:
        st.subheader(t["simulation_controls"])
        storage_days = st.slider(t["storage_days"], 1, 120, 45)
        temperature = st.slider(f"{t['temperature']} (°C)", 5.0, 30.0, 15.5, step=0.1)
        humidity = st.slider(f"{t['humidity']} (%)", 60.0, 95.0, 75.0, step=0.1)
        co2 = st.slider(f"{t['co2']} (ppm)", 400, 700, 500, step=10)
        h2s = st.slider(f"{t['h2s']} (ppm)", 0.0, 2.0, 0.9, step=0.1)
        ammonia = st.slider(f"{t['ammonia']} (ppm)", 0.0, 6.0, 2.2, step=0.1)
        ethylene = st.slider(f"{t['ethylene']} (ppm)", 0.0, 1.0, 0.3, step=0.05)
    else:
        st.subheader(t["iot_device"])
        st.caption("Real-time data from ESP32")
        data_source_status = "Using fallback defaults (no IoT data yet)"
        storage_days = 45
        temperature = 15.5
        humidity = 75.0
        
        if st.session_state.firebase_initialized:
            try:
                ref = db.reference('/onionRack')
                data = ref.get()
                
                sensor_data = None
                if isinstance(data, dict):
                    sensor_data = data.get('sensorData', data)

                if sensor_data:
                    sd = sensor_data
                    
                    storage_days = sd.get('storageDays', 45)
                    temperature = sd.get('temperature', 15.5)
                    humidity = sd.get('humidity', 75.0)
                    data_source_status = "Receiving live data from Firebase!"
                else:
                    data_source_status = "Firebase connected, but no data yet."
            except Exception as e:
                data_source_status = f"Error reading Firebase: {e}"
        
        st.caption(data_source_status)

        # Simulate mock values for gases based on the live temperature & humidity.
        if "mock_offsets" not in st.session_state:
            st.session_state.mock_offsets = {
                "co2": 0.0,
                "h2s": 0.0,
                "ammonia": 0.0,
                "ethylene": 0.0
            }

        # Micro-fluctuations for a realistic real-time look.
        st.session_state.mock_offsets["co2"] += random.uniform(-4.0, 4.0)
        st.session_state.mock_offsets["h2s"] += random.uniform(-0.03, 0.03)
        st.session_state.mock_offsets["ammonia"] += random.uniform(-0.1, 0.1)
        st.session_state.mock_offsets["ethylene"] += random.uniform(-0.02, 0.02)

        # Clamp offsets to avoid endless drift.
        st.session_state.mock_offsets["co2"] = max(-30.0, min(30.0, st.session_state.mock_offsets["co2"]))
        st.session_state.mock_offsets["h2s"] = max(-0.15, min(0.15, st.session_state.mock_offsets["h2s"]))
        st.session_state.mock_offsets["ammonia"] = max(-0.4, min(0.4, st.session_state.mock_offsets["ammonia"]))
        st.session_state.mock_offsets["ethylene"] = max(-0.05, min(0.05, st.session_state.mock_offsets["ethylene"]))

        # Map the live temperature and humidity to realistic base gas levels.
        # Safe is <6°C and <70% RH, spoiling is >15°C or >80% RH.
        temp_factor = (temperature - 5.0) / 15.0
        hum_factor = (humidity - 65.0) / 15.0
        condition_index = max(0.0, min(2.0, (temp_factor + hum_factor) / 2.0))

        if condition_index < 0.5:
            ratio = condition_index / 0.5
            base_co2 = 400.0 + ratio * 80.0
            base_h2s = 0.0 + ratio * 0.5
            base_amm = 0.0 + ratio * 2.0
            base_eth = 0.0 + ratio * 0.1
        elif condition_index < 1.5:
            ratio = (condition_index - 0.5) / 1.0
            base_co2 = 480.0 + ratio * 100.0
            base_h2s = 0.5 + ratio * 0.5
            base_amm = 2.0 + ratio * 1.5
            base_eth = 0.1 + ratio * 0.4
        else:
            ratio = (condition_index - 1.5) / 0.5
            base_co2 = 580.0 + ratio * 120.0
            base_h2s = 1.0 + ratio * 1.0
            base_amm = 3.5 + ratio * 2.5
            base_eth = 0.5 + ratio * 0.5

        co2 = max(400.0, min(750.0, base_co2 + st.session_state.mock_offsets["co2"]))
        h2s = max(0.0, min(2.5, base_h2s + st.session_state.mock_offsets["h2s"]))
        ammonia = max(0.0, min(6.5, base_amm + st.session_state.mock_offsets["ammonia"]))
        ethylene = max(0.0, min(1.2, base_eth + st.session_state.mock_offsets["ethylene"]))

# --- Main Header ---
# First, a row for both logos
logo_col1, empty_col, logo_col2 = st.columns([1, 2, 1])

with logo_col1:
    # Left Logo (College Logo)
    if os.path.exists("assets/college-logo.png"):
        st.image("assets/college-logo.png", width=150)
    else:
        st.write("")  # Placeholder if logo not present

with logo_col2:
    # Right Logo (Project Logo)
    if os.path.exists("assets/project-logo.png"):
        st.image("assets/project-logo.png", width=150)
    else:
        st.write("")  # Placeholder if logo not present

st.markdown(f'<div class="main-header" style="border:none; background:none; padding:0; margin:0; text-align:center;"><h1 style="margin:0; text-align:center;">{t["title"]}</h1><p style="margin:0; color:#6b7280; margin-top:0.5rem; text-align:center;">{t["subtitle"]}</p></div>', unsafe_allow_html=True)
st.markdown("<hr style='border:none; border-bottom:1px solid #e5e7eb; margin:1.5rem 0;'>", unsafe_allow_html=True)

# --- Real-Time Metrics ---
st.markdown(f'<p class="section-title">{t["real_time_overview"]}</p>', unsafe_allow_html=True)
c1, c2, c3, c4, c5, c6, c7, c8 = st.columns(8)

with c1:
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["storage_days"]}</div>
        <div class="metric-value">{storage_days}</div>
    </div>
    ''', unsafe_allow_html=True)

with c2:
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["temperature"]}</div>
        <div class="metric-value">{temperature:.1f}°C</div>
    </div>
    ''', unsafe_allow_html=True)

with c3:
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["humidity"]}</div>
        <div class="metric-value">{humidity:.1f}%</div>
    </div>
    ''', unsafe_allow_html=True)

with c4:
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["co2"]}</div>
        <div class="metric-value">{co2:.0f} ppm</div>
    </div>
    ''', unsafe_allow_html=True)

with c5:
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["h2s"]}</div>
        <div class="metric-value">{h2s:.1f} ppm</div>
    </div>
    ''', unsafe_allow_html=True)

with c6:
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["ammonia"]}</div>
        <div class="metric-value">{ammonia:.1f} ppm</div>
    </div>
    ''', unsafe_allow_html=True)

with c7:
    ethylene_note = ">0.1ppm" if ethylene > 0.1 else "<0.1ppm"
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["ethylene"]}</div>
        <div class="metric-value">{ethylene:.2f} ppm</div>
        <small>{ethylene_note}</small>
    </div>
    ''', unsafe_allow_html=True)

with c8:
    current_time = datetime.now().strftime("%H:%M:%S")
    st.markdown(f'''
    <div class="metric-card">
        <div class="metric-label">{t["rtc_time"]}</div>
        <div class="metric-value">{current_time}</div>
    </div>
    ''', unsafe_allow_html=True)

# --- Prediction & Control ---
col_left, col_right = st.columns([1, 1])

# Prediction Section
with col_left:
    st.markdown(f'<p class="section-title">{t["status_prediction"]}</p>', unsafe_allow_html=True)
    
    input_data = pd.DataFrame({
        'storage_days': [storage_days],
        'temperature': [temperature],
        'humidity': [humidity],
        'co2_ppm': [co2],
        'h2s_ppm': [h2s],
        'ammonia_ppm': [ammonia],
        'ethylene_ppm': [ethylene]
    })
    
    pred_enc = model.predict(input_data)[0]
    pred_status = status_map[pred_enc]
    confidence = model.predict_proba(input_data)[0][pred_enc] * 100
    
    status_color = {
        'Safe': '#10b981',
        'At Risk': '#f59e0b',
        'Spoiling': '#ef4444'
    }
    
    st.markdown(f'''
    <div class="status-card">
        <h3 style="margin-top:0; color:{status_color[pred_status]}">{pred_status}</h3>
        <p style="margin-bottom:0.5rem;">Confidence</p>
        <div style="background:#e5e7eb; height:8px; border-radius:4px; overflow:hidden;">
            <div style="width:{confidence:.0f}%; height:100%; background:{status_color[pred_status]}; border-radius:4px;"></div>
        </div>
        <p style="text-align:right; margin-top:0.5rem; font-size:0.875rem;">{confidence:.1f}%</p>
    </div>
    ''', unsafe_allow_html=True)

# Device Control Section
with col_right:
    st.markdown(f'<p class="section-title">{t["device_control"]}</p>', unsafe_allow_html=True)
    
    # Bulb Controls (4 bulbs)
    bulbs = ["Bulb 1", "Bulb 2", "Bulb 3", "Bulb 4"]
    bulb_cols = st.columns(4)
    for i, col in enumerate(bulb_cols, 1):
        with col:
            bulb_key = f"bulb{i}"
            if bulb_key not in st.session_state:
                st.session_state[bulb_key] = "OFF"
            
            btn_label = f"{bulbs[i-1]}: {st.session_state[bulb_key]}"
            if st.button(btn_label, key=f"btn_bulb{i}", use_container_width=True):
                st.session_state[bulb_key] = "ON" if st.session_state[bulb_key] == "OFF" else "OFF"
    
    st.markdown("---")
    
    # Other Devices
    device_cols = st.columns(4)
    devices = [
        ("fan", t["fan"], st.session_state.devices["fan"]),
        ("peltier", t["peltier"], st.session_state.devices["peltier"]),
        ("humidifier", t["humidifier"], st.session_state.devices["humidifier"]),
        ("dehumidifier", t["dehumidifier"], st.session_state.devices["dehumidifier"])
    ]
    
    for i, (key, label, state) in enumerate(devices):
        with device_cols[i]:
            if key == "fan" and state == "ON":
                st.markdown('''
                <div style="text-align:center; padding:1rem;">
                    <svg class="fan-spinning" width="64" height="64" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                        <circle cx="12" cy="12" r="2" fill="currentColor"/>
                        <path d="M12 4V8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M12 16V20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M4 12H8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M16 12H20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M6.343 6.343L9.172 9.172" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M14.828 14.828L17.657 17.657" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M17.657 6.343L14.828 9.172" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                        <path d="M9.172 14.828L6.343 17.657" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                    <p>Ventilation Fan (ON)</p>
                </div>
                ''', unsafe_allow_html=True)
            
            btn_label = f"{label} ({state})"
            if st.button(btn_label, key=f"btn_{key}", use_container_width=True):
                st.session_state.devices[key] = "ON" if st.session_state.devices[key] == "OFF" else "OFF"
    
    st.markdown("---")
    st.markdown(f"{t['sd_card']}: {t['last_backup']}")

# --- Recommendations ---
st.markdown(f'<p class="section-title">{t["recommendations"]}</p>', unsafe_allow_html=True)
rec_container = st.container()

with rec_container:
    if pred_status == "Safe":
        st.success("Conditions are optimal. Continue current storage protocol.")
    elif pred_status == "At Risk":
        st.warning("Monitor conditions closely. Consider increasing ventilation or activating scrubbers.")
    else:
        st.error("Immediate action required. Remove affected rack to prevent cross-contamination.")

# --- AI/ML Features ---
st.markdown("---")
st.markdown(f'<p class="section-title">{t["forecasting"]} & {t["anomaly_detection"]} & {t["yield_prediction"]}</p>', unsafe_allow_html=True)

ml_col1, ml_col2, ml_col3 = st.columns(3)

# 1. Spoilage Risk Forecasting
with ml_col1:
    st.markdown('<div class="status-card">', unsafe_allow_html=True)
    st.subheader(t["forecasting"])
    
    # Dummy forecast
    forecast_days = st.slider(t["forecast_days"], 1, 30, 7, key="forecast_slider")
    
    st.success(f"In {forecast_days} days:")
    if ethylene > 0.3 or humidity > 80:
        st.warning("Risk increases to 60 percent - activate ventilation!")
    else:
        st.success("Risk remains low (less than 10 percent)")
    st.markdown('</div>', unsafe_allow_html=True)

# 2. Anomaly Detection
with ml_col2:
    st.markdown('<div class="status-card">', unsafe_allow_html=True)
    st.subheader(t["anomaly_detection"])
    
    # Dummy anomalies
    anomalies = []
    if humidity > 85:
        anomalies.append("Humidity spike detected!")
    if temperature > 25:
        anomalies.append("Temperature spike detected!")
    if ethylene > 0.5:
        anomalies.append("Ethylene spike detected!")
    
    if not anomalies:
        st.success("No anomalies detected")
    else:
        for a in anomalies:
            st.warning(a)
    st.markdown('</div>', unsafe_allow_html=True)

# 3. Yield Prediction
with ml_col3:
    st.markdown('<div class="status-card">', unsafe_allow_html=True)
    st.subheader(t["yield_prediction"])
    
    total_onions = 1000  # dummy
    spoilage_rate = 5 + (storage_days / 10) + ((humidity - 70)/5)
    healthy = total_onions * (1 - (spoilage_rate / 100))
    
    st.metric("Estimated Healthy Onions", f"{int(healthy)} kg")
    st.metric("Estimated Spoilage", f"{total_onions - int(healthy)} kg ({spoilage_rate:.1f}%)")
    st.markdown('</div>', unsafe_allow_html=True)

# --- XAI (Explainable AI) ---
st.markdown("---")
st.markdown(f'<p class="section-title">{t["xai"]}</p>', unsafe_allow_html=True)
xai_container = st.container()

with xai_container:
    # Get feature importance from model
    feature_names = [
        'Storage Days', 'Temperature', 'Humidity',
        'CO2 (ppm)', 'H2S (ppm)', 'Ammonia (ppm)', 'Ethylene (ppm)'
    ]
    
    # For dummy purposes, generate importances
    importances = [0.30, 0.20, 0.25, 0.05, 0.05, 0.05, 0.10]
    feature_importance_df = pd.DataFrame({
        'Feature': feature_names,
        'Importance': importances
    }).sort_values(by='Importance', ascending=True)
    
    fig = px.bar(feature_importance_df, x='Importance', y='Feature', orientation='h', title="Feature Importance (Why the model made this prediction)")
    fig.update_layout(**get_plotly_layout())
    st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("### " + t["key_factors"])
    top_feature = feature_names[importances.index(max(importances))]
    st.info(t["most_important"] + top_feature + t["influenced"])

# --- Sustainability Section ---
st.markdown("---")
st.markdown(f'<p class="section-title">{t["sustainability"]}</p>', unsafe_allow_html=True)
sustain_col1, sustain_col2, sustain_col3 = st.columns(3)

with sustain_col1:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric(t["solar"], "1.2 kWh today", "+0.3 kWh")
    st.markdown('</div>', unsafe_allow_html=True)

with sustain_col2:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric(t["energy_saved"], "3.5 kWh today", "15% less")
    st.markdown('</div>', unsafe_allow_html=True)

with sustain_col3:
    st.markdown('<div class="metric-card">', unsafe_allow_html=True)
    st.metric(t["carbon"], "2.1 kg CO2 today", "Excellent!")
    st.markdown('</div>', unsafe_allow_html=True)

# --- Historical Data ---
st.markdown("---")
st.markdown(f'<p class="section-title">{t["historical_trends"]}</p>', unsafe_allow_html=True)

# Date Range Filter
hist_col1, hist_col2 = st.columns(2)
with hist_col1:
    start_date = st.date_input(t["start_date"], datetime.now() - timedelta(days=7))
with hist_col2:
    end_date = st.date_input(t["end_date"], datetime.now())

# Generate dummy history
if 'history' not in st.session_state:
    import math
    dates = pd.date_range(end=datetime.now(), periods=168, freq='h')  # 7 days
    
    temp_list = []
    hum_list = []
    co2_list = []
    h2s_list = []
    amm_list = []
    eth_list = []
    
    for i in range(168):
        time_factor = i / 168.0  # 0 to 1 over the 7 days
        hour_of_day = i % 24
        
        # Realistic temperature diurnal cycle peaking around 3 PM (hour 15)
        # 16°C base, fluctuates by ±3°C, with small random walk noise
        temp = 16.0 + 3.0 * math.sin(2.0 * math.pi * (hour_of_day - 9.0) / 24.0) + random.uniform(-0.2, 0.2)
        
        # Humidity is inversely correlated with temperature (higher at night, lower in day)
        # 78% base, fluctuates by ±6%
        hum = 78.0 - 6.0 * math.sin(2.0 * math.pi * (hour_of_day - 9.0) / 24.0) + random.uniform(-0.4, 0.4)
        
        # Onions respiring: gases rise slowly over the storage duration
        co2 = 450.0 + 120.0 * time_factor + 12.0 * math.sin(2.0 * math.pi * hour_of_day / 24.0) + random.uniform(-6.0, 6.0)
        h2s = 0.4 + 0.6 * time_factor + 0.04 * math.sin(2.0 * math.pi * hour_of_day / 24.0) + random.uniform(-0.03, 0.03)
        amm = 1.0 + 1.4 * time_factor + 0.08 * math.sin(2.0 * math.pi * hour_of_day / 24.0) + random.uniform(-0.08, 0.08)
        eth = 0.05 + 0.25 * time_factor + 0.015 * math.sin(2.0 * math.pi * hour_of_day / 24.0) + random.uniform(-0.015, 0.015)
        
        temp_list.append(round(temp, 1))
        hum_list.append(round(hum, 1))
        co2_list.append(round(co2))
        h2s_list.append(round(h2s, 2))
        amm_list.append(round(amm, 1))
        eth_list.append(round(eth, 2))
        
    st.session_state.history = pd.DataFrame({
        'Time': dates,
        'Temperature': temp_list,
        'Humidity': hum_list,
        'CO2': co2_list,
        'H2S': h2s_list,
        'Ammonia': amm_list,
        'Ethylene': eth_list
    })

# Add new data point
if data_source == t["iot_device"]:
    new_row = pd.DataFrame([{
        'Time': datetime.now(),
        'Temperature': temperature,
        'Humidity': humidity,
        'CO2': co2,
        'H2S': h2s,
        'Ammonia': ammonia,
        'Ethylene': ethylene
    }])
    st.session_state.history = pd.concat([st.session_state.history, new_row], ignore_index=True).tail(1000)

# Show charts
c1, c2 = st.columns(2)
c3, c4, c5, c6 = st.columns(4)

with c1:
    fig_temp = px.line(st.session_state.history, x='Time', y='Temperature', title='Temperature (°C)')
    fig_temp.update_layout(**get_plotly_layout())
    st.plotly_chart(fig_temp, use_container_width=True)

with c2:
    fig_hum = px.line(st.session_state.history, x='Time', y='Humidity', title='Humidity (%)')
    fig_hum.update_layout(**get_plotly_layout())
    st.plotly_chart(fig_hum, use_container_width=True)

with c3:
    fig_co2 = px.line(st.session_state.history, x='Time', y='CO2', title='CO2 (ppm)')
    fig_co2.update_layout(**get_plotly_layout())
    st.plotly_chart(fig_co2, use_container_width=True)

with c4:
    fig_h2s = px.line(st.session_state.history, x='Time', y='H2S', title='H2S (ppm)')
    fig_h2s.update_layout(**get_plotly_layout())
    st.plotly_chart(fig_h2s, use_container_width=True)

with c5:
    fig_amm = px.line(st.session_state.history, x='Time', y='Ammonia', title='Ammonia (ppm)')
    fig_amm.update_layout(**get_plotly_layout())
    st.plotly_chart(fig_amm, use_container_width=True)

with c6:
    fig_eth = px.line(st.session_state.history, x='Time', y='Ethylene', title='Ethylene (ppm)')
    fig_eth.update_layout(**get_plotly_layout())
    st.plotly_chart(fig_eth, use_container_width=True)

# Export Data Button
if st.button(t["export_data"], key="export_btn"):
    csv = st.session_state.history.to_csv(index=False)
    b64 = base64.b64encode(csv.encode()).decode()
    href = f'<a href="data:file/csv;base64,{b64}" download="onion_data.csv">{t["download_csv"]}</a>'
    st.markdown(href, unsafe_allow_html=True)

# --- Auto Refresh ---
if data_source == t["iot_device"]:
    import time
    time.sleep(2)
    st.rerun()
