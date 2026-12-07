import streamlit as st
import pandas as pd
import requests
import os
import folium
from streamlit_folium import st_folium
import plotly.graph_objects as go
import datetime
import time

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION & THEME INJECTION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="COVID Pulse",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Base API url
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

def inject_custom_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Outfit:wght@400;500;600;700&display=swap');

    :root {
      --bg-color: #05070a;
      --card-bg: rgba(17, 25, 40, 0.75);
      --glass-border: rgba(255, 255, 255, 0.125);
      --primary: #3b82f6;
      --primary-glow: rgba(59, 130, 246, 0.4);
      --secondary: #64748b;
      --text-primary: #f8fafc;
      --text-secondary: #94a3b8;
      --accent: #8b5cf6;
      --danger: #ef4444;
      --success: #10b981;
      --warning: #f59e0b;
    }

    /* Base body background & font */
    .stApp {
        background-color: var(--bg-color) !important;
        color: var(--text-primary) !important;
        font-family: 'Inter', sans-serif !important;
    }
    
    /* Background blobs */
    .bg-blobs {
        position: fixed;
        top: 0;
        left: 0;
        width: 100vw;
        height: 100vh;
        z-index: -999;
        overflow: hidden;
        filter: blur(80px);
        pointer-events: none;
    }
    .blob {
        position: absolute;
        border-radius: 50%;
        opacity: 0.15;
        animation: float 25s infinite alternate;
    }
    .blob-1 {
        width: 500px;
        height: 500px;
        top: -10%;
        left: -10%;
        background: var(--primary);
    }
    .blob-2 {
        width: 400px;
        height: 400px;
        bottom: -5%;
        right: -5%;
        background: var(--accent);
        animation-delay: -5s;
        animation-duration: 30s;
    }
    .blob-3 {
        width: 300px;
        height: 300px;
        top: 40%;
        left: 50%;
        background: var(--success);
        animation-delay: -2s;
        animation-duration: 22s;
    }
    @keyframes float {
        0% { transform: translate(0, 0) scale(1); }
        50% { transform: translate(40px, -60px) scale(1.1); }
        100% { transform: translate(0, 0) scale(1); }
    }

    /* Headings font overrides */
    h1, h2, h3, h4, h5, h6, .outfit {
        font-family: 'Outfit', sans-serif !important;
    }

    .text-gradient {
        background: linear-gradient(135deg, #ffffff 30%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        display: inline-block;
    }

    /* Glass Panels */
    .glass-panel {
        background: var(--card-bg);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid var(--glass-border);
        border-radius: 24px;
        padding: 2rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
        margin-bottom: 2rem;
        transition: all 0.3s ease;
    }
    .glass-panel:hover {
        border-color: rgba(255, 255, 255, 0.2);
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
    }

    /* Sidebar Overrides */
    [data-testid="stSidebar"] {
        background-color: rgba(5, 7, 10, 0.95) !important;
        border-right: 1px solid var(--glass-border) !important;
    }
    [data-testid="stSidebarNav"] {
        display: none !important;
    }

    /* Form inputs custom styling */
    textarea, input, [data-baseweb="select"] > div {
        background-color: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid var(--glass-border) !important;
        color: white !important;
        border-radius: 12px !important;
    }
    textarea:focus, input:focus {
        border-color: var(--primary) !important;
        box-shadow: 0 0 10px var(--primary-glow) !important;
    }

    /* Modern Premium Buttons */
    div.stButton > button {
        background: linear-gradient(135deg, var(--primary), var(--accent)) !important;
        color: white !important;
        border: none !important;
        padding: 0.6rem 1.8rem !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 15px var(--primary-glow) !important;
        transition: all 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
        width: 100%;
        display: flex;
        justify-content: center;
        align-items: center;
        gap: 8px;
    }
    div.stButton > button:hover {
        transform: translateY(-3px) !important;
        box-shadow: 0 8px 25px var(--primary-glow) !important;
        color: white !important;
    }
    div.stButton > button:active {
        transform: scale(0.97) !important;
    }

    /* Secondary outline buttons */
    div.secondary-btn > div.stButton > button {
        background: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid var(--glass-border) !important;
        box-shadow: none !important;
    }
    div.secondary-btn > div.stButton > button:hover {
        background: rgba(255, 255, 255, 0.1) !important;
        border-color: var(--primary) !important;
        box-shadow: 0 0 15px var(--primary-glow) !important;
    }

    /* Custom scrollbars */
    ::-webkit-scrollbar {
        width: 8px;
    }
    ::-webkit-scrollbar-track {
        background: var(--bg-color);
    }
    ::-webkit-scrollbar-thumb {
        background: var(--glass-border);
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: var(--secondary);
    }

    /* History Custom Table */
    .custom-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 1rem;
    }
    .custom-table th {
        background: rgba(255, 255, 255, 0.02);
        color: var(--text-secondary);
        font-size: 0.8rem;
        text-transform: uppercase;
        font-weight: bold;
        padding: 12px 16px;
        text-align: left;
        border-bottom: 1px solid var(--glass-border);
    }
    .custom-table td {
        padding: 16px;
        color: var(--text-primary);
        border-bottom: 1px solid rgba(255, 255, 255, 0.03);
        font-size: 0.9rem;
    }
    .custom-table tr:hover {
        background: rgba(255, 255, 255, 0.02);
    }

    /* Dialog/Modal Styling */
    div[data-testid="stDialog"] div[role="dialog"] {
        background-color: var(--bg-color) !important;
        border: 1px solid var(--glass-border) !important;
        border-radius: 24px !important;
        box-shadow: 0 20px 50px rgba(0, 0, 0, 0.8) !important;
        padding: 2.5rem !important;
    }
    </style>

    <div class="bg-blobs">
        <div class="blob blob-1"></div>
        <div class="blob blob-2"></div>
        <div class="blob blob-3"></div>
    </div>
    """, unsafe_allow_html=True)

# Render CSS immediately
inject_custom_css()

# -----------------------------------------------------------------------------
# SHARED UTILITIES & COMPONENTS
# -----------------------------------------------------------------------------
def get_sentiment_badge_html(sentiment):
    colors = {
        'Positive': {'color': '#10b981', 'bg': 'rgba(16, 185, 129, 0.1)', 'border': 'rgba(16, 185, 129, 0.2)'},
        'Negative': {'color': '#ef4444', 'bg': 'rgba(239, 68, 68, 0.1)', 'border': 'rgba(239, 68, 68, 0.2)'},
        'Neutral': {'color': '#94a3b8', 'bg': 'rgba(148, 163, 184, 0.1)', 'border': 'rgba(148, 163, 184, 0.2)'}
    }
    cfg = colors.get(sentiment, colors['Neutral'])
    return f"""
    <span style="
        color: {cfg['color']};
        background: {cfg['bg']};
        border: 1px solid {cfg['border']};
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: bold;
        font-size: 0.8rem;
    ">{sentiment.upper()}</span>
    """

def get_emotion_badge_html(emotion):
    colors = {
        'joy': {'color': '#f472b6', 'icon': '❤️', 'label': 'Joy'},
        'fear': {'color': '#a78bfa', 'icon': '👻', 'label': 'Fear'},
        'anger': {'color': '#fb923c', 'icon': '⚡', 'label': 'Anger'},
        'sadness': {'color': '#60a5fa', 'icon': '😢', 'label': 'Sadness'},
        'neutral': {'color': '#94a3b8', 'icon': '😊', 'label': 'Neutral'}
    }
    emo_lower = emotion.lower() if emotion else 'neutral'
    cfg = colors.get(emo_lower, colors['neutral'])
    return f"""
    <span style="
        color: {cfg['color']};
        background: {cfg['color']}20;
        border: 1px solid {cfg['color']}40;
        padding: 4px 12px;
        border-radius: 9999px;
        font-weight: bold;
        font-size: 0.8rem;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    ">
        <span>{cfg['icon']}</span>
        <span>{cfg['label'].upper()}</span>
    </span>
    """

def stat_card_html(icon_emoji, label, value, color):
    return f"""
    <div style="
        background: rgba(17, 25, 40, 0.75);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.125);
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.4);
        display: flex;
        align-items: center;
        gap: 1.2rem;
        transition: all 0.3s ease;
    ">
        <div style="
            background: {color}15;
            padding: 0.8rem;
            border-radius: 12px;
            display: flex;
            align-items: center;
            justify-content: center;
            border: 1px solid {color}30;
        ">
            <span style="font-size: 1.5rem;">{icon_emoji}</span>
        </div>
        <div>
            <p style="color: #94a3b8; font-size: 0.8rem; margin: 0; font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px;">{label}</p>
            <h3 style="color: #f8fafc; font-size: 1.5rem; margin: 0; font-weight: 700; font-family: 'Outfit', sans-serif;">{value}</h3>
        </div>
    </div>
    """

def chart_card_header(title, description):
    return f"""
    <div style="margin-bottom: 1.5rem;">
        <h4 style="color: #f8fafc; font-family: 'Outfit', sans-serif; font-size: 1.15rem; font-weight: 600; margin: 0 0 0.25rem 0;">{title}</h4>
        <p style="color: #64748b; font-size: 0.8rem; margin: 0;">{description}</p>
    </div>
    """

def sentiment_progress_html(label, value, color, icon_emoji):
    percent = value * 100
    return f"""
    <div style="margin-bottom: 1.25rem;">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.4rem;">
            <div style="display: flex; align-items: center; gap: 8px;">
                <span style="font-size: 1rem;">{icon_emoji}</span>
                <span style="color: #94a3b8; font-size: 0.85rem; font-weight: 500;">{label}</span>
            </div>
            <span style="color: {color}; font-weight: 700; font-family: monospace; font-size: 0.9rem;">{percent:.1f}%</span>
        </div>
        <div style="height: 8px; background: rgba(255,255,255,0.05); border-radius: 4px; overflow: hidden; position: relative;">
            <div style="height: 100%; width: {percent}%; background-color: {color}; box-shadow: 0 0 15px {color}60; border-radius: 4px; transition: width 1s ease-out;"></div>
        </div>
    </div>
    """

# -----------------------------------------------------------------------------
# APPLICATION ROUTING & STATE SETUP
# -----------------------------------------------------------------------------
if 'page' not in st.session_state:
    st.session_state.page = "Home"

# Sidebar Branding
st.sidebar.markdown("""
<div style="padding: 1.5rem 0; text-align: center; border-bottom: 1px solid rgba(255,255,255,0.05); margin-bottom: 1.5rem;">
    <h2 style="font-family: 'Outfit', sans-serif; font-weight: 800; color: white; margin: 0; display: inline-flex; align-items: center; gap: 8px; font-size: 1.5rem;">
        🧬 COVID Pulse
    </h2>
    <p style="color: #64748b; font-size: 0.75rem; margin: 4px 0 0 0; text-transform: uppercase; letter-spacing: 1px;">Sentiment Analysis System</p>
</div>
""", unsafe_allow_html=True)

# Navigation Buttons in Sidebar
nav_pages = [
    {"name": "Home", "icon": "🏠"},
    {"name": "Predict", "icon": "✉️"},
    {"name": "Dashboard", "icon": "📊"},
    {"name": "History", "icon": "📋"}
]

for p in nav_pages:
    is_active = st.session_state.page == p["name"]
    btn_type = "primary" if is_active else "secondary"
    
    # Custom container style helper for inactive buttons
    if btn_type == "secondary":
        st.sidebar.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        
    if st.sidebar.button(f"{p['icon']} {p['name']}", key=f"nav_{p['name']}", use_container_width=True, type=btn_type):
        st.session_state.page = p["name"]
        st.rerun()
        
    if btn_type == "secondary":
        st.sidebar.markdown('</div>', unsafe_allow_html=True)

st.sidebar.markdown("""
<div style="position: fixed; bottom: 20px; left: 20px; width: 220px; text-align: center; opacity: 0.5;">
    <p style="color: #64748b; font-size: 0.7rem; margin: 0;">COVID Pulse v2.0</p>
    <p style="color: #64748b; font-size: 0.65rem; margin: 0;">Powered by NLP & Transformers</p>
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# PAGE RENDERING: HOME
# -----------------------------------------------------------------------------
def render_home():
    st.markdown("""
    <div style="text-align: center; padding: 4rem 1rem 2rem 1rem;">
        <h1 class="outfit" style="font-size: 3.8rem; font-weight: 800; line-height: 1.25; margin-bottom: 1.5rem; color: white;">
            Understanding the <br>
            <span style="color: var(--primary); background: linear-gradient(135deg, #3b82f6, #8b5cf6); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Pulse</span> of COVID Sentiment
        </h1>
        <p style="color: var(--text-secondary); font-size: 1.15rem; max-width: 750px; margin: 0 auto 3.5rem auto; line-height: 1.7;">
            Leveraging state-of-the-art deep learning models to decode public emotions in real-time.
            Live tweet analysis, transformer-based word attention mapping, and historical trends visualized for the modern researcher.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div style="text-align: right;">', unsafe_allow_html=True)
        if st.button("✉️ Start Predicting", key="home_btn_predict", type="primary"):
            st.session_state.page = "Predict"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with col2:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        if st.button("📊 View Analytics", key="home_btn_dashboard", type="secondary"):
            st.session_state.page = "Dashboard"
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# PAGE RENDERING: PREDICT
# -----------------------------------------------------------------------------
@st.dialog("Retrain Model Confirmation", width="small")
def show_retrain_dialog():
    st.write("Are you sure you want to train the model immediately using the collected user data? This process takes a few seconds.")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Confirm", key="confirm_retrain_action", type="primary"):
            st.session_state.retrain_triggered = True
            st.rerun()
    with col2:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        if st.button("Cancel", key="cancel_retrain_action", type="secondary"):
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

def render_predict():
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2.5rem;">
        <h2 class="outfit" style="color: white; font-weight: bold; margin-bottom: 0.5rem;">Live Sentiment Analysis</h2>
        <p style="color: #64748b;">Enter any COVID-related statement to detect underlying emotions and analyze keyword weights.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check if a retrain was confirmed
    if st.session_state.get('retrain_triggered', False):
        st.session_state.retrain_triggered = False
        with st.spinner("Re-training transformer model on collected data..."):
            try:
                res = requests.post(f"{API_URL}/api/retrain")
                if res.status_code == 200:
                    status_data = res.json()
                    st.success(status_data.get("message", "Model retrained successfully!"))
                    # Re-run prediction if text is present
                    if st.session_state.get('tweet_input', '').strip():
                        # Trigger predictor
                        response = requests.post(f"{API_URL}/api/predict", json={
                            "text": st.session_state.tweet_input,
                            "save": True
                        })
                        if response.status_code == 200:
                            st.session_state.prediction_result = response.json()
                else:
                    st.error("Failed to retrain model. Server returned an error.")
            except Exception as e:
                st.error(f"Error calling retraining API: {e}")
    
    # Card wrapper
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    
    # Initialize text state
    if 'tweet_text_input' not in st.session_state:
        st.session_state.tweet_text_input = ""
        
    text = st.text_area(
        "Type or paste tweet content here...",
        value=st.session_state.tweet_text_input,
        placeholder="Type or paste tweet content here...",
        label_visibility="collapsed",
        height=140,
        key="tweet_input_widget"
    )
    
    # Sync with session_state for clearing
    st.session_state.tweet_text_input = text
    
    c1, c2, c3 = st.columns([5, 1.5, 2.5])
    
    with c1:
        if st.button("✈️ Analyze Sentiment", key="btn_run_predict", type="primary"):
            if text.strip():
                with st.spinner("Analyzing text..."):
                    try:
                        response = requests.post(f"{API_URL}/api/predict", json={
                            "text": text,
                            "save": True
                        })
                        if response.status_code == 200:
                            st.session_state.prediction_result = response.json()
                        else:
                            st.error("Server API returned an error.")
                    except Exception as e:
                        st.error(f"Failed to connect to backend service: {e}")
            else:
                st.warning("Please enter some text to analyze.")
                
    with c2:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        if st.button("🔄 Clear", key="btn_clear_predict", type="secondary"):
            st.session_state.tweet_text_input = ""
            st.session_state.prediction_result = None
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)
        
    with c3:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        if st.button("🔁 Re-train Data", key="btn_retrain_predict", type="secondary"):
            show_retrain_dialog()
        st.markdown('</div>', unsafe_allow_html=True)
        
    # Result Presentation
    result = st.session_state.get('prediction_result', None)
    if result:
        st.markdown("<hr style='border-color: rgba(255,255,255,0.05); margin: 2rem 0;' />", unsafe_allow_html=True)
        
        # Badges row
        sentiment = result.get('sentiment', 'Neutral')
        emotion = result.get('emotion', 'Neutral')
        
        badge_cols = st.columns([1, 1])
        with badge_cols[0]:
            st.markdown(f"<h4 class='outfit' style='color: white; margin: 0;'>Analysis Result</h4>", unsafe_allow_html=True)
        with badge_cols[1]:
            st.markdown(f"""
            <div style="display: flex; gap: 8px; justify-content: flex-end; align-items: center;">
                {get_emotion_badge_html(emotion)}
                {get_sentiment_badge_html(sentiment)}
            </div>
            """, unsafe_allow_html=True)
            
        # Attention Word Importance Map
        st.markdown("<br />", unsafe_allow_html=True)
        attentions = result.get('attentions', [])
        html_tokens = []
        for item in attentions:
            tok = item['token']
            score = item['score']
            opacity = min(0.6, score * 5)
            bg_color = f"rgba(8, 145, 178, {opacity:.3f})"
            text_color = "#ffffff" if score > 0.1 else "rgba(255,255,255,0.6)"
            html_tokens.append(f'<span style="background: {bg_color}; color: {text_color}; padding: 3px 8px; margin: 3px; border-radius: 6px; font-size: 0.95rem; font-weight: 500; display: inline-block;">{tok}</span>')
            
        word_map_html = f"""
        <div style="background: rgba(255,255,255,0.02); border: 1px solid rgba(255,255,255,0.05); padding: 1.5rem; border-radius: 16px; margin-bottom: 1.5rem;">
            <p style="color: #94a3b8; font-size: 0.75rem; text-transform: uppercase; font-weight: bold; margin-bottom: 0.8rem; letter-spacing: 1px;">Word Importance Map</p>
            <div style="display: flex; flex-wrap: wrap; gap: 4px;">
                {"".join(html_tokens) if html_tokens else "<span style='color: #64748b;'>No attention scores available.</span>"}
            </div>
        </div>
        """
        st.markdown(word_map_html, unsafe_allow_html=True)
        
        # Retrain File Alert
        st.markdown("""
        <div style="background: rgba(16, 185, 129, 0.1); border: 1px solid rgba(16, 185, 129, 0.2); padding: 10px 16px; border-radius: 8px; color: #10b981; font-size: 0.85rem; display: flex; align-items: center; gap: 8px; margin-bottom: 1.5rem;">
            <span>✔️</span>
            <span>This tweet has been securely saved to <code style="color: white; background: rgba(0,0,0,0.3); padding: 2px 4px; border-radius: 4px;">user_retrain.csv</code> for future model fine-tuning!</span>
        </div>
        """, unsafe_allow_html=True)
        
        # Progress bars
        scores = result.get('scores', {'Negative': 0, 'Neutral': 0, 'Positive': 0})
        st.markdown(sentiment_progress_html("Negative", scores.get('Negative', 0), "var(--danger)", "⚠️"), unsafe_allow_html=True)
        st.markdown(sentiment_progress_html("Neutral", scores.get('Neutral', 0), "var(--secondary)", "❓"), unsafe_allow_html=True)
        st.markdown(sentiment_progress_html("Positive", scores.get('Positive', 0), "var(--success)", "✔️"), unsafe_allow_html=True)
        
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# PAGE RENDERING: DASHBOARD
# -----------------------------------------------------------------------------
@st.dialog("Data Export Center", width="small")
def show_export_dialog():
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1.5rem;">
        <h3 class="outfit" style="color: white; margin-bottom: 8px;">Data Export Center</h3>
        <p style="color: #64748b; font-size: 0.85rem;">Choose your preferred format for the sentiment analysis data.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Download PDF Report
    pdf_ready = False
    pdf_bytes = b""
    try:
        pdf_res = requests.get(f"{API_URL}/api/export-pdf")
        if pdf_res.status_code == 200:
            pdf_bytes = pdf_res.content
            pdf_ready = True
    except Exception as e:
        pass
        
    if pdf_ready:
        st.download_button(
            label="📄 Download PDF Report (Charts)",
            data=pdf_bytes,
            file_name="sentiment_report.pdf",
            mime="application/pdf",
            use_container_width=True,
            type="primary"
        )
    else:
        st.error("Failed to generate PDF Report. Verify API connection.")
        
    st.write("")
    
    # Download CSV Data
    csv_ready = False
    csv_bytes = b""
    try:
        csv_res = requests.get(f"{API_URL}/api/export-csv")
        if csv_res.status_code == 200:
            csv_bytes = csv_res.content
            csv_ready = True
    except Exception as e:
        pass
        
    if csv_ready:
        st.markdown('<div class="secondary-btn">', unsafe_allow_html=True)
        st.download_button(
            label="📊 Download Raw Data (CSV)",
            data=csv_bytes,
            file_name="covid_sentiment_data.csv",
            mime="text/csv",
            use_container_width=True,
            type="secondary"
        )
        st.markdown('</div>', unsafe_allow_html=True)

def render_dashboard():
    # Fetch live stats
    stats = {}
    try:
        res = requests.get(f"{API_URL}/api/live-stats")
        if res.status_code == 200:
            stats = res.json()
    except Exception as e:
        st.error(f"Failed to fetch live stats from backend: {e}")
        return
        
    total_tweets = 0
    dominant_sentiment = "N/A"
    dominant_color = "var(--secondary)"
    dominant_emoji = "❓"
    
    dist_list = stats.get('distribution', [])
    if dist_list:
        total_tweets = sum(item['volume'] for item in dist_list)
        # Find dominant sentiment
        max_vol = -1
        for item in dist_list:
            if item['volume'] > max_vol:
                max_vol = item['volume']
                dominant_sentiment = item['sentiment']
        
        colors_map = {'Positive': 'var(--success)', 'Negative': 'var(--danger)', 'Neutral': 'var(--secondary)'}
        emojis_map = {'Positive': '✔️', 'Negative': '⚠️', 'Neutral': '❓'}
        dominant_color = colors_map.get(dominant_sentiment, 'var(--secondary)')
        dominant_emoji = emojis_map.get(dominant_sentiment, '❓')

    engagement_score = "High"
    total_24h = stats.get('total_24h', 0)
    if total_24h > 1000:
        engagement_score = f"{total_24h/1000:.1f}K"
    elif total_24h > 0:
        engagement_score = str(total_24h)

    # Overview header
    st.markdown("""
    <div style="display: flex; justify-content: space-between; align-items: flex-end; margin-bottom: 2.5rem; flex-wrap: wrap; gap: 1rem;">
        <div>
            <h2 class="outfit text-gradient" style="font-weight: 800; margin: 0 0 4px 0;">System Analytics Overview</h2>
            <p style="color: #64748b; margin: 0;">Live insights into global COVID-19 related sentiment trends.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # We display the Export Report button in its own column next to the header block
    cols_header = st.columns([8, 2])
    with cols_header[1]:
        if st.button("📈 Export Report", key="btn_export_dialog_trigger", type="primary"):
            show_export_dialog()
            
    st.markdown("<br />", unsafe_allow_html=True)

    # Stats Grid
    stat_cols = st.columns(4)
    with stat_cols[0]:
        st.markdown(stat_card_html("💬", "Total Tweets", f"{total_tweets:,}", "var(--primary)"), unsafe_allow_html=True)
    with stat_cols[1]:
        st.markdown(stat_card_html(dominant_emoji, "Dominant Sentiment", dominant_sentiment.upper(), dominant_color), unsafe_allow_html=True)
    with stat_cols[2]:
        st.markdown(stat_card_html("👥", "Public Engagement", engagement_score, "var(--success)"), unsafe_allow_html=True)
    with stat_cols[3]:
        st.markdown(stat_card_html("⚡", "Trend Alert", "STABLE", "var(--warning)"), unsafe_allow_html=True)

    st.markdown("<br />", unsafe_allow_html=True)

    # NLP Insights Panel
    insights = []
    try:
        ins_res = requests.get(f"{API_URL}/api/insights")
        if ins_res.status_code == 200:
            insights = ins_res.json().get('insights', [])
    except:
        pass
        
    st.markdown("""
    <div style="background: linear-gradient(145deg, rgba(8, 145, 178, 0.05) 0%, rgba(255, 255, 255, 0.02) 100%); border: 1px solid rgba(8, 145, 178, 0.25); border-radius: 20px; padding: 1.5rem; margin-bottom: 2rem;">
        <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 1rem;">
            <div style="background: rgba(8, 145, 178, 0.1); padding: 8px; border-radius: 8px; border: 1px solid rgba(8, 145, 178, 0.2);">
                <span style="font-size: 1.2rem; color: #06b6d4;">⚡</span>
            </div>
            <h4 style="color: white; margin: 0; font-family: 'Outfit', sans-serif; font-weight: 600;">Automated AI Insights</h4>
        </div>
    """, unsafe_allow_html=True)
    
    if insights:
        for ins in insights:
            st.markdown(f"""
            <div style="display: flex; align-items: flex-start; gap: 10px; background: rgba(255, 255, 255, 0.02); padding: 12px 16px; border-radius: 10px; margin-bottom: 8px;">
                <span style="color: #06b6d4; font-weight: bold; margin-top: 1px;">•</span>
                <p style="color: rgba(255, 255, 255, 0.7); font-size: 0.9rem; margin: 0; line-height: 1.5;">{ins}</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("<p style='color: #64748b; font-size: 0.9rem; margin-left: 8px;'>Generating live NLP insights...</p>", unsafe_allow_html=True)
        
    st.markdown("</div>", unsafe_allow_html=True)

    # Global Sentiment Map (Folium)
    geo_data = []
    try:
        geo_res = requests.get(f"{API_URL}/api/geo-sentiment")
        if geo_res.status_code == 200:
            geo_data = geo_res.json()
    except:
        pass
        
    st.markdown('<div class="glass-panel" style="padding: 0; overflow: hidden; height: 500px;">', unsafe_allow_html=True)
    st.markdown("""
    <div style="padding: 1.25rem 1.5rem; display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid rgba(255, 255, 255, 0.08); background: rgba(255, 255, 255, 0.02);">
        <div style="display: flex; align-items: center; gap: 8px;">
            <span style="font-size: 1.2rem;">🗺️</span>
            <h4 style="color: white; margin: 0; font-family: 'Outfit', sans-serif; font-size: 1.15rem; font-weight: 600;">Global Sentiment Distribution</h4>
        </div>
        <div style="display: flex; gap: 12px; font-size: 0.8rem; color: #94a3b8;">
            <div style="display: flex; align-items: center; gap: 4px;"><div style="width: 8px; height: 8px; border-radius: 50%; background: #10b981;"></div> Positive</div>
            <div style="display: flex; align-items: center; gap: 4px;"><div style="width: 8px; height: 8px; border-radius: 50%; background: #ef4444;"></div> Negative</div>
            <div style="display: flex; align-items: center; gap: 4px;"><div style="width: 8px; height: 8px; border-radius: 50%; background: #64748b;"></div> Neutral</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize Folium Map
    m = folium.Map(location=[20, 0], zoom_start=2, tiles="CartoDB dark_matter", zoom_control=False, scrollWheelZoom=False)
    
    for loc in geo_data:
        lat = loc.get('lat')
        lon = loc.get('lon')
        country = loc.get('country')
        pos_count = loc.get('pos_count', 0)
        neg_count = loc.get('neg_count', 0)
        neu_count = loc.get('neu_count', 0)
        total = loc.get('total', 1)
        
        # Color based on dominance
        marker_color = "#64748b" # neutral default
        if pos_count > neg_count and pos_count > neu_count:
            marker_color = "#10b981"
        elif neg_count > pos_count and neg_count > neu_count:
            marker_color = "#ef4444"
            
        radius = max(8, min(25, total / 5))
        
        popup_html = f"""
        <div style="color: #0f172a; font-family: sans-serif; font-size: 11px;">
            <h5 style="margin: 0 0 6px 0; font-size: 13px; font-weight: bold;">{country}</h5>
            <div style="color: #16a34a;">Positive: {pos_count}</div>
            <div style="color: #dc2626;">Negative: {neg_count}</div>
            <div style="color: #4b5563;">Neutral: {neu_count}</div>
            <hr style="margin: 4px 0; border: 0; border-top: 1px solid #ddd;" />
            <strong>Total: {total}</strong>
        </div>
        """
        popup = folium.Popup(popup_html, max_width=160)
        
        folium.CircleMarker(
            location=[lat, lon],
            radius=radius,
            popup=popup,
            color="#ffffff",
            weight=1,
            fill=True,
            fill_color=marker_color,
            fill_opacity=0.6
        ).add_to(m)
        
    st_folium(m, height=420, width=None, returned_objects=[])
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("<br />", unsafe_allow_html=True)

    # Plotly Visualizations
    chart_col1, chart_col2 = st.columns([6, 4])
    
    # Dist values mapping
    pos_val = sum(item['volume'] for item in dist_list if item['sentiment'] == 'Positive')
    neu_val = sum(item['volume'] for item in dist_list if item['sentiment'] == 'Neutral')
    neg_val = sum(item['volume'] for item in dist_list if item['sentiment'] == 'Negative')
    
    with chart_col1:
        st.markdown('<div class="glass-panel" style="height: 380px;">', unsafe_allow_html=True)
        st.markdown(chart_card_header("Sentiment Trend Analysis", "How negative, neutral, and positive sentiments evolved daily."), unsafe_allow_html=True)
        
        # Replicate Trend Chart
        trend_df = pd.DataFrame([
            {"date": "Today", "Positive": pos_val, "Neutral": neu_val, "Negative": neg_val}
        ])
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=trend_df['date'], y=trend_df['Positive'], name="Positive", line=dict(color="#10b981", width=3.5), mode='lines+markers'))
        fig.add_trace(go.Scatter(x=trend_df['date'], y=trend_df['Neutral'], name="Neutral", line=dict(color="#64748b", width=3.5), mode='lines+markers'))
        fig.add_trace(go.Scatter(x=trend_df['date'], y=trend_df['Negative'], name="Negative", line=dict(color="#ef4444", width=3.5), mode='lines+markers'))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8', family='Inter', size=11),
            margin=dict(l=0, r=0, t=10, b=0),
            xaxis=dict(showgrid=False, color='#64748b', zeroline=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='#64748b', zeroline=False),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=250
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with chart_col2:
        st.markdown('<div class="glass-panel" style="height: 380px;">', unsafe_allow_html=True)
        st.markdown(chart_card_header("Source Breakdown", "Platforms users are tweeting from."), unsafe_allow_html=True)
        
        source_df = pd.DataFrame([
            {"Source": "Twitter Web App", "Tweets": total_tweets}
        ])
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            y=source_df['Source'],
            x=source_df['Tweets'],
            orientation='h',
            marker_color='#3b82f6',
            marker_line_width=0,
            width=0.4
        ))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8', family='Inter', size=11),
            margin=dict(l=10, r=10, t=10, b=0),
            xaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='#64748b', zeroline=False),
            yaxis=dict(showgrid=False, color='#64748b', zeroline=False),
            height=250
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    chart_col3, chart_col4 = st.columns([1, 1])
    
    avg_conf_list = stats.get('avg_confidence', [])
    engagement_data = []
    for ac in avg_conf_list:
        engagement_data.append({
            "Sentiment": ac['sentiment'],
            "Engagement": round(ac['avg_confidence'] * 10, 2)
        })
    if not engagement_data:
        engagement_data = [{"Sentiment": "Positive", "Engagement": 0}, {"Sentiment": "Neutral", "Engagement": 0}, {"Sentiment": "Negative", "Engagement": 0}]
    eng_df = pd.DataFrame(engagement_data)
    
    with chart_col3:
        st.markdown('<div class="glass-panel" style="height: 380px;">', unsafe_allow_html=True)
        st.markdown(chart_card_header("Sentiment Engagement", "Average retweets per sentiment category."), unsafe_allow_html=True)
        
        colors = []
        for s in eng_df['Sentiment']:
            if s == 'Positive': colors.append('#10b981')
            elif s == 'Negative': colors.append('#ef4444')
            else: colors.append('#64748b')
            
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=eng_df['Sentiment'],
            y=eng_df['Engagement'],
            marker_color=colors,
            width=0.4
        ))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8', family='Inter', size=11),
            margin=dict(l=10, r=10, t=10, b=0),
            xaxis=dict(showgrid=False, color='#64748b', zeroline=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='#64748b', zeroline=False),
            height=250
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
    with chart_col4:
        st.markdown('<div class="glass-panel" style="height: 380px;">', unsafe_allow_html=True)
        st.markdown(chart_card_header("Volume & Engagement", "Daily tweet frequency tracking pandemic engagement levels."), unsafe_allow_html=True)
        
        vol_df = pd.DataFrame([
            {"date": "Today", "tweet_count": total_24h}
        ])
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=vol_df['date'],
            y=vol_df['tweet_count'],
            line=dict(color='#3b82f6', width=3.5),
            mode='lines+markers'
        ))
        
        fig.update_layout(
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#94a3b8', family='Inter', size=11),
            margin=dict(l=10, r=10, t=10, b=0),
            xaxis=dict(showgrid=False, color='#64748b', zeroline=False),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.05)', color='#64748b', zeroline=False),
            height=250
        )
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Pipeline Documentation
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 15px; margin-bottom: 2rem;">
        <div style="background: var(--primary-glow); padding: 12px; border-radius: 50%; display: flex; align-items: center; justify-content: center;">
            <span style="font-size: 1.8rem; color: var(--primary);">⚙️</span>
        </div>
        <div>
            <h2 class="outfit" style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700;">The Science Behind Pulse</h2>
            <p style="color: #64748b; margin: 0; font-size: 0.85rem;">Understanding the machine learning pipeline.</p>
        </div>
    </div>
    
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 1.5rem;">
        <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--glass-border); padding: 1.5rem; border-radius: 16px;">
            <h5 style="color: var(--primary); font-family: 'Outfit', sans-serif; font-weight: bold; margin: 0 0 10px 0; font-size: 1rem;">1. Vectorization</h5>
            <p style="color: #94a3b8; font-size: 0.8rem; line-height: 1.6; margin: 0;">
                Text data is tokenized using the <strong>DistilBertTokenizerFast</strong>, converting characters into vocabulary token sequences compatible with Transformer model structures.
            </p>
        </div>
        <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--glass-border); padding: 1.5rem; border-radius: 16px;">
            <h5 style="color: var(--primary); font-family: 'Outfit', sans-serif; font-weight: bold; margin: 0 0 10px 0; font-size: 1rem;">2. Classification</h5>
            <p style="color: #94a3b8; font-size: 0.8rem; line-height: 1.6; margin: 0;">
                A fine-tuned <strong>DistilBERT</strong> model processes token attention maps to predict sequence classification logit probabilities across Negative, Neutral, and Positive sentiments.
            </p>
        </div>
        <div style="background: rgba(255,255,255,0.02); border: 1px solid var(--glass-border); padding: 1.5rem; border-radius: 16px;">
            <h5 style="color: var(--primary); font-family: 'Outfit', sans-serif; font-weight: bold; margin: 0 0 10px 0; font-size: 1rem;">3. Real-time Inference</h5>
            <p style="color: #94a3b8; font-size: 0.8rem; line-height: 1.6; margin: 0;">
                FastAPI triggers deep-learning predictions in milliseconds. Results are logged into PostgreSQL while saving datasets for future retraining loop iterations.
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# PAGE RENDERING: HISTORY
# -----------------------------------------------------------------------------
def render_history():
    st.markdown("""
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 2.5rem; flex-wrap: wrap; gap: 1rem;">
        <div>
            <h2 class="outfit" style="color: white; font-weight: bold; margin: 0 0 4px 0;">Prediction Logs</h2>
            <p style="color: #64748b; margin: 0;">Historical record of all analyzed tweets and system classifications.</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Search bar & Refresh
    c_s1, c_s2 = st.columns([8, 2])
    with c_s1:
        search_term = st.text_input("Search logs...", placeholder="Filter by keyword (text, sentiment, or source)...", label_visibility="collapsed", key="history_search_input")
    with c_s2:
        if st.button("🔄 Refresh Logs", key="btn_refresh_history", use_container_width=True):
            st.rerun()
            
    st.write("")

    # Fetch History
    history_data = []
    loading = True
    try:
        response = requests.get(f"{API_URL}/api/history")
        if response.status_code == 200:
            history_data = response.json()
            loading = False
    except Exception as e:
        st.error(f"Error connecting to backend history API: {e}")
        return

    # Filter
    filtered_data = []
    if search_term.strip():
        term = search_term.lower()
        for item in history_data:
            if (term in item.get('original_text', '').lower() or
                term in item.get('sentiment', '').lower() or
                term in item.get('source', '').lower()):
                filtered_data.append(item)
    else:
        filtered_data = history_data

    # Table wrapper
    st.markdown('<div class="glass-panel" style="padding: 0; overflow-x: auto;">', unsafe_allow_html=True)
    
    if filtered_data:
        table_rows = []
        for row in filtered_data:
            created_at = row.get('created_at', '')
            try:
                dt = datetime.datetime.fromisoformat(created_at.replace('Z', '+00:00'))
                date_str = dt.strftime('%m/%d/%Y')
                time_str = dt.strftime('%I:%M %p')
            except:
                date_str = created_at
                time_str = ""
                
            original_text = row.get('original_text', '')
            sentiment = row.get('sentiment', 'Neutral')
            source = row.get('source', 'STREAM')
            confidence = row.get('confidence_score', 0)
            
            # Badge styles
            sent_badge = get_sentiment_badge_html(sentiment)
            
            is_manual = 'Manual' in source
            source_color = '#a78bfa' if is_manual else '#38bdf8'
            source_label = 'MANUAL' if is_manual else source.upper()
            source_badge = f'<span style="color: {source_color}; font-weight: bold; font-size: 0.8rem;">{source_label}</span>'
            
            table_rows.append(f"""
            <tr>
                <td>
                    <div style="font-weight: bold; color: white; font-size: 0.85rem;">{date_str}</div>
                    <div style="color: #64748b; font-size: 0.75rem; margin-top: 2px;">{time_str}</div>
                </td>
                <td style="max-width: 500px; color: #cbd5e1; font-size: 0.85rem; line-height: 1.5; white-space: normal; word-wrap: break-word;">{original_text}</td>
                <td>{sent_badge}</td>
                <td>{source_badge}</td>
                <td style="text-align: right; font-weight: bold; color: white; font-size: 0.85rem; font-family: monospace;">🛡️ {confidence*100:.1f}%</td>
            </tr>
            """)
            
        table_html = f"""
        <table class="custom-table">
            <thead>
                <tr>
                    <th style="width: 120px;">Timestamp</th>
                    <th>Analyzed Content</th>
                    <th style="width: 130px;">Classification</th>
                    <th style="width: 120px;">Source</th>
                    <th style="text-align: right; width: 100px;">Score</th>
                </tr>
            </thead>
            <tbody>
                {"".join(table_rows)}
            </tbody>
        </table>
        """
        st.markdown(table_html, unsafe_allow_html=True)
    else:
        if loading:
            st.markdown("<div style='padding: 3rem; text-align: center; color: #64748b;'>Fetching history logs...</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='padding: 3rem; text-align: center; color: #64748b;'>No matching records found in the history.</div>", unsafe_allow_html=True)
            
    st.markdown('</div>', unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# MAIN APP ROUTER RUNNER
# -----------------------------------------------------------------------------
if st.session_state.page == "Home":
    render_home()
elif st.session_state.page == "Predict":
    render_predict()
elif st.session_state.page == "Dashboard":
    render_dashboard()
elif st.session_state.page == "History":
    render_history()
