import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import folium
from streamlit_folium import st_folium
from folium.plugins import Fullscreen
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_pdf import PdfPages
from datetime import datetime, timezone, timedelta
import textwrap
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_AUTO_SIZE
from pptx.enum.shapes import MSO_SHAPE
from drishti_assistant_ui import render_assistant_tab

try:
    from zoneinfo import ZoneInfo
    IST = ZoneInfo("Asia/Kolkata")
except Exception:
    IST = timezone(timedelta(hours=5, minutes=30))

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    STATSMODELS_AVAILABLE = True
except Exception:
    STATSMODELS_AVAILABLE = False

# ====================== PAGE CONFIG ======================
st.set_page_config(
    page_title="DRISHTI | SUR Division",
    page_icon="🚄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ====================== CUSTOM CSS (HIGH LEGIBILITY, ZERO GLARE/DISTURBANCE) ======================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, .stApp {
    background-color: #F4F7FA !important;
    color: #102A43 !important;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    font-size: 16px !important;
}

/* Header Banner */
.header-card {
    background: linear-gradient(135deg, #0B2545 0%, #134074 100%);
    border-radius: 14px;
    padding: 20px 28px;
    margin-bottom: 18px;
    color: #FFFFFF;
    box-shadow: 0 4px 14px rgba(11, 37, 69, 0.12);
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 16px;
}

.header-left {
    display: flex;
    align-items: center;
    gap: 18px;
}

.drishti-title {
    font-size: 2.35rem !important;
    font-weight: 800 !important;
    letter-spacing: 5px !important;
    color: #FFFFFF !important;
    margin: 0 !important;
    line-height: 1.1 !important;
}

.drishti-fullform {
    font-size: 1.02rem !important;
    font-weight: 500 !important;
    color: #D9E8F5 !important;
    margin-top: 4px !important;
}

.drishti-fullform b {
    color: #FFD166 !important;
    font-weight: 700 !important;
}

.brand-badge {
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(255, 255, 255, 0.25);
    border-radius: 10px;
    padding: 10px 16px;
    text-align: right;
    font-size: 0.95rem;
    color: #F0F4F8;
    line-height: 1.45;
}

/* Section Headers */
.section-header {
    font-size: 1.32rem !important;
    font-weight: 700 !important;
    color: #0B2545 !important;
    margin: 1.2rem 0 0.7rem 0 !important;
    border-left: 5px solid #134074;
    padding: 4px 0 4px 12px;
    background-color: #EBF1F6;
    border-radius: 0 8px 8px 0;
}

/* KPI Metric Cards */
div[data-testid="stMetric"] {
    background: #FFFFFF !important;
    border: 1px solid #D8E2EC !important;
    border-top: 4px solid #134074 !important;
    border-radius: 12px !important;
    padding: 18px 16px !important;
    box-shadow: 0 2px 8px rgba(16, 42, 67, 0.05) !important;
}

div[data-testid="stMetric"] label {
    color: #486581 !important;
    font-weight: 600 !important;
    font-size: 1.02rem !important;
}

div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: #0B2545 !important;
    font-weight: 800 !important;
    font-size: 2.05rem !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: #E4EBF1;
    padding: 6px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border-radius: 8px;
    color: #334E68;
    font-weight: 600;
    font-size: 1.05rem !important;
    border: none !important;
    padding: 10px 20px;
}

.stTabs [aria-selected="true"] {
    background: #134074 !important;
    color: #FFFFFF !important;
    box-shadow: 0 2px 6px rgba(19, 64, 116, 0.25);
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
    background: #134074 !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    font-size: 1.0rem !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.6rem 1.2rem !important;
    transition: background 0.2s ease !important;
}

.stButton > button:hover, .stDownloadButton > button:hover {
    background: #0B2545 !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid #D8E2EC !important;
}

/* Inputs, Labels & Paragraphs */
.stMarkdown p, .stRadio label, .stCheckbox label, .stSelectbox label, .stMultiSelect label, .stTextInput label, .stDateInput label, .stSlider label {
    color: #102A43 !important;
    font-size: 1.02rem !important;
}

.stCaption {
    color: #486581 !important;
    font-size: 0.95rem !important;
}

/* Tables */
.stDataFrame {
    background: #FFFFFF;
    border-radius: 10px;
    border: 1px solid #D8E2EC;
    font-size: 1.02rem !important;
}

/* Plain-language Info Banner for Recurrence */
.simple-guide-box {
    background: #FFFFFF;
    border: 1px solid #BCCCDC;
    border-left: 5px solid #134074;
    border-radius: 10px;
    padding: 16px 20px;
    margin-bottom: 16px;
    font-size: 1.05rem;
    line-height: 1.6;
    color: #102A43;
}
</style>
""", unsafe_allow_html=True)

# ====================== CONFIG ======================
IR_LOGO_URL = "https://raw.githubusercontent.com/srdsoproject/testing/main/Central%20Railway%20Logo.png"

try:
    SHEET_ID = st.secrets["google_sheets"]["sheet_id"]
    SHEET_NAME = st.secrets["google_sheets"]["sheet_name"]
    USERS = st.secrets["users"]
except Exception:
    st.error("⚠️ Secrets not configured properly. Please check .streamlit/secrets.toml")
    st.stop()

# ====================== STATION COORDINATES ======================
station_coords = {
    "WADI": {"lat": 17.05303569516522, "lon": 76.99204755925912},
    "SDB": {"lat": 17.12207211329687, "lon": 76.94370232393466},
    "MR": {"lat": 17.199884316888113, "lon": 76.90242140933267},
    "HQR": {"lat": 17.258329320477387, "lon": 76.87213360102963},
    "KLBG": {"lat": 17.31464128074813, "lon": 76.82539943154254},
    "TJSP": {"lat": 17.38155787142842, "lon": 76.83078651026582},
    "BBD": {"lat": 17.336940866375414, "lon": 76.7792743961494},
    "SVG": {"lat": 17.33968072788599, "lon": 76.71139619013732},
    "HHD": {"lat": 17.352700945672176, "lon": 76.64674999614954},
    "GUR": {"lat": 17.340847607132325, "lon": 76.5895995384797},
    "KUI": {"lat": 17.357481126320312, "lon": 76.47050033971526},
    "DUD": {"lat": 17.36262542350625, "lon": 76.38023255381961},
    "NGS": {"lat": 17.429201164736277, "lon": 76.18296853848099},
    "BOT": {"lat": 17.395116057678774, "lon": 76.25531964887394},
    "AKOR": {"lat": 17.450540923674154, "lon": 76.13878780964653},
    "TLT": {"lat": 17.529150347297044, "lon": 76.03601785680922},
    "HG STN": {"lat": 17.565461287426693, "lon": 75.9894306025621},
    "HG-A": {"lat": 17.555916499098096, "lon": 76.00138432588585},
    "TKWD": {"lat": 17.615367249178764, "lon": 75.93344533709772},
    "SUR": {"lat": 17.66461685325021, "lon": 75.8934378261056},
    "BALE": {"lat": 17.67603540641838, "lon": 75.84576721149409},
    "PK": {"lat": 17.725604941699864, "lon": 75.77920258081592},
    "MVE": {"lat": 17.742039265808994, "lon": 75.70628187232433},
    "MO": {"lat": 17.805775747199327, "lon": 75.67562640965197},
    "MKPT": {"lat": 17.876348021475454, "lon": 75.63508125440458},
    "AAG": {"lat": 17.928577532396076, "lon": 75.60830992499343},
    "WKA": {"lat": 17.98027395125776, "lon": 75.58849669615935},
    "MA": {"lat": 18.030290184953223, "lon": 75.54656926732524},
    "WDS": {"lat": 18.06648098233323, "lon": 75.4889207249956},
    "KWV": {"lat": 18.09222393527959, "lon": 75.41722014404814},
    "DHS": {"lat": 18.12955847910344, "lon": 75.33424703664774},
    "KEM": {"lat": 18.176853463202423, "lon": 75.27468572499728},
    "BLNI": {"lat": 18.210581627334815, "lon": 75.20717558551391},
    "JEUR": {"lat": 18.260861679574607, "lon": 75.16233780965912},
    "PPJ": {"lat": 18.291563656218496, "lon": 75.09802889616424},
    "WSB": {"lat": 18.280298357551207, "lon": 75.01623199616414},
    "KEU": {"lat": 18.290095464926527, "lon": 74.95250352348742},
    "JNTR": {"lat": 18.324947721792178, "lon": 74.8776102384951},
    "BGVN": {"lat": 18.316891480050153, "lon": 74.77494537837337},
    "MLM": {"lat": 18.368948833491366, "lon": 74.72444118537874},
    "BRB": {"lat": 18.407915112523582, "lon": 74.6490078310967},
    "MRJ": {"lat": 16.81963598398112, "lon": 74.63884656730691},
    "BLWD": {"lat": 16.816450353858315, "lon": 74.6848784309091},
    "BDK": {"lat": 16.82260514883158, "lon": 74.73242941035451},
    "ARAG": {"lat": 16.822915416337786, "lon": 74.78885649248846},
    "BLNK": {"lat": 16.851881572150898, "lon": 74.87035305369132},
    "SGRE": {"lat": 16.89299615360604, "lon": 74.90379065076426},
    "AGDl": {"lat": 16.95511622318343, "lon": 74.9217523566787},
    "KVK": {"lat": 16.993451321113707, "lon": 74.93640413701563},
    "LNP": {"lat": 17.08409186087585, "lon": 74.96648999614565},
    "DLGN": {"lat": 17.12248941189781, "lon": 74.99090321680957},
    "GLV": {"lat": 17.172780301899458, "lon": 75.05616359877327},
    "JTRD": {"lat": 17.218097953252496, "lon": 75.11167313571244},
    "MSDG": {"lat": 17.269767344711966, "lon": 75.13869487464056},
    "JVA": {"lat": 17.29927168818127, "lon": 75.15831072498368},
    "WSD": {"lat": 17.37772780658702, "lon": 75.14796632741995},
    "SGLA": {"lat": 17.436927805442046, "lon": 75.18841716855994},
    "BMNI": {"lat": 17.510679238270942, "lon": 75.23653144358765},
    "BHLI": {"lat": 17.588890463817744, "lon": 75.27444374355429},
    "PVR": {"lat": 17.66895109379127, "lon": 75.31975306090992},
    "BBV": {"lat": 17.76904752111648, "lon": 75.39791698431098},
    "AHI": {"lat": 17.845027674667048, "lon": 75.40338896837972},
    "MLB": {"lat": 17.91701602096594, "lon": 75.40538340426733},
    "PSS": {"lat": 18.000856885777456, "lon": 75.38989817631149},
    "LAUL": {"lat": 18.03355629204764, "lon": 75.39532863007801},
    "CNHL": {"lat": 18.099881017907574, "lon": 75.45785352269934},
    "MGO": {"lat": 18.1096021568062, "lon": 75.49542122315127},
    "SEI": {"lat": 18.149389148247096, "lon": 75.59026142499687},
    "UPI": {"lat": 18.179945557118465, "lon": 75.6356972899416},
    "BTW": {"lat": 18.240970610084844, "lon": 75.71804892625418},
    "KCB": {"lat": 18.279056755382747, "lon": 75.78166860372836},
    "PJR": {"lat": 18.283948752266966, "lon": 75.86723131577448},
    "DRSV": {"lat": 18.247878328931048, "lon": 76.02287892615388},
    "YSI": {"lat": 18.317606171075578, "lon": 75.97700896898456},
    "KRMD": {"lat": 18.371892606761342, "lon": 76.04928088248217},
    "DKY": {"lat": 18.353691655460597, "lon": 76.10311836170408},
    "TER": {"lat": 18.35266581335599, "lon": 76.15005236994277},
    "PCP": {"lat": 18.3584179274254, "lon": 76.19327000536276},
    "MRX": {"lat": 18.380274853550898, "lon": 76.25111538019095},
    "NEI": {"lat": 18.3873686007519, "lon": 76.31091170451272},
    "OSA": {"lat": 18.378479646870694, "lon": 76.40761212644625},
    "HGL": {"lat": 18.390199985034297, "lon": 76.49591856320265},
    "LUR": {"lat": 18.429426709423403, "lon": 76.5560806337212},
    "BANL": {"lat": 18.44605226022196, "lon": 76.67840203837198},
    "GANI": {"lat": 18.479267109518492, "lon": 76.76394964918596},
    "DD": {"lat": 18.46377428753149, "lon": 74.57928783698621},
    "HG": {"lat": 17.565461287426693, "lon": 75.9894306025621},
}

# ====================== JURISDICTION MAPPINGS ======================
ENGG_ADEN = {
    "WADI": "ADEN KLBG", "SDB": "ADEN KLBG", "MR": "ADEN KLBG", "HQR": "ADEN KLBG",
    "KLBG": "ADEN KLBG", "BBD": "ADEN KLBG", "SVG": "ADEN KLBG", "HHD": "ADEN KLBG",
    "GUR": "ADEN KLBG", "KUI": "ADEN KLBG", "TJSP": "ADEN KLBG", "GDGN": "ADEN KLBG",
    "SBD": "ADEN KLBG",
    "AKOR": "ADEN S SUR", "BOT": "ADEN S SUR", "DUD": "ADEN S SUR", "HG": "ADEN S SUR",
    "NGS": "ADEN S SUR", "TKWD": "ADEN S SUR", "TLT": "ADEN S SUR",
    "HG STN": "ADEN S SUR", "HG-A": "ADEN S SUR",
    "AAG": "Sr.ADEN N SUR", "BALE": "Sr.ADEN N SUR", "MA": "Sr.ADEN N SUR", "MKPT": "Sr.ADEN N SUR",
    "MO": "Sr.ADEN N SUR", "MVE": "Sr.ADEN N SUR", "PK": "Sr.ADEN N SUR", "SUR": "Sr.ADEN N SUR",
    "WDS": "Sr.ADEN N SUR", "WKA": "Sr.ADEN N SUR", "MOHOL": "Sr.ADEN N SUR", "PAKNI": "Sr.ADEN N SUR",
    "BGVN": "Sr.ADEN KWV BG", "BLNI": "Sr.ADEN KWV BG", "BRB": "Sr.ADEN KWV BG", "DHS": "Sr.ADEN KWV BG",
    "JEUR": "Sr.ADEN KWV BG", "JNTR": "Sr.ADEN KWV BG", "KEM": "Sr.ADEN KWV BG", "KWV": "Sr.ADEN KWV BG",
    "MLM": "Sr.ADEN KWV BG", "PPJ": "Sr.ADEN KWV BG", "WSB": "Sr.ADEN KWV BG", "KEU": "Sr.ADEN KWV BG",
    "WSD": "Sr.ADEN KWV BG", "DD": "Sr.ADEN KWV BG", "MADHA": "Sr.ADEN KWV BG",
    "PSS": "Sr.ADEN KWV BG", "LAUL": "Sr.ADEN KWV BG", "CNHL": "Sr.ADEN KWV BG", "MGO": "Sr.ADEN KWV BG",
    "ARAG": "ADEN/PVR", "DLGN": "ADEN/PVR", "JTRD": "ADEN/PVR", "KVK": "ADEN/PVR",
    "MLB": "ADEN/PVR", "PVR": "ADEN/PVR", "SGLA": "ADEN/PVR", "SGRE": "ADEN/PVR", "MRJ": "ADEN/PVR",
    "MSDG": "ADEN/PVR", "JVA": "ADEN/PVR", "GLV": "ADEN/PVR", "LNP": "ADEN/PVR", "AGDl": "ADEN/PVR",
    "BLWD": "ADEN/PVR", "BDK": "ADEN/PVR", "BLNK": "ADEN/PVR", "BBV": "ADEN/PVR",
    "AHI": "ADEN/PVR", "BMNI": "ADEN/PVR", "BHLI": "ADEN/PVR",
    "BTW": "ADEN/LUR", "DKY": "ADEN/LUR", "HGL": "ADEN/LUR", "LUR": "ADEN/LUR",
    "OSA": "ADEN/LUR", "PJR": "ADEN/LUR", "SEI": "ADEN/LUR", "YSI": "ADEN/LUR",
    "DRSV": "ADEN/LUR", "MRX": "ADEN/LUR", "LTRR": "ADEN/LUR", "UMD": "ADEN/LUR",
    "UPI": "ADEN/LUR", "KCB": "ADEN/LUR", "TER": "ADEN/LUR", "PCP": "ADEN/LUR",
    "NEI": "ADEN/LUR", "KRMD": "ADEN/LUR", "BANL": "ADEN/LUR", "GANI": "ADEN/LUR",
    "LC-6": "ADEN/LUR", "LC-47": "ADEN/LUR", "LC-34": "ADEN/LUR", "LC-70": "ADEN/PVR", "LC-40": "Sr.ADEN KWV BG",
    "LC6": "ADEN/LUR", "LC06": "ADEN/LUR", "LC 6": "ADEN/LUR",
    "LC47": "ADEN/LUR", "LC 47": "ADEN/LUR",
    "LC34": "ADEN/LUR", "LC 34": "ADEN/LUR",
    "LC70": "ADEN/PVR", "LC 70": "ADEN/PVR",
    "LC40": "Sr.ADEN KWV BG", "LC 40": "Sr.ADEN KWV BG",
    "LC-59": "ADEN/LUR", "LC59": "ADEN/LUR", "LC 59": "ADEN/LUR",
    "LC-74": "ADEN S SUR", "LC74": "ADEN S SUR", "LC 74": "ADEN S SUR",
}

ELECT_G_SSE = {
    "KWV": "SSE/ELECT/KWV", "DHS": "SSE/ELECT/KWV", "KEM": "SSE/ELECT/KWV", "BLNI": "SSE/ELECT/KWV",
    "BTW": "SSE/ELECT/KWV", "SEI": "SSE/ELECT/KWV", "PPJ": "SSE/ELECT/KWV", "WSB": "SSE/ELECT/KWV",
    "KEU": "SSE/ELECT/KWV", "JNTR": "SSE/ELECT/KWV", "BGVN": "SSE/ELECT/KWV", "MLM": "SSE/ELECT/KWV",
    "BRB": "SSE/ELECT/KWV", "DD": "SSE/ELECT/KWV", "MLB": "SSE/ELECT/KWV", "PVR": "SSE/ELECT/KWV",
    "SGLA": "SSE/ELECT/KWV", "DLGN": "SSE/ELECT/KWV", "JTRD": "SSE/ELECT/KWV", "SGRE": "SSE/ELECT/KWV",
    "ARAG": "SSE/ELECT/KWV", "KVK": "SSE/ELECT/KWV", "MRJ": "SSE/ELECT/KWV", "MKPT": "SSE/ELECT/KWV",
    "AAG": "SSE/ELECT/KWV", "WKA": "SSE/ELECT/KWV", "MA": "SSE/ELECT/KWV", "WDS": "SSE/ELECT/KWV",
    "WSD": "SSE/ELECT/KWV", "MADHA": "SSE/ELECT/KWV", "PSS": "SSE/ELECT/KWV", "LAUL": "SSE/ELECT/KWV",
    "CNHL": "SSE/ELECT/KWV", "MGO": "SSE/ELECT/KWV", "MSDG": "SSE/ELECT/KWV", "JVA": "SSE/ELECT/KWV",
    "GLV": "SSE/ELECT/KWV", "LNP": "SSE/ELECT/KWV", "AGDl": "SSE/ELECT/KWV", "BLWD": "SSE/ELECT/KWV",
    "BDK": "SSE/ELECT/KWV", "BLNK": "SSE/ELECT/KWV", "BBV": "SSE/ELECT/KWV", "AHI": "SSE/ELECT/KWV",
    "BMNI": "SSE/ELECT/KWV", "BHLI": "SSE/ELECT/KWV",
    "DUD": "SSE/ELECT/SUR", "NGS": "SSE/ELECT/SUR", "BOT": "SSE/ELECT/SUR", "AKOR": "SSE/ELECT/SUR",
    "SUR": "SSE/ELECT/SUR", "JEUR": "SSE/ELECT/SUR", "PK": "SSE/ELECT/SUR", "BALE": "SSE/ELECT/SUR",
    "MVE": "SSE/ELECT/SUR", "MO": "SSE/ELECT/SUR", "TKWD": "SSE/ELECT/SUR", "HG": "SSE/ELECT/SUR",
    "TLT": "SSE/ELECT/SUR", "HG STN": "SSE/ELECT/SUR", "HG-A": "SSE/ELECT/SUR",
    "MOHOL": "SSE/ELECT/SUR", "PAKNI": "SSE/ELECT/SUR",
    "KUI": "SSE/ELECT/KLBG", "GDGN": "SSE/ELECT/KLBG", "GUR": "SSE/ELECT/KLBG", "SVG": "SSE/ELECT/KLBG",
    "BBD": "SSE/ELECT/KLBG", "KLBG": "SSE/ELECT/KLBG", "TJSP": "SSE/ELECT/KLBG", "HQR": "SSE/ELECT/KLBG",
    "MR": "SSE/ELECT/KLBG", "SDB": "SSE/ELECT/KLBG", "SBD": "SSE/ELECT/KLBG", "WADI": "SSE/ELECT/KLBG",
    "HHD": "SSE/ELECT/KLBG",
    "PJR": "SSE/ELECT/LUR", "YSI": "SSE/ELECT/LUR", "DKY": "SSE/ELECT/LUR", "OSA": "SSE/ELECT/LUR",
    "HGL": "SSE/ELECT/LUR", "LUR": "SSE/ELECT/LUR", "DRSV": "SSE/ELECT/LUR", "MRX": "SSE/ELECT/LUR",
    "LTRR": "SSE/ELECT/LUR", "UMD": "SSE/ELECT/LUR", "UPI": "SSE/ELECT/LUR", "KCB": "SSE/ELECT/LUR",
    "TER": "SSE/ELECT/LUR", "PCP": "SSE/ELECT/LUR", "NEI": "SSE/ELECT/LUR", "KRMD": "SSE/ELECT/LUR",
    "BANL": "SSE/ELECT/LUR", "GANI": "SSE/ELECT/LUR",
    "LC-6": "SSE/ELECT/LUR", "LC6": "SSE/ELECT/LUR", "LC06": "SSE/ELECT/LUR",
    "LC-47": "SSE/ELECT/LUR", "LC47": "SSE/ELECT/LUR",
    "LC-34": "SSE/ELECT/LUR", "LC34": "SSE/ELECT/LUR",
    "LC-70": "SSE/ELECT/KWV", "LC70": "SSE/ELECT/KWV",
    "LC-40": "SSE/ELECT/KWV", "LC40": "SSE/ELECT/KWV",
    "LC-59": "SSE/ELECT/LUR", "LC59": "SSE/ELECT/LUR",
    "LC-74": "SSE/ELECT/SUR", "LC74": "SSE/ELECT/SUR",
}

ELECT_TRD_SSE = {
    "SUR": "SSE/TRD/SUR", "TKWD": "SSE/TRD/SUR", "HG": "SSE/TRD/SUR", "TLT": "SSE/TRD/SUR",
    "AKOR": "SSE/TRD/SUR", "BALE": "SSE/TRD/SUR", "PK": "SSE/TRD/SUR", "MVE": "SSE/TRD/SUR",
    "MO": "SSE/TRD/SUR", "HG STN": "SSE/TRD/SUR", "HG-A": "SSE/TRD/SUR",
    "MOHOL": "SSE/TRD/SUR", "PAKNI": "SSE/TRD/SUR",
    "NGS": "SSE/TRD/DUD", "BOT": "SSE/TRD/DUD", "DUD": "SSE/TRD/DUD", "KUI": "SSE/TRD/DUD",
    "GUR": "SSE/TRD/DUD", "SVG": "SSE/TRD/DUD", "HHD": "SSE/TRD/DUD",
    "BBD": "JE/TRD/KLBG", "KLBG": "JE/TRD/KLBG", "TJSP": "JE/TRD/KLBG", "HQR": "JE/TRD/KLBG",
    "MR": "JE/TRD/KLBG", "SDB": "JE/TRD/KLBG", "SBD": "JE/TRD/KLBG", "GDGN": "JE/TRD/KLBG",
    "WADI": "JE/TRD/WADI",
    "MKPT": "SSE/TRD/KWV", "AAG": "SSE/TRD/KWV", "WKA": "SSE/TRD/KWV", "WDS": "SSE/TRD/KWV",
    "KWV": "SSE/TRD/KWV", "DHS": "SSE/TRD/KWV", "KEM": "SSE/TRD/KWV", "BLNI": "SSE/TRD/KWV",
    "WSD": "SSE/TRD/KWV", "MADHA": "SSE/TRD/KWV", "PSS": "SSE/TRD/KWV", "LAUL": "SSE/TRD/KWV",
    "JEUR": "SSE/TRD/KEU", "PPJ": "SSE/TRD/KEU", "WSB": "SSE/TRD/KEU", "KEU": "SSE/TRD/KEU",
    "JNTR": "SSE/TRD/KEU", "BGVN": "SSE/TRD/KEU", "MLM": "SSE/TRD/KEU", "BRB": "SSE/TRD/KEU", "DD": "SSE/TRD/KEU",
    "SEI": "SSE/TRD/BTW", "BTW": "SSE/TRD/BTW", "PJR": "SSE/TRD/BTW", "CNHL": "SSE/TRD/BTW",
    "MGO": "SSE/TRD/BTW", "UPI": "SSE/TRD/BTW", "KCB": "SSE/TRD/BTW",
    "DRSV": "SSE/TRD/DRSV", "YSI": "SSE/TRD/DRSV", "DKY": "SSE/TRD/DRSV", "KRMD": "SSE/TRD/DRSV",
    "OSA": "SSE/TRD/LUR", "HGL": "SSE/TRD/LUR", "LUR": "SSE/TRD/LUR", "MRX": "SSE/TRD/LUR",
    "LTRR": "SSE/TRD/LUR", "UMD": "SSE/TRD/LUR", "TER": "SSE/TRD/LUR", "PCP": "SSE/TRD/LUR",
    "NEI": "SSE/TRD/LUR", "BANL": "SSE/TRD/LUR", "GANI": "SSE/TRD/LUR",
    "MLB": "SSE/TRD/PVR", "PVR": "SSE/TRD/PVR", "BBV": "SSE/TRD/PVR", "AHI": "SSE/TRD/PVR",
    "SGLA": "SSE/TRD/SGLA", "JTRD": "SSE/TRD/SGLA", "DLGN": "SSE/TRD/SGLA",
    "MSDG": "SSE/TRD/SGLA", "JVA": "SSE/TRD/SGLA", "GLV": "SSE/TRD/SGLA", "BMNI": "SSE/TRD/SGLA", "BHLI": "SSE/TRD/SGLA",
    "KVK": "SSE/TRD/SGRE", "SGRE": "SSE/TRD/SGRE", "ARAG": "SSE/TRD/SGRE",
    "LNP": "SSE/TRD/SGRE", "AGDl": "SSE/TRD/SGRE", "BLNK": "SSE/TRD/SGRE",
    "BLWD": "SSE/TRD/KWV", "BDK": "SSE/TRD/KWV", "MRJ": "SSE/TRD/KWV",
    "LC-6": "SSE/TRD/LUR", "LC6": "SSE/TRD/LUR", "LC06": "SSE/TRD/LUR",
    "LC-47": "SSE/TRD/LUR", "LC47": "SSE/TRD/LUR",
    "LC-34": "SSE/TRD/DRSV", "LC34": "SSE/TRD/DRSV",
    "LC-70": "SSE/TRD/KWV", "LC70": "SSE/TRD/KWV",
    "LC-40": "SSE/TRD/KWV", "LC40": "SSE/TRD/KWV",
    "LC-59": "SSE/TRD/LUR", "LC59": "SSE/TRD/LUR",
    "LC-74": "SSE/TRD/DUD", "LC74": "SSE/TRD/DUD",
}

OPERATING_TI = {
    "SUR": "TI/SUR/N", "BALE": "TI/SUR/N", "PK": "TI/SUR/N", "MVE": "TI/SUR/N", "MO": "TI/SUR/N",
    "MKPT": "TI/SUR/N", "AAG": "TI/SUR/N", "WKA": "TI/SUR/N", "MOHOL": "TI/SUR/N", "PAKNI": "TI/SUR/N",
    "TKWD": "TI/SUR/S", "HG": "TI/SUR/S", "TLT": "TI/SUR/S", "AKOR": "TI/SUR/S",
    "NGS": "TI/SUR/S", "BOT": "TI/SUR/S", "HG STN": "TI/SUR/S", "HG-A": "TI/SUR/S",
    "DUD": "TI/KLBG", "KUI": "TI/KLBG", "GUR": "TI/KLBG", "SVG": "TI/KLBG",
    "BBD": "TI/KLBG", "KLBG": "TI/KLBG", "TJSP": "TI/KLBG", "HHD": "TI/KLBG", "GDGN": "TI/KLBG",
    "HQR": "TI/WADI", "MR": "TI/WADI", "SDB": "TI/WADI", "WADI": "TI/WADI", "SBD": "TI/WADI",
    "WDS": "TI/KWV", "KWV": "TI/KWV", "DHS": "TI/KWV", "KEM": "TI/KWV",
    "BLNI": "TI/KWV", "JEUR": "TI/KWV", "WSD": "TI/KWV", "MADHA": "TI/KWV", "MA": "TI/KWV",
    "PSS": "TI/KWV", "LAUL": "TI/KWV",
    "PPJ": "TI/BGVN", "WSB": "TI/BGVN", "KEU": "TI/BGVN", "JNTR": "TI/BGVN",
    "BGVN": "TI/BGVN", "MLM": "TI/BGVN", "BRB": "TI/BGVN", "DD": "TI/BGVN",
    "SEI": "TI/LUR", "BTW": "TI/LUR", "PJR": "TI/LUR", "DRSV": "TI/LUR",
    "YSI": "TI/LUR", "DKY": "TI/LUR", "OSA": "TI/LUR", "HGL": "TI/LUR", "LUR": "TI/LUR",
    "MRX": "TI/LUR", "LTRR": "TI/LUR", "UMD": "TI/LUR", "CNHL": "TI/LUR", "MGO": "TI/LUR",
    "UPI": "TI/LUR", "KCB": "TI/LUR", "TER": "TI/LUR", "PCP": "TI/LUR",
    "NEI": "TI/LUR", "KRMD": "TI/LUR", "BANL": "TI/LUR", "GANI": "TI/LUR",
    "MLB": "TI/PVR", "PVR": "TI/PVR", "SGLA": "TI/PVR", "JTRD": "TI/PVR",
    "DLGN": "TI/PVR", "KVK": "TI/PVR", "SGRE": "TI/PVR", "ARAG": "TI/PVR", "MRJ": "TI/PVR",
    "MSDG": "TI/PVR", "JVA": "TI/PVR", "GLV": "TI/PVR", "LNP": "TI/PVR", "AGDl": "TI/PVR",
    "BLWD": "TI/PVR", "BDK": "TI/PVR", "BLNK": "TI/PVR", "BBV": "TI/PVR",
    "AHI": "TI/PVR", "BMNI": "TI/PVR", "BHLI": "TI/PVR",
    "LC-6": "TI/LUR", "LC6": "TI/LUR", "LC06": "TI/LUR",
    "LC-47": "TI/LUR", "LC47": "TI/LUR",
    "LC-34": "TI/LUR", "LC34": "TI/LUR",
    "LC-70": "TI/PVR", "LC70": "TI/PVR",
    "LC-40": "TI/KWV", "LC40": "TI/KWV",
    "LC-59": "TI/LUR", "LC59": "TI/LUR",
    "LC-74": "TI/KLBG", "LC74": "TI/KLBG",
}

SNT_ADSTE = {
    "WADI": "ADSTE/KLBG (WADI-HG)", "SDB": "ADSTE/KLBG (WADI-HG)", "MR": "ADSTE/KLBG (WADI-HG)",
    "HQR": "ADSTE/KLBG (WADI-HG)", "KLBG": "ADSTE/KLBG (WADI-HG)", "BBD": "ADSTE/KLBG (WADI-HG)",
    "SVG": "ADSTE/KLBG (WADI-HG)", "HHD": "ADSTE/KLBG (WADI-HG)", "GUR": "ADSTE/KLBG (WADI-HG)",
    "KUI": "ADSTE/KLBG (WADI-HG)", "DUD": "ADSTE/KLBG (WADI-HG)", "BOT": "ADSTE/KLBG (WADI-HG)",
    "AKOR": "ADSTE/KLBG (WADI-HG)", "TLT": "ADSTE/KLBG (WADI-HG)", "HG": "ADSTE/KLBG (WADI-HG)",
    "TJSP": "ADSTE/KLBG (WADI-HG)", "HG STN": "ADSTE/KLBG (WADI-HG)", "HG-A": "ADSTE/KLBG (WADI-HG)",
    "SBD": "ADSTE/KLBG (WADI-HG)", "GDGN": "ADSTE/KLBG (WADI-HG)", "NGS": "ADSTE/KLBG (WADI-HG)",
    "TKWD": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "SUR": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "BALE": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "PK": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "MVE": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "MO": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "MKPT": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "AAG": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "WKA": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "MLB": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "PVR": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "SGLA": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "JTRD": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "DLGN": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "KVK": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "SGRE": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "ARAG": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "MRJ": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "MA": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "MOHOL": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "PAKNI": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "MSDG": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "JVA": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "GLV": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "LNP": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "AGDl": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "BLWD": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "BDK": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "BLNK": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "BBV": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "AHI": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "BMNI": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "BHLI": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "KWV": "ADSTE/KWV-I (KWV-BRB)", "DHS": "ADSTE/KWV-I (KWV-BRB)", "KEM": "ADSTE/KWV-I (KWV-BRB)",
    "BLNI": "ADSTE/KWV-I (KWV-BRB)", "JEUR": "ADSTE/KWV-I (KWV-BRB)", "PPJ": "ADSTE/KWV-I (KWV-BRB)",
    "WSB": "ADSTE/KWV-I (KWV-BRB)", "KEU": "ADSTE/KWV-I (KWV-BRB)", "JNTR": "ADSTE/KWV-I (KWV-BRB)",
    "BGVN": "ADSTE/KWV-I (KWV-BRB)", "MLM": "ADSTE/KWV-I (KWV-BRB)", "BRB": "ADSTE/KWV-I (KWV-BRB)",
    "WDS": "ADSTE/KWV-I (KWV-BRB)", "WSD": "ADSTE/KWV-I (KWV-BRB)", "DD": "ADSTE/KWV-I (KWV-BRB)",
    "MADHA": "ADSTE/KWV-I (KWV-BRB)", "PSS": "ADSTE/KWV-I (KWV-BRB)", "LAUL": "ADSTE/KWV-I (KWV-BRB)",
    "SEI": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "BTW": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "PJR": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "YSI": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "MRX": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "OSA": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "HGL": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "LUR": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "DRSV": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "DKY": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "LTRR": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "UMD": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "CNHL": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "MGO": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "UPI": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "KCB": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "TER": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "PCP": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "NEI": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "KRMD": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "BANL": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "GANI": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "LC-6": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "LC6": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "LC06": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "LC-47": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "LC47": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "LC-34": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "LC34": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "LC-70": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)", "LC70": "ADSTE/SUR (TKWD-MKPT & MLB-MRJ)",
    "LC-40": "ADSTE/KWV-I (KWV-BRB)", "LC40": "ADSTE/KWV-I (KWV-BRB)",
    "LC-59": "ADSTE/KWV-II (LC-34(DKY)-LUR)", "LC59": "ADSTE/KWV-II (LC-34(DKY)-LUR)",
    "LC-74": "ADSTE/KLBG (WADI-HG)", "LC74": "ADSTE/KLBG (WADI-HG)",
}

def get_jurisdiction(station, department):
    if pd.isna(station) or str(station).strip() == "":
        return "Unclassified"
    raw = str(station).strip()
    stn = raw.upper().replace(" ", "")
    if stn in ["HGSTN", "HGA", "HG-A"]:
        stn = "HG"
    if stn == "AGDL":
        stn = "AGDl"
    is_lc = stn.startswith("LC") or stn.startswith("L.C") or stn.startswith("L C")
    if is_lc:
        digits = "".join(ch for ch in stn if ch.isdigit())
        if digits:
            lc_key = f"LC-{int(digits)}"
            lc_key2 = f"LC{int(digits)}"
            candidates = (lc_key, lc_key2, stn, raw, raw.upper())
        else:
            candidates = (stn, raw, raw.upper())
    else:
        candidates = (stn, raw, raw.upper())
    dept = str(department).strip().upper() if pd.notna(department) else ""

    def _lookup(d):
        for k in candidates:
            if k in d:
                return d[k]
        return None

    if "OPTG" in dept or "OPERATING" in dept:
        return _lookup(OPERATING_TI) or "Unclassified"
    if "ENGG" in dept or "ENGINEERING" in dept or "ADEN" in dept:
        return _lookup(ENGG_ADEN) or "Unclassified"
    if any(x in dept for x in ["TRD", "TRACTION", "OHE"]):
        return _lookup(ELECT_TRD_SSE) or "Unclassified"
    if any(x in dept for x in ["ELECT", "ELECTRICAL", "SSE/ELECT"]):
        return _lookup(ELECT_G_SSE) or "Unclassified"
    result = _lookup(SNT_ADSTE)
    if result:
        return result
    if is_lc:
        return _lookup(ENGG_ADEN) or "Unclassified"
    return "Unclassified"

def assign_jurisdiction_fast(df):
    """Vectorized unique-pair mapping instead of row-by-row apply for fast loading."""
    if 'STATION' not in df.columns or 'DEPARTMENT' not in df.columns:
        return pd.Series("Unclassified", index=df.index)
    pairs = df[['STATION', 'DEPARTMENT']].drop_duplicates()
    lookup = {
        (row['STATION'], row['DEPARTMENT']): get_jurisdiction(row['STATION'], row['DEPARTMENT'])
        for _, row in pairs.iterrows()
    }
    return [lookup.get((s, d), "Unclassified") for s, d in zip(df['STATION'], df['DEPARTMENT'])]

# ====================== REPORT FUNCTIONS (CACHED FOR SPEED) ======================
@st.cache_data(ttl=600, show_spinner=False)
def generate_one_page_report(df, from_date, to_date, user_name):
    """Professional multi-page A4 Health Report"""
    buffer = BytesIO()
    NAVY      = '#0D2137'
    PRIMARY   = '#1A5276'
    ACCENT    = '#2874A6'
    TEAL      = '#1E8449'
    LIGHT_BG  = '#FFFFFF'
    CARD_BG   = '#EBF5FB'
    GRAY      = '#5D6D7E'
    DARK      = '#1C2833'
    TABLE_ALT = '#EBF5FB'
    SUB_TEXT  = '#AED6F1'

    total_cases = len(df)
    top_station = "N/A"
    top_station_cases = 0
    top_error = "N/A"
    unique_stn = 0
    pct_change = None

    if not df.empty and 'STATION' in df.columns:
        stn_counts = df['STATION'].value_counts()
        if not stn_counts.empty:
            top_station = str(stn_counts.index[0])
            top_station_cases = int(stn_counts.iloc[0])
        unique_stn = df['STATION'].nunique()

    if not df.empty and 'ERROR MAIN CATEGORY' in df.columns:
        err_counts = df['ERROR MAIN CATEGORY'].value_counts()
        if not err_counts.empty:
            top_error = str(err_counts.index[0])

    if not df.empty and 'DATE' in df.columns:
        try:
            monthly = df.dropna(subset=['DATE']).set_index('DATE').resample('MS').size().astype(float)
            monthly = monthly[monthly.index <= pd.Timestamp(to_date)]
            if len(monthly) >= 2:
                last_val = float(monthly.iloc[-1])
                prev_val = float(monthly.iloc[-2])
                if prev_val > 0:
                    pct_change = ((last_val - prev_val) / prev_val) * 100
        except Exception:
            pass

    dept_title = "All Departments"
    if not df.empty and 'DEPARTMENT' in df.columns:
        unique_depts = df['DEPARTMENT'].dropna().unique()
        if len(unique_depts) == 1:
            dept_title = str(unique_depts[0]).strip()
        elif len(unique_depts) <= 3:
            dept_title = "  |  ".join([str(d).strip() for d in unique_depts])
        else:
            dept_title = f"{len(unique_depts)} Departments (Filtered)"

    period_text = f"Period: {from_date.strftime('%d %b %Y')}  –  {to_date.strftime('%d %b %Y')}"
    gen_text = f"Generated: {datetime.now(IST).strftime('%d %b %Y, %H:%M')} IST   |   By: {user_name}"

    def draw_header_footer(fig, page_num, total_pages):
        header = mpatches.FancyBboxPatch((0, 0.935), 1, 0.065, boxstyle="square,pad=0", facecolor=NAVY, transform=fig.transFigure, clip_on=False)
        fig.add_artist(header)
        fig.text(0.04, 0.968, "DRISHTI", fontsize=15, fontweight='bold', color='white', ha='left', va='center', transform=fig.transFigure)
        fig.text(0.04, 0.948, "Health Report  •  Safety Branch", fontsize=8, color=SUB_TEXT, ha='left', va='center', transform=fig.transFigure)
        fig.text(0.96, 0.968, "Central Railway", fontsize=9.5, fontweight='bold', color='white', ha='right', va='center', transform=fig.transFigure)
        fig.text(0.96, 0.948, "Solapur Division", fontsize=8, color=SUB_TEXT, ha='right', va='center', transform=fig.transFigure)

        footer = mpatches.FancyBboxPatch((0, 0), 1, 0.038, boxstyle="square,pad=0", facecolor=NAVY, transform=fig.transFigure, clip_on=False)
        fig.add_artist(footer)
        fig.text(0.04, 0.019, "Prepared by Safety Branch  |  Central Railway, Solapur Division", fontsize=7.5, color='white', ha='left', va='center', transform=fig.transFigure)
        fig.text(0.96, 0.019, f"CONFIDENTIAL  •  Page {page_num} of {total_pages}", fontsize=7.5, color=SUB_TEXT, ha='right', va='center', transform=fig.transFigure)

    with PdfPages(buffer) as pdf:
        fig1 = plt.figure(figsize=(8.27, 11.69))
        fig1.patch.set_facecolor(LIGHT_BG)
        draw_header_footer(fig1, 1, 2)

        fig1.text(0.04, 0.915, f"Department: {dept_title}", fontsize=10, fontweight='bold', color=PRIMARY, ha='left', va='center', transform=fig1.transFigure)
        fig1.text(0.04, 0.898, period_text, fontsize=8.5, color=GRAY, ha='left', va='center', transform=fig1.transFigure)
        fig1.text(0.96, 0.898, gen_text, fontsize=8, color=GRAY, ha='right', va='center', transform=fig1.transFigure)
        fig1.add_artist(plt.Line2D([0.04, 0.96], [0.888, 0.888], color=ACCENT, linewidth=1.8, transform=fig1.transFigure))

        change_label = "Total Cases"
        if pct_change is not None:
            arrow = "▲" if pct_change > 0 else ("▼" if pct_change < 0 else "●")
            change_label = f"Total Cases  {arrow} {pct_change:+.1f}%"

        metrics = [
            (f"{total_cases:,}", change_label, NAVY),
            (str(top_station)[:13], "Top Station", PRIMARY),
            (f"{top_station_cases:,}", "Top Station Cases", ACCENT),
            (f"{unique_stn}", "Unique Stations", TEAL),
        ]

        for i, (value, label, color) in enumerate(metrics):
            x = 0.04 + i * 0.24
            card = mpatches.FancyBboxPatch((x, 0.805), 0.22, 0.065, boxstyle="round,pad=0.008", facecolor=CARD_BG, edgecolor=color, linewidth=1.6, transform=fig1.transFigure, zorder=2)
            fig1.add_artist(card)
            strip = mpatches.FancyBboxPatch((x, 0.805), 0.009, 0.065, boxstyle="square,pad=0", facecolor=color, transform=fig1.transFigure, zorder=3)
            fig1.add_artist(strip)
            fig1.text(x + 0.115, 0.845, value, fontsize=13.5, fontweight='bold', color=color, ha='center', va='center', transform=fig1.transFigure)
            fig1.text(x + 0.115, 0.820, label, fontsize=7.5, color=GRAY, ha='center', va='center', transform=fig1.transFigure)

        ax1 = fig1.add_axes([0.07, 0.48, 0.52, 0.28])
        if not df.empty and 'STATION' in df.columns:
            top10 = df['STATION'].value_counts().nlargest(10)
            y_pos = np.arange(len(top10))
            colors = plt.cm.Blues(np.linspace(0.45, 0.90, len(top10)))[::-1]
            bars = ax1.barh(y_pos, top10.values[::-1], color=colors, height=0.68, edgecolor='white', linewidth=0.5)
            ax1.set_yticks(y_pos)
            ax1.set_yticklabels(top10.index[::-1], fontsize=8.5)
            ax1.set_xlabel('Number of Cases', fontsize=8.5, color=GRAY)
            ax1.set_title('Top 10 Stations by Cases', fontsize=10.5, fontweight='bold', color=NAVY, pad=6, loc='left')
            ax1.tick_params(axis='x', labelsize=7.5, colors=GRAY)
            ax1.spines['top'].set_visible(False)
            ax1.spines['right'].set_visible(False)
            ax1.xaxis.grid(True, linestyle='--', alpha=0.4, color='#B0BEC5')
            ax1.set_axisbelow(True)
            for bar, val in zip(bars, top10.values[::-1]):
                ax1.text(val + max(top10.values) * 0.015, bar.get_y() + bar.get_height()/2, f'{int(val)}', va='center', fontsize=7.5, color=DARK)
        else:
            ax1.axis('off')

        ax2 = fig1.add_axes([0.66, 0.48, 0.30, 0.28])
        if not df.empty and 'DEPARTMENT' in df.columns:
            dept_counts = df['DEPARTMENT'].value_counts()
            y_pos2 = np.arange(len(dept_counts))
            colors2 = plt.cm.GnBu(np.linspace(0.40, 0.90, len(dept_counts)))[::-1]
            bars2 = ax2.barh(y_pos2, dept_counts.values[::-1], color=colors2, height=0.68, edgecolor='white', linewidth=0.5)
            ax2.set_yticks(y_pos2)
            ax2.set_yticklabels(dept_counts.index[::-1], fontsize=7.5)
            ax2.set_xlabel('Cases', fontsize=8.5, color=GRAY)
            ax2.set_title('Departments', fontsize=10.5, fontweight='bold', color=NAVY, pad=6, loc='left')
            ax2.tick_params(axis='x', labelsize=7.5, colors=GRAY)
            ax2.spines['top'].set_visible(False)
            ax2.spines['right'].set_visible(False)
            ax2.xaxis.grid(True, linestyle='--', alpha=0.4, color='#B0BEC5')
            ax2.set_axisbelow(True)
            for bar, val in zip(bars2, dept_counts.values[::-1]):
                ax2.text(val + max(dept_counts.values) * 0.02, bar.get_y() + bar.get_height()/2, f'{int(val)}', va='center', fontsize=7, color=DARK)
        else:
            ax2.axis('off')

        fig1.text(0.04, 0.445, "KEY INSIGHTS", fontsize=9.5, fontweight='bold', color=NAVY, transform=fig1.transFigure)
        fig1.add_artist(plt.Line2D([0.04, 0.22], [0.438, 0.438], color=ACCENT, linewidth=2.2, transform=fig1.transFigure))

        insights = []
        if total_cases > 0:
            insights.append(f"•  Total of {total_cases:,} cases recorded during the selected period.")
            if pct_change is not None:
                insights.append(f"•  Cases changed by {pct_change:+.1f}% compared to the previous month.")
            if top_station != "N/A":
                pct = (top_station_cases / total_cases) * 100
                insights.append(f"•  {top_station} is the highest contributor with {top_station_cases:,} cases ({pct:.1f}%).")
            if top_error != "N/A":
                err_count = df['ERROR MAIN CATEGORY'].value_counts().iloc[0]
                pct = (err_count / total_cases) * 100
                insights.append(f"•  Most frequent error: {top_error} ({pct:.1f}% of total).")
            if unique_stn > 0:
                top3 = df['STATION'].value_counts().nlargest(3)
                top3_pct = (top3.sum() / total_cases) * 100
                insights.append(f"•  Cases spread across {unique_stn} stations; Top 3 contribute {top3_pct:.1f}%.")

        if not insights:
            insights = ["•  Insufficient data to generate insights."]

        y_pos = 0.420
        for insight in insights[:6]:
            fig1.text(0.04, y_pos, insight, fontsize=8, color=DARK, va='top', transform=fig1.transFigure)
            y_pos -= 0.020

        fig1.text(0.04, 0.285, "ERROR MAIN CATEGORY", fontsize=9.5, fontweight='bold', color=NAVY, transform=fig1.transFigure)
        fig1.add_artist(plt.Line2D([0.04, 0.28], [0.278, 0.278], color=ACCENT, linewidth=2.2, transform=fig1.transFigure))

        if not df.empty and 'ERROR MAIN CATEGORY' in df.columns and total_cases > 0:
            err_sum = df['ERROR MAIN CATEGORY'].value_counts().reset_index()
            err_sum.columns = ['Error Category', 'Cases']
            err_sum['%'] = (err_sum['Cases'] / total_cases * 100).round(1)

            header_bg = mpatches.FancyBboxPatch((0.04, 0.250), 0.92, 0.022, boxstyle="square,pad=0", facecolor=NAVY, transform=fig1.transFigure, clip_on=False)
            fig1.add_artist(header_bg)
            fig1.text(0.06, 0.261, "Error Category", fontsize=8, fontweight='bold', color='white', va='center', transform=fig1.transFigure)
            fig1.text(0.72, 0.261, "Cases", fontsize=8, fontweight='bold', color='white', va='center', transform=fig1.transFigure)
            fig1.text(0.85, 0.261, "% of Total", fontsize=8, fontweight='bold', color='white', va='center', transform=fig1.transFigure)

            y_pos = 0.235
            for idx in range(min(len(err_sum), 8)):
                row = err_sum.iloc[idx]
                bg_color = TABLE_ALT if idx % 2 == 0 else '#FFFFFF'
                row_bg = mpatches.FancyBboxPatch((0.04, y_pos - 0.008), 0.92, 0.020, boxstyle="square,pad=0", facecolor=bg_color, transform=fig1.transFigure, clip_on=False)
                fig1.add_artist(row_bg)
                fig1.text(0.06, y_pos + 0.002, str(row['Error Category'])[:48], fontsize=7.5, color=DARK, va='center', transform=fig1.transFigure)
                fig1.text(0.72, y_pos + 0.002, f"{int(row['Cases']):,}", fontsize=7.5, color=DARK, va='center', transform=fig1.transFigure)
                fig1.text(0.85, y_pos + 0.002, f"{row['%']}%", fontsize=7.5, color=DARK, va='center', transform=fig1.transFigure)
                y_pos -= 0.020

        pdf.savefig(fig1, bbox_inches='tight')
        plt.close(fig1)

        fig2 = plt.figure(figsize=(8.27, 11.69))
        fig2.patch.set_facecolor(LIGHT_BG)
        draw_header_footer(fig2, 2, 2)
        fig2.text(0.04, 0.905, "JURISDICTION BREAKDOWN", fontsize=11, fontweight='bold', color=NAVY, ha='left', va='center', transform=fig2.transFigure)
        fig2.add_artist(plt.Line2D([0.04, 0.96], [0.892, 0.892], color=ACCENT, linewidth=1.8, transform=fig2.transFigure))

        y_pos = 0.850
        if not df.empty and 'JURISDICTION' in df.columns and total_cases > 0:
            jur_sum = df['JURISDICTION'].value_counts().reset_index()
            jur_sum.columns = ['Jurisdiction', 'Cases']
            jur_sum['%'] = (jur_sum['Cases'] / total_cases * 100).round(1)

            header_bg = mpatches.FancyBboxPatch((0.04, y_pos), 0.92, 0.022, boxstyle="square,pad=0", facecolor=NAVY, transform=fig2.transFigure, clip_on=False)
            fig2.add_artist(header_bg)
            fig2.text(0.06, y_pos + 0.011, "Jurisdiction", fontsize=8, fontweight='bold', color='white', va='center', transform=fig2.transFigure)
            fig2.text(0.72, y_pos + 0.011, "Cases", fontsize=8, fontweight='bold', color='white', va='center', transform=fig2.transFigure)
            fig2.text(0.85, y_pos + 0.011, "% of Total", fontsize=8, fontweight='bold', color='white', va='center', transform=fig2.transFigure)
            y_pos -= 0.022

            for idx, row in jur_sum.iterrows():
                if y_pos < 0.08:
                    break
                bg_color = TABLE_ALT if idx % 2 == 0 else '#FFFFFF'
                row_bg = mpatches.FancyBboxPatch((0.04, y_pos - 0.008), 0.92, 0.020, boxstyle="square,pad=0", facecolor=bg_color, transform=fig2.transFigure, clip_on=False)
                fig2.add_artist(row_bg)
                fig2.text(0.06, y_pos + 0.002, str(row['Jurisdiction'])[:52], fontsize=7.5, color=DARK, va='center', transform=fig2.transFigure)
                fig2.text(0.72, y_pos + 0.002, f"{int(row['Cases']):,}", fontsize=7.5, color=DARK, va='center', transform=fig2.transFigure)
                fig2.text(0.85, y_pos + 0.002, f"{row['%']}%", fontsize=7.5, color=DARK, va='center', transform=fig2.transFigure)
                y_pos -= 0.020

        pdf.savefig(fig2, bbox_inches='tight')
        plt.close(fig2)

    buffer.seek(0)
    return buffer.getvalue()

@st.cache_data(ttl=600, show_spinner=False)
def generate_summary_image(df, from_date, to_date, user_name, filter_summary="All Data (No Extra Filters)"):
    """Captures the DRISHTI Overview Dashboard layout (Header, KPIs, Top 15 Stations, Station Table, and 3 Distribution Charts)."""
    fig = plt.figure(figsize=(18, 15.5), facecolor='#F4F7FA')

    NAVY    = '#0B2545'
    PRIMARY = '#134074'
    ACCENT  = '#0288D1'
    GOLD    = '#FFD166'
    GRAY    = '#486581'
    DARK    = '#102A43'
    BORDER  = '#D8E2EC'

    # ========== 1. DRISHTI HEADER BANNER ==========
    header = mpatches.FancyBboxPatch(
        (0.02, 0.915), 0.96, 0.068,
        boxstyle="round,pad=0.004,rounding_size=0.012",
        facecolor=NAVY, edgecolor='none', transform=fig.transFigure
    )
    fig.add_artist(header)

    fig.text(0.04, 0.956, "DRISHTI", fontsize=24, fontweight='bold', color='white',
             ha='left', va='center', transform=fig.transFigure)
    fig.text(0.04, 0.931, "Data Logger Report of Identified Significant Technical Happenings & Insights",
             fontsize=10.5, color='#D9E8F5', ha='left', va='center', transform=fig.transFigure)

    fig.text(0.96, 0.956, "Central Railway  •  Solapur Division", fontsize=12.5, fontweight='bold',
             color=GOLD, ha='right', va='center', transform=fig.transFigure)
    fig.text(0.96, 0.931, f"Safety Branch  |  Generated by: {user_name}",
             fontsize=10, color='#F0F4F8', ha='right', va='center', transform=fig.transFigure)

    # Active Filter & Period Strip
    fig.text(0.025, 0.896, f"Period: {from_date.strftime('%d %b %Y')} – {to_date.strftime('%d %b %Y')}   |   Filters: {filter_summary}",
             fontsize=10, fontweight='bold', color=DARK, ha='left', va='center', transform=fig.transFigure)

    # ========== 2. KPI METRIC CARDS (4 CARDS) ==========
    total = len(df)
    top_stn, top_cases, unique = "N/A", 0, 0
    if not df.empty and 'STATION' in df.columns:
        vc = df['STATION'].value_counts()
        if not vc.empty:
            top_stn = str(vc.index[0])
            top_cases = int(vc.iloc[0])
        unique = df['STATION'].nunique()

    kpis = [
        (f"{total:,}", "Total Cases", PRIMARY),
        (str(top_stn)[:14], "⚠️ Top Station", '#C62828'),
        (f"{top_cases:,}", "Top Station Cases", ACCENT),
        (f"{unique:,}", "Unique Stations", '#00796B'),
    ]

    for i, (val, label, color) in enumerate(kpis):
        x = 0.02 + i * 0.244
        card = mpatches.FancyBboxPatch(
            (x, 0.805), 0.228, 0.072,
            boxstyle="round,pad=0.003,rounding_size=0.01",
            facecolor='#FFFFFF', edgecolor=BORDER, linewidth=1.2, transform=fig.transFigure
        )
        fig.add_artist(card)
        top_bar = plt.Rectangle((x, 0.872), 0.228, 0.005, facecolor=color, transform=fig.transFigure)
        fig.add_artist(top_bar)
        fig.text(x + 0.015, 0.854, label, fontsize=10, fontweight='bold', color=GRAY,
                 ha='left', va='center', transform=fig.transFigure)
        fig.text(x + 0.015, 0.826, val, fontsize=19, fontweight='bold', color=NAVY,
                 ha='left', va='center', transform=fig.transFigure)

    # Helper for Section Card + Header
    def draw_section_card(x, y, w, h, title):
        box = mpatches.FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.003,rounding_size=0.01",
            facecolor='#FFFFFF', edgecolor=BORDER, linewidth=1.2, transform=fig.transFigure
        )
        fig.add_artist(box)
        hdr = plt.Rectangle((x + 0.012, y + h - 0.036), w - 0.024, 0.026,
                            facecolor='#EBF1F6', edgecolor='none', transform=fig.transFigure)
        fig.add_artist(hdr)
        accent = plt.Rectangle((x + 0.012, y + h - 0.036), 0.004, 0.026,
                               facecolor=PRIMARY, edgecolor='none', transform=fig.transFigure)
        fig.add_artist(accent)
        fig.text(x + 0.022, y + h - 0.023, title, fontsize=11.5, fontweight='bold',
                 color=NAVY, ha='left', va='center', transform=fig.transFigure)

    # ========== 3. MIDDLE ROW: TOP 15 STATIONS (LEFT) + STATION SUMMARY TABLE (RIGHT) ==========
    draw_section_card(0.02, 0.415, 0.58, 0.370, "Top 15 Stations by Cases")
    ax1 = fig.add_axes([0.055, 0.455, 0.525, 0.285])
    ax1.set_facecolor('#FFFFFF')
    if not df.empty and 'STATION' in df.columns:
        top15 = df['STATION'].value_counts().nlargest(15)
        x_pos = np.arange(len(top15))
        norm = plt.Normalize(top15.min(), top15.max() if top15.max() != top15.min() else top15.max() + 1)
        colors = plt.cm.RdYlGn_r(norm(top15.values))
        bars = ax1.bar(x_pos, top15.values, color=colors, width=0.65, edgecolor='white')
        ax1.set_xticks(x_pos)
        ax1.set_xticklabels(top15.index, fontsize=9.5, rotation=40, ha='right', color=DARK)
        ax1.set_ylabel("Cases", fontsize=10, color=GRAY)
        ax1.set_ylim(0, top15.max() * 1.16)
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        ax1.yaxis.grid(True, linestyle='--', alpha=0.35, color='#B0BEC5')
        ax1.set_axisbelow(True)
        for bar, val in zip(bars, top15.values):
            ax1.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + top15.max() * 0.02,
                     f"{int(val):,}", ha='center', va='bottom', fontsize=8.5, fontweight='bold', color=DARK)
    else:
        ax1.axis('off')

    # Station Summary Table (Top 14 rows to fit cleanly)
    draw_section_card(0.615, 0.415, 0.365, 0.370, "Station Summary (Top Stations)")
    if not df.empty and 'STATION' in df.columns:
        stn_sum = df.groupby('STATION').size().reset_index(name='Cases').sort_values('Cases', ascending=False).head(13)
        y_tbl = 0.728
        # Table Header
        fig.add_artist(plt.Rectangle((0.630, y_tbl - 0.011), 0.335, 0.022, facecolor=PRIMARY, transform=fig.transFigure))
        fig.text(0.640, y_tbl, "STATION", fontsize=9.5, fontweight='bold', color='white', va='center', transform=fig.transFigure)
        fig.text(0.950, y_tbl, "CASES", fontsize=9.5, fontweight='bold', color='white', ha='right', va='center', transform=fig.transFigure)
        y_tbl -= 0.023
        max_c = stn_sum['Cases'].max() if not stn_sum.empty else 1
        for idx, row in stn_sum.iterrows():
            bg = '#FFF8E1' if row['Cases'] >= max_c * 0.6 else ('#F8FAFC' if idx % 2 == 0 else '#FFFFFF')
            fig.add_artist(plt.Rectangle((0.630, y_tbl - 0.010), 0.335, 0.021, facecolor=bg, edgecolor='#E2E8F0', linewidth=0.4, transform=fig.transFigure))
            fig.text(0.640, y_tbl, str(row['STATION'])[:24], fontsize=9, fontweight='bold', color=DARK, va='center', transform=fig.transFigure)
            fig.text(0.950, y_tbl, f"{int(row['Cases']):,}", fontsize=9, fontweight='bold', color=DARK, ha='right', va='center', transform=fig.transFigure)
            y_tbl -= 0.0215

    # ========== 4. BOTTOM ROW: 3 DISTRIBUTION CHARTS ==========
    def draw_hbar_panel(x, w, title, series_data, cmap_name):
        draw_section_card(x, 0.045, w, 0.350, title)
        ax = fig.add_axes([x + 0.115, 0.075, w - 0.145, 0.265])
        ax.set_facecolor('#FFFFFF')
        if not series_data.empty:
            s_plot = series_data.iloc[::-1]
            y_pos = np.arange(len(s_plot))
            colors = plt.get_cmap(cmap_name)(np.linspace(0.42, 0.88, len(s_plot)))
            bars = ax.barh(y_pos, s_plot.values, color=colors, height=0.62)
            ax.set_yticks(y_pos)
            ax.set_yticklabels([str(lbl)[:22] + (".." if len(str(lbl)) > 22 else "") for lbl in s_plot.index], fontsize=8.5, color=DARK)
            ax.set_xlim(0, s_plot.max() * 1.22)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.xaxis.grid(True, linestyle='--', alpha=0.35, color='#B0BEC5')
            ax.set_axisbelow(True)
            ax.tick_params(axis='x', labelsize=8.5, colors=GRAY)
            for bar, val in zip(bars, s_plot.values):
                ax.text(val + s_plot.max() * 0.02, bar.get_y() + bar.get_height() / 2,
                        f"{int(val):,}", va='center', fontsize=8.5, fontweight='bold', color=DARK)
        else:
            ax.axis('off')

    dept_s = df['DEPARTMENT'].value_counts().head(10) if ('DEPARTMENT' in df.columns and not df.empty) else pd.Series(dtype=int)
    err_s  = df['ERROR MAIN CATEGORY'].value_counts().head(10) if ('ERROR MAIN CATEGORY' in df.columns and not df.empty) else pd.Series(dtype=int)
    jur_s  = df['JURISDICTION'].value_counts().head(10) if ('JURISDICTION' in df.columns and not df.empty) else pd.Series(dtype=int)

    draw_hbar_panel(0.020, 0.310, "Department-wise", dept_s, "Blues")
    draw_hbar_panel(0.345, 0.310, "Error Main Category (Top 10)", err_s, "Oranges")
    draw_hbar_panel(0.670, 0.310, "Jurisdiction-wise (Top 10)", jur_s, "YlGnBu")

    # ========== 5. FOOTER ==========
    footer = plt.Rectangle((0, 0), 1, 0.028, transform=fig.transFigure, facecolor=NAVY, clip_on=False)
    fig.add_artist(footer)
    fig.text(0.025, 0.014, "DRISHTI  |  Safety Branch, Central Railway, Solapur Division  •  CONFIDENTIAL",
             fontsize=9, color='white', va='center', transform=fig.transFigure)
    fig.text(0.975, 0.014, f"Snapshot: {datetime.now(IST).strftime('%d %b %Y, %H:%M')} IST",
             fontsize=9, color=GOLD, ha='right', va='center', transform=fig.transFigure)

    buf = BytesIO()
    fig.savefig(buf, format='png', dpi=160, bbox_inches='tight', facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()
    
@st.cache_data(ttl=600, show_spinner=False)
def generate_executive_summary_pptx(df, from_date, to_date, user_name):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    NAVY      = RGBColor(0x0D, 0x21, 0x37)
    PRIMARY   = RGBColor(0x01, 0x57, 0x9B)
    ACCENT    = RGBColor(0x02, 0x88, 0xD1)
    WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
    OFF_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    DARK      = RGBColor(0x0D, 0x1B, 0x2A)
    GRAY      = RGBColor(0x54, 0x6E, 0x7A)
    GOLD      = RGBColor(0xFF, 0xC1, 0x07)
    TEAL      = RGBColor(0x00, 0x79, 0x6B)

    blank_layout = prs.slide_layouts[6]
    TOTAL_PAGES = 8

    def add_shape(slide, left, top, width, height, fill_color):
        shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
        shape.line.fill.background()
        return shape

    def add_text_box(slide, left, top, width, height, text, font_size=14, bold=False, color=DARK, align=PP_ALIGN.LEFT):
        txBox = slide.shapes.add_textbox(left, top, width, height)
        tf = txBox.text_frame
        tf.word_wrap = True
        tf.auto_size = MSO_AUTO_SIZE.TEXT_TO_FIT_SHAPE
        p = tf.paragraphs[0]
        p.text = text
        p.font.size = Pt(font_size)
        p.font.bold = bold
        p.font.color.rgb = color
        p.font.name = "Calibri"
        p.alignment = align
        return txBox

    def add_content_header_footer(slide, page_num, total_pages=TOTAL_PAGES):
        add_shape(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.80), NAVY)
        add_text_box(slide, Inches(0.4), Inches(0.18), Inches(6), Inches(0.40), "DRISHTI", 20, True, WHITE)
        add_text_box(slide, Inches(0.4), Inches(0.50), Inches(7), Inches(0.25), "Safety Branch  •  Solapur Division", 11, False, RGBColor(0x90, 0xCA, 0xF9))
        add_text_box(slide, Inches(9.0), Inches(0.22), Inches(4.0), Inches(0.30), "Central Railway", 13, True, WHITE, PP_ALIGN.RIGHT)
        add_text_box(slide, Inches(9.0), Inches(0.50), Inches(4.0), Inches(0.25), "Solapur Division", 11, False, RGBColor(0x90, 0xCA, 0xF9), PP_ALIGN.RIGHT)
        add_shape(slide, Inches(0), Inches(0.80), Inches(13.333), Inches(0.03), GOLD)

        add_shape(slide, Inches(0), Inches(7.10), Inches(13.333), Inches(0.40), NAVY)
        add_text_box(slide, Inches(0.4), Inches(7.18), Inches(8), Inches(0.25), f"Prepared by: {user_name}  |  Safety Branch, Solapur Division", 10, False, WHITE)
        add_text_box(slide, Inches(9.5), Inches(7.18), Inches(3.5), Inches(0.25), f"CONFIDENTIAL  •  Page {page_num} of {total_pages}", 10, False, RGBColor(0x90, 0xCA, 0xF9), PP_ALIGN.RIGHT)

    total_cases = len(df)
    top_stn, top_stn_cases, unique_stn = "N/A", 0, 0
    if not df.empty and 'STATION' in df.columns:
        vc = df['STATION'].value_counts()
        if not vc.empty:
            top_stn = str(vc.index[0])
            top_stn_cases = int(vc.iloc[0])
        unique_stn = df['STATION'].nunique()

    s1 = prs.slides.add_slide(blank_layout)
    add_shape(s1, Inches(0), Inches(0), Inches(13.333), Inches(7.5), NAVY)
    add_shape(s1, Inches(4.5), Inches(2.15), Inches(4.3), Inches(0.04), GOLD)
    add_shape(s1, Inches(4.5), Inches(4.55), Inches(4.3), Inches(0.04), GOLD)
    add_text_box(s1, Inches(0.5), Inches(2.40), Inches(12.3), Inches(0.90), "DRISHTI", 54, True, WHITE, PP_ALIGN.CENTER)
    add_text_box(s1, Inches(1.0), Inches(3.40), Inches(11.3), Inches(0.70), "Data Logger Report of Identified Significant\nTechnical Happenings & Insights", 16, False, RGBColor(0xB3, 0xE5, 0xFC), PP_ALIGN.CENTER)
    add_text_box(s1, Inches(1.0), Inches(4.80), Inches(11.3), Inches(0.40), "Safety Branch", 18, True, GOLD, PP_ALIGN.CENTER)
    add_text_box(s1, Inches(1.0), Inches(5.30), Inches(11.3), Inches(0.35), "Central Railway  •  Solapur Division", 14, False, RGBColor(0x90, 0xCA, 0xF9), PP_ALIGN.CENTER)
    add_text_box(s1, Inches(1.0), Inches(6.70), Inches(11.3), Inches(0.30), "CONFIDENTIAL – For Official Use Only", 11, False, RGBColor(0x64, 0xB5, 0xF6), PP_ALIGN.CENTER)

    s2 = prs.slides.add_slide(blank_layout)
    add_shape(s2, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s2, 2)
    period = f"{from_date.strftime('%d %b %Y')}  –  {to_date.strftime('%d %b %Y')}"
    add_text_box(s2, Inches(0.4), Inches(1.05), Inches(8), Inches(0.28), "Department: All Departments", 12, True, NAVY)
    add_text_box(s2, Inches(0.4), Inches(1.30), Inches(8), Inches(0.25), f"Period: {period}", 10, False, GRAY)
    add_shape(s2, Inches(0.4), Inches(1.60), Inches(12.5), Inches(0.02), GOLD)

    kpis = [
        (f"{total_cases:,}", "Total Cases", NAVY),
        (top_stn, "Top Station", PRIMARY),
        (f"{top_stn_cases:,}", "Top Station Cases", ACCENT),
        (str(unique_stn), "Unique Stations", TEAL),
    ]
    card_w = Inches(2.9)
    for i, (val, label, color) in enumerate(kpis):
        left = Inches(0.4 + i * 3.2)
        add_shape(s2, left, Inches(1.85), card_w, Inches(1.10), WHITE)
        add_shape(s2, left, Inches(1.85), Inches(0.09), Inches(1.10), color)
        add_text_box(s2, left + Inches(0.2), Inches(2.00), card_w - Inches(0.3), Inches(0.50), val, 24, True, NAVY, PP_ALIGN.CENTER)
        add_text_box(s2, left + Inches(0.2), Inches(2.50), card_w - Inches(0.3), Inches(0.30), label, 12, False, GRAY, PP_ALIGN.CENTER)

    add_shape(s2, Inches(0.4), Inches(3.20), Inches(6.1), Inches(3.55), WHITE)
    add_text_box(s2, Inches(0.6), Inches(3.35), Inches(5.7), Inches(0.32), "TOP 8 STATIONS", 13, True, PRIMARY)
    if not df.empty and 'STATION' in df.columns:
        top8 = df['STATION'].value_counts().head(8)
        y = 3.80
        for stn, cnt in top8.items():
            pct = (cnt / total_cases * 100) if total_cases else 0
            add_text_box(s2, Inches(0.7), Inches(y), Inches(3.0), Inches(0.28), str(stn)[:20], 12, False, DARK)
            add_text_box(s2, Inches(3.9), Inches(y), Inches(1.2), Inches(0.28), f"{cnt:,}", 12, True, PRIMARY, PP_ALIGN.RIGHT)
            add_text_box(s2, Inches(5.2), Inches(y), Inches(1.0), Inches(0.28), f"{pct:.1f}%", 11, False, GRAY, PP_ALIGN.RIGHT)
            y += 0.33

    add_shape(s2, Inches(6.8), Inches(3.20), Inches(6.1), Inches(3.55), WHITE)
    add_text_box(s2, Inches(7.0), Inches(3.35), Inches(5.7), Inches(0.32), "TOP ERROR CATEGORIES", 13, True, PRIMARY)
    if not df.empty and 'ERROR MAIN CATEGORY' in df.columns:
        top_err = df['ERROR MAIN CATEGORY'].value_counts().head(8)
        y = 3.80
        for err, cnt in top_err.items():
            pct = (cnt / total_cases * 100) if total_cases else 0
            add_text_box(s2, Inches(7.1), Inches(y), Inches(3.5), Inches(0.28), str(err)[:28], 12, False, DARK)
            add_text_box(s2, Inches(10.7), Inches(y), Inches(1.0), Inches(0.28), f"{cnt:,}", 12, True, PRIMARY, PP_ALIGN.RIGHT)
            add_text_box(s2, Inches(11.8), Inches(y), Inches(0.9), Inches(0.28), f"{pct:.1f}%", 11, False, GRAY, PP_ALIGN.RIGHT)
            y += 0.33

    def create_multicolor_vbar(categories, values, palette="mixed"):
        fig, ax = plt.subplots(figsize=(11, 4.55), facecolor='#FFFFFF')
        x = np.arange(len(categories))
        if palette == "stations":
            colors = ['#01579B', '#0277BD', '#0288D1', '#039BE5', '#00ACC1', '#00897B', '#43A047', '#7CB342', '#C0CA33', '#F9A825']
        elif palette == "errors":
            colors = ['#C62828', '#D84315', '#EF6C00', '#F9A825', '#FDD835', '#7CB342', '#00897B', '#0277BD']
        else:
            colors = ['#01579B', '#00695C', '#4527A0', '#C62828', '#EF6C00', '#546E7A']
        bars = ax.bar(x, values, color=colors[:len(categories)], width=0.65, edgecolor='white')
        ax.set_xticks(x)
        wrapped = ["\n".join(textwrap.wrap(str(l).replace("\n", " ").strip(), width=14, break_long_words=False)) for l in categories]
        ax.set_xticklabels(wrapped, fontsize=9, ha='center', color='#0D1B2A')
        ax.set_ylabel("Number of Cases", fontsize=11, color='#546E7A')
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.yaxis.grid(True, linestyle='--', alpha=0.35)
        ax.set_axisbelow(True)
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + (max(values)*0.02 if values else 0.5), f'{int(val)}', ha='center', va='bottom', fontsize=9.5, color='#0D2137')
        plt.tight_layout(rect=[0.02, 0.16, 0.99, 0.98])
        buf = BytesIO()
        fig.savefig(buf, format='png', dpi=140, bbox_inches='tight')
        plt.close(fig)
        buf.seek(0)
        return buf

    def create_hbar_pct(labels, values):
        fig, ax = plt.subplots(figsize=(11, 4.6), facecolor='#FFFFFF')
        y = np.arange(len(labels))
        colors = plt.cm.Blues(np.linspace(0.45, 0.90, len(labels)))[::-1]
        bars = ax.barh(y, values, color=colors, height=0.62, edgecolor='white')
        ax.set_yticks(y)
        ax.set_yticklabels([str(l)[:28] for l in labels], fontsize=9.5)
        ax.set_xlabel("% of Total Cases", fontsize=10.5, color='#546E7A')
        ax.set_xlim(0, max(values) * 1.18 if len(values) else 10)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.xaxis.grid(True, linestyle='--', alpha=0.35)
        ax.set_axisbelow(True)
        for bar, val in zip(bars, values):
            ax.text(val + (max(values)*0.015 if values else 0.1), bar.get_y() + bar.get_height()/2, f"{val:.1f}%", va='center', fontsize=9.5, color='#0D1B2A')
        plt.tight_layout()
        buf = BytesIO()
        fig.savefig(buf, format='png', dpi=140, bbox_inches='tight')
        plt.close(fig)
        buf.seek(0)
        return buf

    def create_heatmap(pivot_df):
        fig, ax = plt.subplots(figsize=(11.5, 4.7), facecolor='#FFFFFF')
        data = pivot_df.values.astype(float)
        im = ax.imshow(data, cmap='YlOrRd', aspect='auto')
        ax.set_xticks(np.arange(pivot_df.shape[1]))
        ax.set_yticks(np.arange(pivot_df.shape[0]))
        ax.set_xticklabels([str(c)[:14] for c in pivot_df.columns], fontsize=8.5, rotation=30, ha='right')
        ax.set_yticklabels([str(r)[:22] for r in pivot_df.index], fontsize=8.5)
        vmax = data.max() if data.size else 1
        for i in range(data.shape[0]):
            for j in range(data.shape[1]):
                val = int(data[i, j])
                if val > 0:
                    ax.text(j, i, str(val), ha='center', va='center', color='white' if data[i, j] > vmax * 0.55 else '#0D1B2A', fontsize=8.5)
        ax.set_title("Cases by Error Category x Department", fontsize=11.5, color='#01579B', pad=8)
        plt.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
        plt.tight_layout()
        buf = BytesIO()
        fig.savefig(buf, format='png', dpi=140, bbox_inches='tight')
        plt.close(fig)
        buf.seek(0)
        return buf

    s3 = prs.slides.add_slide(blank_layout)
    add_shape(s3, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s3, 3)
    add_text_box(s3, Inches(0.4), Inches(1.05), Inches(12), Inches(0.35), "Top 10 Stations by Cases", 16, True, NAVY)
    if not df.empty and 'STATION' in df.columns:
        top10 = df['STATION'].value_counts().head(10)
        s3.shapes.add_picture(create_multicolor_vbar(list(top10.index), list(top10.values), "stations"), Inches(0.5), Inches(1.60), width=Inches(12.3))

    s4 = prs.slides.add_slide(blank_layout)
    add_shape(s4, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s4, 4)
    add_text_box(s4, Inches(0.4), Inches(1.05), Inches(12), Inches(0.35), "Top Error Categories", 16, True, NAVY)
    if not df.empty and 'ERROR MAIN CATEGORY' in df.columns:
        top_err = df['ERROR MAIN CATEGORY'].value_counts().head(8)
        s4.shapes.add_picture(create_multicolor_vbar([str(x) for x in top_err.index], list(top_err.values), "errors"), Inches(0.5), Inches(1.60), width=Inches(12.3))

    s5 = prs.slides.add_slide(blank_layout)
    add_shape(s5, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s5, 5)
    add_text_box(s5, Inches(0.4), Inches(1.05), Inches(12), Inches(0.35), "Department-wise Cases", 16, True, NAVY)
    if not df.empty and 'DEPARTMENT' in df.columns:
        dept = df['DEPARTMENT'].value_counts().head(8)
        s5.shapes.add_picture(create_multicolor_vbar([str(x) for x in dept.index], list(dept.values), "depts"), Inches(0.5), Inches(1.60), width=Inches(12.3))

    s6 = prs.slides.add_slide(blank_layout)
    add_shape(s6, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s6, 6)
    add_text_box(s6, Inches(0.4), Inches(1.05), Inches(12), Inches(0.35), "Department Contribution Analysis (% of Total Cases)", 16, True, NAVY)
    if not df.empty and 'DEPARTMENT' in df.columns and total_cases > 0:
        dept_counts = df['DEPARTMENT'].value_counts()
        pcts = (dept_counts / total_cases * 100).round(1)
        s6.shapes.add_picture(create_hbar_pct(list(pcts.index[:8]), list(pcts.values[:8])), Inches(0.35), Inches(1.55), width=Inches(7.6))
        add_shape(s6, Inches(8.2), Inches(1.55), Inches(4.7), Inches(5.2), WHITE)
        add_text_box(s6, Inches(8.4), Inches(1.70), Inches(4.3), Inches(0.30), "CONTRIBUTION TABLE", 12, True, PRIMARY)
        y = 2.15
        for dept_name, cnt in dept_counts.head(10).items():
            pct = (cnt / total_cases * 100)
            add_text_box(s6, Inches(8.4), Inches(y), Inches(2.4), Inches(0.28), str(dept_name)[:20], 11, False, DARK)
            add_text_box(s6, Inches(10.7), Inches(y), Inches(0.9), Inches(0.28), f"{cnt:,}", 11, True, PRIMARY, PP_ALIGN.RIGHT)
            add_text_box(s6, Inches(11.6), Inches(y), Inches(1.0), Inches(0.28), f"{pct:.1f}%", 11, False, GRAY, PP_ALIGN.RIGHT)
            y += 0.30

    s7 = prs.slides.add_slide(blank_layout)
    add_shape(s7, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s7, 7)
    add_text_box(s7, Inches(0.4), Inches(1.05), Inches(12), Inches(0.35), "Error Category Contribution by Department", 16, True, NAVY)
    if not df.empty and 'ERROR MAIN CATEGORY' in df.columns and 'DEPARTMENT' in df.columns:
        top_errors = df['ERROR MAIN CATEGORY'].value_counts().head(8).index.tolist()
        top_depts = df['DEPARTMENT'].value_counts().head(6).index.tolist()
        sub = df[df['ERROR MAIN CATEGORY'].isin(top_errors) & df['DEPARTMENT'].isin(top_depts)]
        if not sub.empty:
            pivot = sub.groupby(['ERROR MAIN CATEGORY', 'DEPARTMENT']).size().unstack(fill_value=0).reindex(index=top_errors, columns=top_depts, fill_value=0)
            s7.shapes.add_picture(create_heatmap(pivot), Inches(0.4), Inches(1.55), width=Inches(12.5))

    s8 = prs.slides.add_slide(blank_layout)
    add_shape(s8, Inches(0), Inches(0), Inches(13.333), Inches(7.5), OFF_WHITE)
    add_content_header_footer(s8, 8)
    add_text_box(s8, Inches(0.4), Inches(1.05), Inches(12), Inches(0.35), "Top Errors within each Department", 16, True, NAVY)
    if not df.empty and 'DEPARTMENT' in df.columns and 'ERROR MAIN CATEGORY' in df.columns:
        top_depts = df['DEPARTMENT'].value_counts().head(4).index.tolist()
        col_w = 3.05
        for idx, dept_name in enumerate(top_depts):
            left = 0.35 + idx * (col_w + 0.15)
            add_shape(s8, Inches(left), Inches(1.55), Inches(col_w), Inches(5.25), WHITE)
            add_shape(s8, Inches(left), Inches(1.55), Inches(col_w), Inches(0.42), PRIMARY)
            add_text_box(s8, Inches(left + 0.08), Inches(1.62), Inches(col_w - 0.16), Inches(0.32), str(dept_name)[:22], 11, True, WHITE, PP_ALIGN.CENTER)
            dept_df = df[df['DEPARTMENT'] == dept_name]
            dept_total = len(dept_df)
            err_vc = dept_df['ERROR MAIN CATEGORY'].value_counts().head(6)
            y = 2.15
            add_text_box(s8, Inches(left + 0.1), Inches(y), Inches(col_w - 0.2), Inches(0.25), f"Total: {dept_total:,} cases", 10, False, GRAY)
            y += 0.35
            for err, cnt in err_vc.items():
                pct = (cnt / dept_total * 100) if dept_total else 0
                add_text_box(s8, Inches(left + 0.12), Inches(y), Inches(col_w - 1.4), Inches(0.28), str(err)[:20], 10, False, DARK)
                add_text_box(s8, Inches(left + col_w - 1.25), Inches(y), Inches(0.55), Inches(0.28), f"{cnt}", 10, True, PRIMARY, PP_ALIGN.RIGHT)
                add_text_box(s8, Inches(left + col_w - 0.70), Inches(y), Inches(0.55), Inches(0.28), f"{pct:.0f}%", 10, False, GRAY, PP_ALIGN.RIGHT)
                y += 0.32

    buffer = BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()

# ====================== FORECASTING & ANALYTICS HELPERS ======================
def get_global_month_index(df):
    if df is None or df.empty or 'DATE' not in df.columns:
        return pd.DatetimeIndex([])
    d = df.dropna(subset=['DATE'])
    if d.empty:
        return pd.DatetimeIndex([])
    start = d['DATE'].min().to_period('M').to_timestamp()
    end = d['DATE'].max().to_period('M').to_timestamp()
    return pd.date_range(start, end, freq='MS')

def build_monthly_series(df, how="count", full_index=None):
    if df is None or df.empty or 'DATE' not in df.columns:
        return pd.Series(dtype=float)
    d = df.dropna(subset=['DATE'])
    if d.empty:
        return pd.Series(dtype=float)
    series = d.set_index('DATE').sort_index().resample('MS').size().astype(float)
    if full_index is not None and len(full_index) > 0:
        series = series.reindex(full_index, fill_value=0.0)
    return series

def trim_incomplete_current_month(series):
    if series.empty:
        return series
    now = pd.Timestamp.now()
    current_month_start = pd.Timestamp(year=now.year, month=now.month, day=1)
    if series.index[-1] == current_month_start:
        return series.iloc[:-1]
    return series

def write_styled_sheet(writer, df, sheet_name, header_color="#134074"):
    workbook = writer.book
    df.to_excel(writer, index=False, sheet_name=sheet_name, header=False, startrow=1)
    worksheet = writer.sheets[sheet_name]
    header_fmt = workbook.add_format({'bold': True, 'font_color': 'white', 'bg_color': header_color, 'border': 1, 'align': 'center', 'valign': 'vcenter', 'text_wrap': True})
    text_fmt = workbook.add_format({'border': 1, 'valign': 'vcenter'})
    number_fmt = workbook.add_format({'border': 1, 'valign': 'vcenter', 'num_format': '#,##0'})
    date_fmt = workbook.add_format({'border': 1, 'valign': 'vcenter', 'num_format': 'dd-mmm-yyyy'})
    for col_idx, col_name in enumerate(df.columns):
        worksheet.write(0, col_idx, str(col_name), header_fmt)
        series = df[col_name]
        if pd.api.types.is_datetime64_any_dtype(series) or str(col_name).strip().upper() == 'DATE':
            cell_fmt = date_fmt
        elif pd.api.types.is_numeric_dtype(series):
            cell_fmt = number_fmt
        else:
            cell_fmt = text_fmt
        content_len = int(series.astype(str).map(len).max()) if len(series) else 0
        width = min(max(max(content_len, len(str(col_name))) + 2, 10), 45)
        worksheet.set_column(col_idx, col_idx, width, cell_fmt)
    worksheet.set_row(0, 30)
    worksheet.freeze_panes(1, 0)
    if len(df) > 0:
        worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)
    return worksheet

def _linear_forecast(series, periods):
    y = series.values.astype(float)
    x = np.arange(len(y), dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    fitted = slope * x + intercept
    future_x = np.arange(len(y), len(y) + periods, dtype=float)
    vals = slope * future_x + intercept
    resid = float(np.std(y - fitted, ddof=0))
    return vals, "Linear trend regression", resid

def forecast_series(series, periods=3):
    series = series.dropna().astype(float)
    n = len(series)
    if n == 0:
        return pd.Series(dtype=float), "No data", 0.0
    future_idx = pd.date_range(series.index[-1] + pd.DateOffset(months=1), periods=periods, freq='MS')
    if n < 4:
        vals = np.repeat(float(series.iloc[-1]), periods)
        method = "Naive (last observed month)"
        resid = float(series.std(ddof=0)) if n > 1 else 0.0
    elif STATSMODELS_AVAILABLE and n >= 24:
        try:
            model = ExponentialSmoothing(series, trend="add", seasonal="add", seasonal_periods=12, damped_trend=True, initialization_method="estimated").fit(optimized=True)
            vals = np.asarray(model.forecast(periods), dtype=float)
            resid = float(np.std(series.values - np.asarray(model.fittedvalues, dtype=float), ddof=0))
            method = "Holt-Winters (damped trend + seasonality)"
        except Exception:
            vals, method, resid = _linear_forecast(series, periods)
    elif STATSMODELS_AVAILABLE and n >= 6:
        try:
            model = ExponentialSmoothing(series, trend="add", damped_trend=True, initialization_method="estimated").fit(optimized=True)
            vals = np.asarray(model.forecast(periods), dtype=float)
            resid = float(np.std(series.values - np.asarray(model.fittedvalues, dtype=float), ddof=0))
            method = "Holt exponential smoothing"
        except Exception:
            vals, method, resid = _linear_forecast(series, periods)
    else:
        vals, method, resid = _linear_forecast(series, periods)
    vals = np.clip(np.round(vals), 0, None)
    return pd.Series(vals, index=future_idx), method, resid

def backtest_mape(series, horizon=3):
    series = series.dropna().astype(float)
    if len(series) < horizon + 4:
        return None
    train, test = series.iloc[:-horizon], series.iloc[-horizon:]
    pred, _, _ = forecast_series(train, horizon)
    if pred.empty:
        return None
    mask = test.values > 0
    if not mask.any():
        return None
    return float(np.mean(np.abs((test.values[mask] - pred.values[:len(test)][mask]) / test.values[mask])) * 100)

@st.cache_data(ttl=600, show_spinner=False)
def forecast_by_group(df, group_col, how, horizon, top_n=10, full_index=None):
    if df.empty or group_col not in df.columns:
        return pd.DataFrame()
    ranking = df.groupby(group_col).size()
    rows = []
    for g in ranking.sort_values(ascending=False).head(top_n).index:
        s = build_monthly_series(df[df[group_col] == g], how="count", full_index=full_index)
        s = trim_incomplete_current_month(s)
        if s.empty:
            continue
        fc, method, _ = forecast_series(s, horizon)
        row = {group_col: g, "Last month (actual)": int(s.iloc[-1])}
        for dt, v in fc.items():
            row[dt.strftime('%b %Y')] = int(v)
        row["Forecast total"] = int(fc.sum()) if not fc.empty else 0
        row["Model"] = method
        rows.append(row)
    return pd.DataFrame(rows)

def define_error_severity():
    return {
        "SIGNAL FAILURE": 4, "POINT FAILURE": 4, "TRACK CIRCUIT FAILURE": 3,
        "AXLE COUNTER FAILURE": 3, "LC GATE FAILURE": 4, "POWER SUPPLY FAILURE": 3,
        "COMMUNICATION FAILURE": 2, "OTHER": 1,
    }

@st.cache_data(ttl=600, show_spinner=False)
def calculate_station_risk_scores(df, lookback_days=90, severity_map=None):
    if df.empty or 'STATION' not in df.columns or 'DATE' not in df.columns:
        return pd.DataFrame()
    if severity_map is None:
        severity_map = define_error_severity()
    cutoff = pd.Timestamp.now(tz=None) - pd.Timedelta(days=lookback_days)
    recent = df[df['DATE'] >= cutoff].copy()
    if recent.empty:
        return pd.DataFrame()
    vol = recent.groupby('STATION').size().rename('cases_recent')
    monthly = (recent.dropna(subset=['DATE']).assign(ym=lambda x: x['DATE'].dt.to_period('M')).groupby(['STATION', 'ym']).size().reset_index(name='cnt'))
    trend_scores = {}
    for stn, grp in monthly.groupby('STATION'):
        if len(grp) >= 2:
            x = np.arange(len(grp))
            trend_scores[stn] = np.polyfit(x, grp['cnt'].values, 1)[0]
        else:
            trend_scores[stn] = 0.0
    trend = pd.Series(trend_scores, name='trend_slope')
    if 'ERROR MAIN CATEGORY' in recent.columns:
        recent['sev'] = recent['ERROR MAIN CATEGORY'].map(lambda x: severity_map.get(str(x).strip().upper(), 1))
        sev = recent.groupby('STATION')['sev'].mean().rename('avg_severity')
    else:
        sev = pd.Series(1.0, index=vol.index, name='avg_severity')
    risk_df = pd.concat([vol, trend, sev], axis=1).fillna(0)
    def norm(s):
        if s.max() == s.min():
            return pd.Series(50.0, index=s.index)
        return 100 * (s - s.min()) / (s.max() - s.min())
    risk_df['vol_score'] = norm(risk_df['cases_recent'])
    risk_df['trend_score'] = norm(risk_df['trend_slope'].clip(lower=0))
    risk_df['sev_score'] = norm(risk_df['avg_severity'])
    risk_df['Risk Score'] = (0.40 * risk_df['vol_score'] + 0.30 * risk_df['trend_score'] + 0.30 * risk_df['sev_score']).round(1)
    risk_df = risk_df.sort_values('Risk Score', ascending=False).reset_index().rename(columns={'index': 'STATION'})
    risk_df['Risk Band'] = pd.cut(risk_df['Risk Score'], bins=[-1, 40, 65, 85, 101], labels=['Low', 'Medium', 'High', 'Critical'])
    return risk_df[['STATION', 'cases_recent', 'trend_slope', 'avg_severity', 'Risk Score', 'Risk Band']]

def what_if_scenario(hist_series, top_stations_df, reduction_pct, horizon=3):
    if hist_series.empty:
        return None, None, None
    fc_orig, method, _ = forecast_series(hist_series, horizon)
    if top_stations_df.empty or 'share' not in top_stations_df.columns:
        return fc_orig, fc_orig, method
    total_share = top_stations_df['share'].sum()
    reduction_factor = 1.0 - (total_share * (reduction_pct / 100.0))
    fc_scenario = (fc_orig * reduction_factor).clip(lower=0).round()
    return fc_orig, fc_scenario, method

def build_seasonality_data(df, group_col=None):
    if df.empty or 'DATE' not in df.columns:
        return pd.DataFrame()
    d = df.dropna(subset=['DATE']).copy()
    d['MonthNum'] = d['DATE'].dt.month
    d['Month'] = d['DATE'].dt.strftime('%b')
    d['Year'] = d['DATE'].dt.year
    if group_col and group_col in d.columns:
        pivot = d.groupby(['MonthNum', 'Month', group_col]).size().reset_index(name='Cases')
        pivot = pivot.pivot_table(index=['MonthNum', 'Month'], columns=group_col, values='Cases', fill_value=0)
    else:
        pivot = d.groupby(['MonthNum', 'Month', 'Year']).size().reset_index(name='Cases')
        pivot = pivot.pivot_table(index=['MonthNum', 'Month'], columns='Year', values='Cases', fill_value=0)
    pivot = pivot.sort_index(level=0)
    pivot.index = pivot.index.droplevel(0)
    return pivot

@st.cache_data(ttl=600, show_spinner=False)
def prepare_recurrence_data(df, match_mode, min_occ, rapid_window, include_blanks):
    """Cached recurrence computation so UI interactions are fast."""
    rec_base = df.dropna(subset=['DATE']).copy()
    if rec_base.empty:
        return rec_base, pd.DataFrame(), None, False

    time_col = None
    for c in rec_base.columns:
        if c.strip().lower().replace(" ", "").replace("_", "") == "timedetails":
            time_col = c
            break
    if time_col is None:
        for c in rec_base.columns:
            if any(k in c.upper() for k in ['TIMEDETAIL', 'TIME', 'OCCURRENCE TIME', 'FAULT TIME']):
                time_col = c
                break

    if time_col is not None:
        raw_t = rec_base[time_col].astype(str).str.strip()
        ext = raw_t.str.extract(r'(\d{1,2}:\d{2}(?::\d{2})?(?:\s*[AaPp][Mm])?)')[0]
        t_candidate = ext.fillna(raw_t)
        parsed_time = pd.to_datetime(t_candidate, errors='coerce')
        valid_mask = parsed_time.notna()
        combined = rec_base['DATE'].copy()
        if valid_mask.any():
            combined_str = (
                rec_base.loc[valid_mask, 'DATE'].dt.strftime('%Y-%m-%d') + ' ' +
                parsed_time.loc[valid_mask].dt.strftime('%H:%M:%S')
            )
            combined.loc[valid_mask] = pd.to_datetime(combined_str, errors='coerce').fillna(rec_base.loc[valid_mask, 'DATE'])
        rec_base['EVENT_DATETIME'] = combined
    else:
        rec_base['EVENT_DATETIME'] = rec_base['DATE']

    has_time_data = (
        (rec_base['EVENT_DATETIME'].dt.hour != 0) |
        (rec_base['EVENT_DATETIME'].dt.minute != 0) |
        (rec_base['EVENT_DATETIME'].dt.second != 0)
    ).any()

    rec_base['TIME_STR'] = np.where(
        (rec_base['EVENT_DATETIME'].dt.hour == 0) &
        (rec_base['EVENT_DATETIME'].dt.minute == 0) &
        (rec_base['EVENT_DATETIME'].dt.second == 0),
        rec_base[time_col].astype(str) if time_col else "—",
        rec_base['EVENT_DATETIME'].dt.strftime('%H:%M:%S')
    )

    if 'DL FAULT MESSAGE' in rec_base.columns:
        raw_dl = rec_base['DL FAULT MESSAGE'].fillna("").astype(str).str.strip().str.replace(r'\s+', ' ', regex=True)
        rec_base['IS_BLANK_MSG'] = raw_dl.isin(["", "nan", "NaN", "None", "NONE", "-", "NA", "N/A"])
        rec_base['DL_MSG_CLEAN'] = np.where(rec_base['IS_BLANK_MSG'], "(NO FAULT MESSAGE)", raw_dl.str.upper())
    else:
        rec_base['IS_BLANK_MSG'] = True
        rec_base['DL_MSG_CLEAN'] = "(NO FAULT MESSAGE)"

    mode_col_map = {
        "Same Station & Same Fault Message": ["STATION", "DL_MSG_CLEAN"],
        "Same Fault Message (Any Station)": ["DL_MSG_CLEAN"],
        "Same Station & Same Error Category": ["STATION", "ERROR MAIN CATEGORY"],
    }
    group_cols = [c for c in mode_col_map[match_mode] if c in rec_base.columns]
    for c in group_cols:
        rec_base[c] = rec_base[c].fillna("(BLANK)").astype(str).str.strip()
        rec_base.loc[rec_base[c] == "", c] = "(BLANK)"

    rec_base = rec_base.sort_values(group_cols + ['EVENT_DATETIME']).copy()
    rec_base['OCCURRENCES'] = rec_base.groupby(group_cols)['EVENT_DATETIME'].transform('count')
    rec_base['PREV_DT'] = rec_base.groupby(group_cols)['EVENT_DATETIME'].shift(1)
    gap_hours = (rec_base['EVENT_DATETIME'] - rec_base['PREV_DT']).dt.total_seconds() / 3600.0
    rec_base['HOURS_SINCE_PREV'] = gap_hours
    rec_base['DAYS_SINCE_PREV'] = gap_hours / 24.0
    rec_base['IS_RAPID_REPEAT'] = rec_base['DAYS_SINCE_PREV'].notna() & (rec_base['DAYS_SINCE_PREV'] <= rapid_window)
    rec_base['EVENT_KEY'] = rec_base[group_cols].agg('  •  '.join, axis=1)

    is_blank_excluded = pd.Series(False, index=rec_base.index) if include_blanks else (rec_base['IS_BLANK_MSG'] & ('DL_MSG_CLEAN' in group_cols))
    rec_base['IS_RECURRING'] = (~is_blank_excluded) & (rec_base['OCCURRENCES'] >= min_occ)
    rec_base['CASE_TYPE'] = np.where(
        is_blank_excluded,
        "Blank Message",
        np.where(rec_base['IS_RECURRING'], "Repeated", "One-Time")
    )

    rec_events = rec_base[rec_base['IS_RECURRING']].copy()
    if rec_events.empty:
        return rec_base, pd.DataFrame(), time_col, has_time_data

    agg_dict = {
        'Times_Repeated': ('EVENT_DATETIME', 'count'),
        'First_Reported': ('EVENT_DATETIME', 'min'),
        'Latest_Reported': ('EVENT_DATETIME', 'max'),
        'Avg_Gap_Days': ('DAYS_SINCE_PREV', 'mean'),
        'Shortest_Gap_Hrs': ('HOURS_SINCE_PREV', 'min'),
        'Quick_Repeats': ('IS_RAPID_REPEAT', 'sum'),
    }
    if 'ERROR MAIN CATEGORY' in rec_events.columns and 'ERROR MAIN CATEGORY' not in group_cols:
        agg_dict['Error_Category'] = ('ERROR MAIN CATEGORY', lambda x: x.mode().iloc[0] if not x.mode().empty else "N/A")
    if 'DEPARTMENT' in rec_events.columns and 'DEPARTMENT' not in group_cols:
        agg_dict['Department'] = ('DEPARTMENT', lambda x: x.mode().iloc[0] if not x.mode().empty else "N/A")

    rec_summary = (
        rec_events.groupby(group_cols, as_index=False)
        .agg(**agg_dict)
        .sort_values(['Times_Repeated', 'Quick_Repeats'], ascending=[False, False])
        .reset_index(drop=True)
    )
    rec_summary['EVENT_KEY'] = rec_summary[group_cols].agg('  •  '.join, axis=1)
    rec_summary = rec_summary.rename(columns={'DL_MSG_CLEAN': 'DL FAULT MESSAGE'})

    def _simple_priority(row):
        if row['Shortest_Gap_Hrs'] <= 24 or row['Quick_Repeats'] >= 3:
            return "🔴 Urgent (Within 24h / 3+ Quick)"
        if row['Shortest_Gap_Hrs'] <= rapid_window * 24:
            return f"🟠 Frequent (Within {rapid_window}d)"
        return "🟡 Occasional Repeat"

    rec_summary['Priority'] = rec_summary.apply(_simple_priority, axis=1)
    rec_summary['Avg_Gap_Days'] = rec_summary['Avg_Gap_Days'].round(1)
    rec_summary['Shortest_Gap_Hrs'] = rec_summary['Shortest_Gap_Hrs'].round(1)
    rec_summary['First_Reported'] = rec_summary['First_Reported'].dt.strftime('%d %b %Y')
    rec_summary['Latest_Reported'] = rec_summary['Latest_Reported'].dt.strftime('%d %b %Y')

    return rec_base, rec_summary, time_col, has_time_data

@st.cache_data(ttl=600, show_spinner=False)
def build_station_animation_fig(df, top_n_anim, frame_duration, transition_duration):
    """Builds and caches the animated monthly bar chart + HTML export."""
    anim_df = df.dropna(subset=['DATE', 'STATION']).copy()
    if anim_df.empty:
        return None, None

    monthly = anim_df.groupby(['STATION', pd.Grouper(key='DATE', freq='MS')]).size().reset_index(name='Value')
    monthly['Month'] = monthly['DATE'].dt.strftime('%b %Y')
    monthly = monthly.sort_values('DATE')

    top_stations = (
        monthly.groupby('STATION')['Value']
        .sum()
        .sort_values(ascending=False)
        .head(top_n_anim)
        .index
        .tolist()
    )
    monthly = monthly[monthly['STATION'].isin(top_stations)]
    monthly = monthly.sort_values(['DATE', 'Value'], ascending=[True, False])

    if monthly.empty:
        return None, None

    fig_anim = px.bar(
        monthly,
        x='STATION',
        y='Value',
        color='Value',
        animation_frame='Month',
        animation_group='STATION',
        range_y=[0, monthly['Value'].max() * 1.18],
        color_continuous_scale='RdYlGn_r',
        labels={'Value': 'Cases', 'STATION': 'Station'},
        title="Monthly Cases by Station — Highest → Lowest (changes every month)",
        text='Value'
    )

    fig_anim.update_traces(texttemplate='%{text:,}', textposition='outside', cliponaxis=False)
    fig_anim.update_layout(
        height=600,
        xaxis_tickangle=-45,
        coloraxis_showscale=False,
        margin=dict(t=70, b=120),
        title_x=0.5,
        paper_bgcolor='#FFFFFF',
        plot_bgcolor='#FFFFFF',
        font=dict(color='#102A43', size=14),
        xaxis={'categoryorder': 'total descending'}
    )

    try:
        if (hasattr(fig_anim.layout, "updatemenus") and
            fig_anim.layout.updatemenus and
            len(fig_anim.layout.updatemenus) > 0 and
            fig_anim.layout.updatemenus[0].buttons and
            len(fig_anim.layout.updatemenus[0].buttons) > 0):
            fig_anim.layout.updatemenus[0].buttons[0].args[1]['frame']['duration'] = frame_duration
            fig_anim.layout.updatemenus[0].buttons[0].args[1]['transition']['duration'] = transition_duration
    except Exception:
        pass

    html_bytes = fig_anim.to_html(
        full_html=True,
        include_plotlyjs='cdn',
        config={'displaylogo': False, 'responsive': True}
    ).encode('utf-8')

    return fig_anim, html_bytes

# ====================== SESSION STATE ======================
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "map_selected_station" not in st.session_state:
    st.session_state.map_selected_station = None

def login_page():
    col1, col2, col3 = st.columns([3, 3, 3])
    with col2:
        st.subheader("🔐 Secure Login")
        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Username / Email", placeholder="Enter your ID")
            password = st.text_input("Password", type="password", placeholder="Enter Password")
            if st.form_submit_button("Login", type="primary", use_container_width=True):
                if email in USERS and password == USERS[email].get("password"):
                    st.session_state.logged_in = True
                    st.session_state.user_name = USERS[email].get("name")
                    st.success(f"Welcome, {st.session_state.user_name}!")
                    st.rerun()
                else:
                    st.error("Invalid credentials!")

@st.cache_data(ttl=600, show_spinner="Loading latest data from Google Sheets...")
def load_data_from_gsheet():
    try:
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        credentials = ServiceAccountCredentials.from_json_keyfile_dict(st.secrets["gcp_service_account"], scope)
        client = gspread.authorize(credentials)
        sheet = client.open_by_key(SHEET_ID).worksheet(SHEET_NAME)
        df = pd.DataFrame(sheet.get_all_records())
        if df.empty:
            st.error("Google Sheet is empty!")
            st.stop()
        df.columns = df.columns.str.strip()
        df = df.loc[:, ~df.columns.str.lower().str.replace('.', '', regex=False).str.contains(r'^(?:sl|sr)\s*no', regex=True)]
        if 'DATE' in df.columns:
            df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
            df['MONTH'] = df['DATE'].dt.strftime('%B')
            df['YEAR_MONTH'] = df['DATE'].dt.to_period('M').astype(str)
        df['JURISDICTION'] = assign_jurisdiction_fast(df)

        search_cols = [c for c in ['STATION', 'DL FAULT MESSAGE', 'REMARKS GIVEN BY S&T', 'ERROR MAIN CATEGORY', 'JURISDICTION'] if c in df.columns]
        if search_cols:
            df['_SEARCH_BLOB'] = df[search_cols].fillna('').astype(str).agg(' | '.join, axis=1).str.lower()
        else:
            df['_SEARCH_BLOB'] = ""
        return df
    except Exception as e:
        st.error(f"Failed to load data: {e}")
        st.stop()

def refresh_data():
    st.cache_data.clear()
    st.session_state.map_selected_station = None
    st.success("✅ Data refreshed successfully!")
    st.rerun()

# ====================== MAIN APP ======================
if not st.session_state.logged_in:
    login_page()
else:
    st.markdown(f"""
    <div class="header-card">
        <div class="header-left">
            <img src="{IR_LOGO_URL}" width="72" alt="Central Railway Logo" style="background:white; padding:6px; border-radius:10px;">
            <div>
                <div class="drishti-title">DRISHTI</div>
                <div class="drishti-fullform">
                    <b>D</b>ata <b>L</b>ogger <b>R</b>eport of <b>I</b>dentified <b>S</b>ignificant <b>T</b>echnical <b>H</b>appenings &amp; <b>I</b>nsights
                </div>
            </div>
        </div>
        <div class="brand-badge">
            <b>Central Railway • Solapur Division</b><br>
            Safety Branch &nbsp;|&nbsp; User: <b>{st.session_state.user_name}</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

    df_original = load_data_from_gsheet()

    with st.sidebar:
        st.header("🔧 Controls")
        if st.button("🔄 Refresh Data", type="primary", use_container_width=True):
            refresh_data()
        st.caption(f"Total records loaded: **{len(df_original):,}**")

    # ====================== LIVE FILTERS ======================
    st.markdown("### 🔍 Live Filters")
    col_f1 = st.columns([2, 2, 2, 2])
    with col_f1[0]:
        stations = sorted(df_original['STATION'].dropna().unique().tolist()) if 'STATION' in df_original.columns else []
        selected_stations = st.multiselect("STATION", options=stations, default=[], key="stn_key")
    with col_f1[1]:
        errors = sorted(df_original['ERROR MAIN CATEGORY'].dropna().unique().tolist()) if 'ERROR MAIN CATEGORY' in df_original.columns else []
        selected_errors = st.multiselect("ERROR MAIN CATEGORY", options=errors, default=[], key="err_key")
    with col_f1[2]:
        categories = sorted(df_original['DEPARTMENT'].dropna().unique().tolist()) if 'DEPARTMENT' in df_original.columns else []
        selected_categories = st.multiselect("DEPARTMENT", options=categories, default=[], key="cat_key")
    with col_f1[3]:
        months = sorted(df_original['MONTH'].dropna().unique().tolist()) if 'MONTH' in df_original.columns else []
        selected_months = st.multiselect("MONTH", options=months, default=[], key="month_key")

    col_f2 = st.columns([2, 2, 2])
    with col_f2[0]:
        fault_list = sorted(df_original['DL FAULT MESSAGE'].dropna().unique().tolist()) if 'DL FAULT MESSAGE' in df_original.columns else []
        selected_fault = st.multiselect("DL FAULT MESSAGE", options=fault_list, default=[], key="fault_key")
    with col_f2[1]:
        remark_list = sorted(df_original['REMARKS GIVEN BY S&T'].dropna().unique().tolist()) if 'REMARKS GIVEN BY S&T' in df_original.columns else []
        selected_remark = st.multiselect("REMARKS GIVEN BY S&T", options=remark_list, default=[], key="remark_key")
    with col_f2[2]:
        jurisdictions = sorted(df_original['JURISDICTION'].dropna().unique().tolist()) if 'JURISDICTION' in df_original.columns else []
        selected_jurisdictions = st.multiselect("JURISDICTION", options=jurisdictions, default=[], key="jur_key")

    col_date = st.columns([2, 2, 3])
    with col_date[0]:
        min_date = df_original['DATE'].min().date() if (not df_original.empty and 'DATE' in df_original.columns and pd.notna(df_original['DATE'].min())) else pd.Timestamp.now().date()
        from_date = st.date_input("FROM DATE", value=min_date, key="from_date_key")
    with col_date[1]:
        max_date = df_original['DATE'].max().date() if (not df_original.empty and 'DATE' in df_original.columns and pd.notna(df_original['DATE'].max())) else pd.Timestamp.now().date()
        to_date = st.date_input("TO DATE", value=max_date, key="to_date_key")
    with col_date[2]:
        search_text = st.text_input(
            "🔎 Quick Keyword Search",
            placeholder="Search station, fault message, remark...",
            key="global_search"
        )

    # Fast boolean mask filtering
    mask_base = pd.Series(True, index=df_original.index)
    if selected_stations and 'STATION' in df_original.columns:
        mask_base &= df_original['STATION'].isin(selected_stations)
    if selected_errors and 'ERROR MAIN CATEGORY' in df_original.columns:
        mask_base &= df_original['ERROR MAIN CATEGORY'].isin(selected_errors)
    if selected_categories and 'DEPARTMENT' in df_original.columns:
        mask_base &= df_original['DEPARTMENT'].isin(selected_categories)
    if selected_fault and 'DL FAULT MESSAGE' in df_original.columns:
        mask_base &= df_original['DL FAULT MESSAGE'].isin(selected_fault)
    if selected_remark and 'REMARKS GIVEN BY S&T' in df_original.columns:
        mask_base &= df_original['REMARKS GIVEN BY S&T'].isin(selected_remark)
    if selected_jurisdictions and 'JURISDICTION' in df_original.columns:
        mask_base &= df_original['JURISDICTION'].isin(selected_jurisdictions)
    if st.session_state.map_selected_station and 'STATION' in df_original.columns:
        mask_base &= (df_original['STATION'] == st.session_state.map_selected_station)
    if search_text and search_text.strip():
        mask_base &= df_original['_SEARCH_BLOB'].str.contains(search_text.strip().lower(), na=False, regex=False)

    forecast_base_df = df_original.loc[mask_base].drop(columns=['_SEARCH_BLOB'], errors='ignore')

    mask_dated = mask_base.copy()
    if 'DATE' in df_original.columns:
        mask_dated &= (df_original['DATE'].dt.date >= from_date) & (df_original['DATE'].dt.date <= to_date)
    if selected_months and 'MONTH' in df_original.columns:
        mask_dated &= df_original['MONTH'].isin(selected_months)

    filtered_df = df_original.loc[mask_dated].drop(columns=['_SEARCH_BLOB'], errors='ignore')

    cat_sum = pd.DataFrame()
    error_sum = pd.DataFrame()
    jur_sum = pd.DataFrame()
    if not filtered_df.empty:
        if 'DEPARTMENT' in filtered_df.columns:
            cat_sum = filtered_df.groupby('DEPARTMENT').size().reset_index(name='Cases').sort_values('Cases', ascending=False)
        if 'ERROR MAIN CATEGORY' in filtered_df.columns:
            error_sum = filtered_df.groupby('ERROR MAIN CATEGORY').size().reset_index(name='Cases').sort_values('Cases', ascending=False)
        if 'JURISDICTION' in filtered_df.columns:
            jur_sum = filtered_df.groupby('JURISDICTION').size().reset_index(name='Cases').sort_values('Cases', ascending=False)

    st.divider()

    tab_overview, tab_recurrence, tab_forecast, tab_map, tab_assistant = st.tabs(
        ["📊 Overview Dashboard", "🔁 Repeated Cases", "🔮 Forecast (3 Months)", "🗺️ Map View", "🤖 Assistant"]
    )

    # ====================== OVERVIEW TAB ======================
    with tab_overview:
        st.subheader("📊 Overview Dashboard")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Total Cases", f"{len(filtered_df):,}")
        with c2:
            if not filtered_df.empty and 'STATION' in filtered_df.columns:
                station_counts = filtered_df['STATION'].value_counts()
                top_station = station_counts.index[0] if not station_counts.empty else "N/A"
                st.metric("⚠️ Top Station", top_station)
            else:
                st.metric("⚠️ Top Station", "N/A")
        with c3:
            if not filtered_df.empty and 'STATION' in filtered_df.columns:
                station_counts = filtered_df['STATION'].value_counts()
                top_cases = int(station_counts.iloc[0]) if not station_counts.empty else 0
                st.metric("Top Station Cases", f"{top_cases:,}")
            else:
                st.metric("Top Station Cases", "0")
        with c4:
            st.metric("Unique Stations", f"{filtered_df['STATION'].nunique() if 'STATION' in filtered_df.columns else 0}")

        st.markdown("---")
        col_g1, col_g2 = st.columns([3, 2])
        with col_g1:
            st.markdown('<p class="section-header">Top 15 Stations by Cases</p>', unsafe_allow_html=True)
            if not filtered_df.empty and 'STATION' in filtered_df.columns:
                top15 = filtered_df['STATION'].value_counts().nlargest(15).reset_index()
                top15.columns = ['STATION', 'Cases']
                fig = px.bar(top15, x='STATION', y='Cases', text='Cases', color='Cases', color_continuous_scale='RdYlGn_r')
                fig.update_layout(height=480, xaxis_tickangle=45, paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF', font=dict(color='#102A43', size=14))
                st.plotly_chart(fig, use_container_width=True)
        with col_g2:
            st.markdown('<p class="section-header">Station Summary</p>', unsafe_allow_html=True)
            if not filtered_df.empty and 'STATION' in filtered_df.columns:
                summary = filtered_df.groupby('STATION').size().reset_index(name='Cases').sort_values('Cases', ascending=False)
                st.dataframe(summary.style.format({"Cases": "{:,}"}).background_gradient(subset=['Cases'], cmap='YlOrRd'), use_container_width=True, hide_index=True, height=480)

        st.markdown("---")
        st.markdown('<p class="section-header">📊 Distribution Charts</p>', unsafe_allow_html=True)
        col_c1, col_c2, col_c3 = st.columns(3)
        with col_c1:
            st.markdown("**Department-wise**")
            if not cat_sum.empty:
                dept_plot = cat_sum.sort_values('Cases', ascending=True)
                fig_dept = px.bar(dept_plot, x='Cases', y='DEPARTMENT', orientation='h', text='Cases', color='Cases', color_continuous_scale='Blues')
                fig_dept.update_traces(textposition='outside', cliponaxis=False)
                fig_dept.update_layout(height=400, showlegend=False, coloraxis_showscale=False, xaxis_title="Cases", yaxis_title="", margin=dict(t=20, b=20, l=10, r=45), paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF', font=dict(color='#102A43', size=13))
                st.plotly_chart(fig_dept, use_container_width=True)
            else:
                st.info("No Department data")
        with col_c2:
            st.markdown("**Error Main Category**")
            if not error_sum.empty:
                err_plot = error_sum.head(12).sort_values('Cases', ascending=True)
                fig_err = px.bar(err_plot, x='Cases', y='ERROR MAIN CATEGORY', orientation='h', text='Cases', color='Cases', color_continuous_scale='Oranges')
                fig_err.update_traces(textposition='outside', cliponaxis=False)
                fig_err.update_layout(height=400, showlegend=False, coloraxis_showscale=False, xaxis_title="Cases", yaxis_title="", margin=dict(t=20, b=20, l=10, r=45), paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF', font=dict(color='#102A43', size=13))
                st.plotly_chart(fig_err, use_container_width=True)
            else:
                st.info("No Error data")
        with col_c3:
            st.markdown("**Jurisdiction-wise**")
            if not jur_sum.empty:
                jur_plot = jur_sum.head(12).sort_values('Cases', ascending=True)
                fig_jur = px.bar(jur_plot, x='Cases', y='JURISDICTION', orientation='h', text='Cases', color='Cases', color_continuous_scale='Teal')
                fig_jur.update_traces(textposition='outside', cliponaxis=False)
                fig_jur.update_layout(height=400, showlegend=False, coloraxis_showscale=False, xaxis_title="Cases", yaxis_title="", margin=dict(t=20, b=20, l=10, r=45), paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF', font=dict(color='#102A43', size=13))
                st.plotly_chart(fig_jur, use_container_width=True)
            else:
                st.info("No Jurisdiction data")

        # ====================== MONTHLY MATRIX (SIDE-BY-SIDE) ======================
        st.markdown("---")
        st.markdown('<p class="section-header">📊 Monthly Matrix (Side-by-Side View)</p>', unsafe_allow_html=True)

        if filtered_df.empty or 'DATE' not in filtered_df.columns or 'ERROR MAIN CATEGORY' not in filtered_df.columns:
            st.warning("No data available for Monthly Matrix.")
        else:
            matrix_df = filtered_df.dropna(subset=['DATE']).copy()
            matrix_df['MonthLabel'] = matrix_df['DATE'].dt.strftime('%B-%Y')

            preferred_errors = [
                "Emergency Sub Route Cancellation",
                "Emergency Route Cancellation",
                "Point Loose Packing",
                "Signal Flying Back to Danger",
                "Track Circuit Failure",
                "Earth Leakage Appeared"
            ]

            available_errors = sorted(matrix_df['ERROR MAIN CATEGORY'].dropna().unique().tolist())
            available_months = sorted(
                matrix_df['MonthLabel'].unique().tolist(),
                key=lambda x: pd.to_datetime(x, format='%B-%Y'),
                reverse=True
            )

            col_m_sel1, col_m_sel2 = st.columns(2)
            with col_m_sel1:
                month_mode = st.radio(
                    "Months to Display",
                    options=["Last 6 Months", "Last 12 Months", "All Months", "Custom Select"],
                    index=0,
                    horizontal=True,
                    key="month_mode"
                )
            with col_m_sel2:
                error_mode = st.radio(
                    "Error Types to Display",
                    options=["All Important Errors", "All Errors", "Custom Select"],
                    index=0,
                    horizontal=True,
                    key="error_mode"
                )

            if month_mode == "Last 6 Months":
                mat_months = available_months[:6]
            elif month_mode == "Last 12 Months":
                mat_months = available_months[:12]
            elif month_mode == "All Months":
                mat_months = available_months
            else:
                mat_months = st.multiselect("Choose specific months", options=available_months, default=available_months[:6], key="matrix_months_custom")

            if error_mode == "All Important Errors":
                mat_errors = [e for e in preferred_errors if e in available_errors] or available_errors[:6]
            elif error_mode == "All Errors":
                mat_errors = available_errors
            else:
                mat_errors = st.multiselect("Choose specific error types", options=available_errors, default=[e for e in preferred_errors if e in available_errors] or available_errors[:5], key="matrix_errors_custom")

            if mat_months and mat_errors:
                def clean_dept(x):
                    x = str(x).upper().strip()
                    if any(k in x for k in ['S&T', 'SNT', 'SIGNAL']):
                        return 'S&T'
                    if any(k in x for k in ['OPTG', 'OPERATING']):
                        return 'OPTG'
                    if any(k in x for k in ['ENGG', 'ENGINEERING']):
                        return 'ENGG'
                    if any(k in x for k in ['TRD', 'TRACTION', 'OHE']):
                        return 'TRD'
                    return 'OTHERS'

                matrix_df['DeptClean'] = matrix_df['DEPARTMENT'].apply(clean_dept) if 'DEPARTMENT' in matrix_df.columns else 'OTHERS'
                final_parts = []
                for err in mat_errors:
                    err_data = matrix_df[(matrix_df['ERROR MAIN CATEGORY'] == err) & (matrix_df['MonthLabel'].isin(mat_months))]
                    if err_data.empty:
                        pivot = pd.DataFrame(0, index=mat_months, columns=['S&T', 'OPTG', 'ENGG', 'TRD', 'OTHERS'])
                    else:
                        pivot = (
                            err_data.groupby(['MonthLabel', 'DeptClean'])
                            .size()
                            .unstack(fill_value=0)
                            .reindex(index=mat_months, columns=['S&T', 'OPTG', 'ENGG', 'TRD', 'OTHERS'], fill_value=0)
                        )
                    pivot = pivot.rename(columns={c: f'{err} - {c}' for c in ['S&T', 'OPTG', 'ENGG', 'TRD', 'OTHERS']})
                    pivot.insert(0, f'Month ({err})', pivot.index)
                    final_parts.append(pivot.reset_index(drop=True))

                if final_parts:
                    wide_table = pd.concat(final_parts, axis=1)
                    st.dataframe(wide_table, use_container_width=True, height=380)
                    csv = wide_table.to_csv(index=False).encode('utf-8')
                    st.download_button("⬇️ Download Matrix (CSV)", data=csv, file_name=f"DRISHTI_Monthly_Matrix_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv", mime="text/csv")

        # ====================== ANIMATED TIME SERIES ======================
        st.markdown("---")
        st.markdown('<p class="section-header">🎬 Animated Monthly Cases by Station (Highest → Lowest every month)</p>', unsafe_allow_html=True)

        if filtered_df.empty or 'STATION' not in filtered_df.columns or 'DATE' not in filtered_df.columns:
            st.warning("Not enough data for animation.")
        else:
            col_anim1, col_anim2 = st.columns([2, 2])
            with col_anim1:
                top_n_anim = st.slider("Show Top N stations", 5, 25, 12, key="anim_topn")
            with col_anim2:
                anim_speed = st.select_slider("Animation Speed", options=["Very Slow", "Slow", "Normal", "Fast"], value="Slow", key="anim_speed")

            speed_map = {"Very Slow": 1800, "Slow": 1400, "Normal": 1000, "Fast": 700}
            frame_duration = speed_map[anim_speed]
            transition_duration = int(frame_duration * 0.55)

            fig_anim, html_bytes = build_station_animation_fig(filtered_df, top_n_anim, frame_duration, transition_duration)

            if fig_anim is None:
                st.info("No data available for animation.")
            else:
                st.plotly_chart(fig_anim, use_container_width=True, config={'displaylogo': False})
                st.caption(f"Current speed: **{anim_speed}** • Bars re-ordered Highest → Lowest every month")

                col_dl1, col_dl2, col_dl3 = st.columns([1, 2, 1])
                with col_dl2:
                    st.download_button(
                        label="⬇️ Download Animation (Interactive HTML)",
                        data=html_bytes,
                        file_name=f"DRISHTI_Animation_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.html",
                        mime="text/html",
                        type="primary",
                        use_container_width=True
                    )

        # ====================== SUMMARY TABLES & DETAILED RECORDS ======================
        st.markdown("---")
        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            if not cat_sum.empty:
                st.markdown('<p class="section-header">DEPARTMENT</p>', unsafe_allow_html=True)
                st.dataframe(cat_sum.style.format({"Cases": "{:,}"}), use_container_width=True, hide_index=True)
        with col_s2:
            if not error_sum.empty:
                st.markdown('<p class="section-header">ERROR MAIN CATEGORY</p>', unsafe_allow_html=True)
                st.dataframe(error_sum.style.format({"Cases": "{:,}"}), use_container_width=True, hide_index=True)
        with col_s3:
            if not jur_sum.empty:
                st.markdown('<p class="section-header">JURISDICTION</p>', unsafe_allow_html=True)
                st.dataframe(jur_sum.style.format({"Cases": "{:,}"}), use_container_width=True, hide_index=True)

        st.markdown("---")
        st.markdown('<p class="section-header">Detailed Records</p>', unsafe_allow_html=True)
        if filtered_df.empty:
            st.warning("No records found.")
        else:
            display_df = filtered_df.copy()
            if 'DATE' in display_df.columns:
                display_df['DATE'] = display_df['DATE'].dt.date
            preferred_order = ['DATE', 'STATION', 'DEPARTMENT', 'JURISDICTION', 'ERROR MAIN CATEGORY', 'DL FAULT MESSAGE', 'REMARKS GIVEN BY S&T']
            cols = [c for c in preferred_order if c in display_df.columns] + [c for c in display_df.columns if c not in preferred_order]
            st.dataframe(display_df[cols], use_container_width=True, hide_index=True)

            # On-demand Report Exports (cached for speed)
            st.markdown("---")
            st.markdown('<p class="section-header">📥 Export Reports (On-Demand)</p>', unsafe_allow_html=True)
            col_btn1, col_btn2, col_btn3, col_btn4 = st.columns(4)

            with col_btn1:
                if st.button("📄 Prepare Health PDF", use_container_width=True, key="prep_pdf"):
                    st.session_state["ready_pdf"] = True
                if st.session_state.get("ready_pdf"):
                    pdf_bytes = generate_one_page_report(filtered_df, from_date, to_date, st.session_state.user_name)
                    st.download_button("⬇️ Download Health PDF", data=pdf_bytes, file_name=f"DRISHTI_HealthReport_{pd.Timestamp.now().strftime('%d%b%Y_%H%M')}.pdf", mime="application/pdf", use_container_width=True)

            with col_btn2:
                if st.button("📊 Prepare Excel Report", use_container_width=True, key="prep_xlsx"):
                    st.session_state["ready_xlsx"] = True
                if st.session_state.get("ready_xlsx"):
                    output = BytesIO()
                    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
                        write_styled_sheet(writer, display_df[cols], 'Filtered_Records')
                        if 'STATION' in filtered_df.columns:
                            station_summary = filtered_df.groupby('STATION').size().reset_index(name='Cases').sort_values('Cases', ascending=False)
                            write_styled_sheet(writer, station_summary, 'Station_Summary')
                        if not error_sum.empty:
                            write_styled_sheet(writer, error_sum, 'Error_Summary')
                        if not cat_sum.empty:
                            write_styled_sheet(writer, cat_sum, 'Category_Summary')
                        if not jur_sum.empty:
                            write_styled_sheet(writer, jur_sum, 'Jurisdiction_Summary')
                    st.download_button("⬇️ Download Excel Report", data=output.getvalue(), file_name=f"DRISHTI_Report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)

           with col_btn3:
                if st.button("🖼️ Prepare PNG Snapshot", use_container_width=True, key="prep_png"):
                    st.session_state["ready_png"] = True
                if st.session_state.get("ready_png"):
                    active_parts = []
                    if selected_stations:
                        active_parts.append(f"Station: {', '.join(selected_stations[:3])}")
                    if selected_categories:
                        active_parts.append(f"Dept: {', '.join(selected_categories[:3])}")
                    if selected_errors:
                        active_parts.append(f"Error: {', '.join(selected_errors[:2])}")
                    if selected_jurisdictions:
                        active_parts.append(f"Jurisdiction: {', '.join(selected_jurisdictions[:2])}")
                    if st.session_state.map_selected_station:
                        active_parts.append(f"Map Station: {st.session_state.map_selected_station}")
                    filter_label = " | ".join(active_parts) if active_parts else "All Stations & Departments"
        
                    img_bytes = generate_summary_image(filtered_df, from_date, to_date, st.session_state.user_name, filter_label)
                    st.download_button("⬇️ Download PNG Snapshot", data=img_bytes, file_name=f"DRISHTI_Snapshot_{pd.Timestamp.now().strftime('%d%b%Y_%H%M')}.png", mime="image/png", use_container_width=True)
                    with col_btn4:
                if st.button("📑 Prepare PPTX Deck", use_container_width=True, key="prep_pptx"):
                    st.session_state["ready_pptx"] = True
                if st.session_state.get("ready_pptx"):
                    pptx_bytes = generate_executive_summary_pptx(filtered_df, from_date, to_date, st.session_state.user_name)
                    st.download_button("⬇️ Download PPTX Deck", data=pptx_bytes, file_name=f"DRISHTI_Executive_Summary_{pd.Timestamp.now().strftime('%d%b%Y_%H%M')}.pptx", mime="application/vnd.openxmlformats-officedocument.presentationml.presentation", use_container_width=True)

    # ====================== SIMPLIFIED REPEATED CASES TAB ======================
    with tab_recurrence:
        st.subheader("🔁 Repeated Cases — Easy Tracker")

        st.markdown("""
        <div class="simple-guide-box">
            <b>How this page works (in simple terms):</b><br>
            • Identical faults are grouped automatically so you can quickly see <b>which problems keep happening again</b>.<br>
            • <b>Step 1:</b> Check the summary numbers below &nbsp;→&nbsp; <b>Step 2:</b> Review the Top Repeated Faults table &nbsp;→&nbsp; <b>Step 3:</b> Select any fault from the dropdown to see every date &amp; time it occurred.
        </div>
        """, unsafe_allow_html=True)

        if filtered_df.empty or 'DATE' not in filtered_df.columns:
            st.warning("No dated records available under the current filters.")
        else:
            rc1, rc2, rc3, rc4 = st.columns([2.4, 1.3, 1.3, 1.2])
            with rc1:
                match_mode = st.selectbox(
                    "Group Repeated Cases By",
                    [
                        "Same Station & Same Fault Message",
                        "Same Fault Message (Any Station)",
                        "Same Station & Same Error Category",
                    ],
                    key="rec_match_mode"
                )
            with rc2:
                min_occ = st.selectbox(
                    "Minimum Repeats",
                    options=[2, 3, 5, 10],
                    index=0,
                    format_func=lambda x: f"{x} or more times",
                    key="rec_min_occ"
                )
            with rc3:
                rapid_window = st.selectbox(
                    "Quick Repeat Window",
                    options=[3, 7, 14, 30],
                    index=2,
                    format_func=lambda x: f"Within {x} days",
                    key="rec_rapid_window"
                )
            with rc4:
                st.write("")
                include_blanks_in_rec = st.checkbox(
                    "Include blank messages",
                    value=False,
                    key="rec_include_blanks"
                )

            rec_base, rec_summary, time_col, has_time_data = prepare_recurrence_data(
                filtered_df, match_mode, min_occ, rapid_window, include_blanks_in_rec
            )

            if rec_base.empty:
                st.warning("No valid dated records found.")
            else:
                total_filtered = len(rec_base)
                total_rec_cases = int((rec_base['CASE_TYPE'] == "Repeated").sum())
                unique_rec_groups = len(rec_summary) if not rec_summary.empty else 0
                quick_repeat_cases = int(rec_base[rec_base['IS_RECURRING']]['IS_RAPID_REPEAT'].sum())

                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Total Cases Checked", f"{total_filtered:,}")
                k2.metric("🔁 Repeated Cases", f"{total_rec_cases:,}", delta=f"{(total_rec_cases/total_filtered*100):.0f}% of total" if total_filtered else "0%")
                k3.metric("Unique Repeated Faults", f"{unique_rec_groups:,}")
                k4.metric(f"⚡ Quick Repeats (≤{rapid_window}d)", f"{quick_repeat_cases:,}")

                if not rec_summary.empty:
                    top_row = rec_summary.iloc[0]
                    st.info(
                        f"📌 **Top Repeated Issue:** **{top_row['EVENT_KEY']}** happened **{int(top_row['Times_Repeated'])} times** "
                        f"between **{top_row['First_Reported']}** and **{top_row['Latest_Reported']}** "
                        f"(average gap: **{top_row['Avg_Gap_Days']} days**)."
                    )

                st.markdown("---")

                if rec_summary.empty:
                    st.success(f"No faults repeated {min_occ} or more times under the current filters.")
                else:
                    st.markdown('<p class="section-header">1️⃣ Top Repeated Faults (Sorted by Most Frequent)</p>', unsafe_allow_html=True)
                    display_cols = [c for c in rec_summary.columns if c != 'EVENT_KEY']
                    st.dataframe(
                        rec_summary[display_cols].style.format({
                            'Times_Repeated': '{:,}',
                            'Avg_Gap_Days': '{:.1f}',
                            'Shortest_Gap_Hrs': '{:.1f}',
                            'Quick_Repeats': '{:,}',
                        }).background_gradient(subset=['Times_Repeated'], cmap='YlOrRd'),
                        use_container_width=True,
                        hide_index=True,
                        height=360
                    )

                    st.markdown('<p class="section-header">2️⃣ Inspect a Specific Repeated Fault (Date & Time History)</p>', unsafe_allow_html=True)
                    selected_event_key = st.selectbox(
                        "Choose a repeated fault from the list above to see every occurrence:",
                        options=rec_summary['EVENT_KEY'].tolist(),
                        key="rec_drilldown_select"
                    )
                    drill_df = rec_base[rec_base['EVENT_KEY'] == selected_event_key].sort_values('EVENT_DATETIME').copy()

                    dcol1, dcol2 = st.columns([1.2, 1.8])
                    with dcol1:
                        fig_tl = go.Figure()
                        fig_tl.add_trace(go.Scatter(
                            x=drill_df['EVENT_DATETIME'],
                            y=np.arange(1, len(drill_df) + 1),
                            mode='lines+markers+text',
                            text=[
                                f"+{h:.0f}h" if (pd.notna(h) and h < 24) else (f"+{h/24:.0f}d" if pd.notna(h) else "1st")
                                for h in drill_df['HOURS_SINCE_PREV']
                            ],
                            textposition='top center',
                            marker=dict(size=12, color=['#C62828' if r else '#0277BD' for r in drill_df['IS_RAPID_REPEAT']]),
                            line=dict(color='#627D98', width=2.5),
                            hovertemplate="<b>Date/Time:</b> %{x|%d %b %Y %H:%M}<br><b>Occurrence #:</b> %{y}<extra></extra>"
                        ))
                        fig_tl.update_layout(
                            title="When Did It Happen? (Red = Quick Repeat)",
                            xaxis_title="Date",
                            yaxis_title="Occurrence #",
                            height=360,
                            paper_bgcolor='#FFFFFF',
                            plot_bgcolor='#FFFFFF',
                            font=dict(color='#102A43', size=13)
                        )
                        st.plotly_chart(fig_tl, use_container_width=True)

                    with dcol2:
                        drill_show = drill_df.copy()
                        drill_show['Occurrence #'] = np.arange(1, len(drill_show) + 1)
                        drill_show['Date'] = drill_show['EVENT_DATETIME'].dt.strftime('%d %b %Y')
                        drill_show['Time'] = drill_show['TIME_STR']
                        drill_show['Gap Since Previous'] = drill_show['HOURS_SINCE_PREV'].apply(
                            lambda h: "First Occurrence" if pd.isna(h) else (f"{h:.1f} hrs" if h < 24 else f"{h/24:.1f} days")
                        )
                        pref = ['Occurrence #', 'Date', 'Time', 'Gap Since Previous', 'STATION', 'DEPARTMENT', 'DL FAULT MESSAGE', 'REMARKS GIVEN BY S&T']
                        dcols = [c for c in pref if c in drill_show.columns]
                        st.dataframe(drill_show[dcols], use_container_width=True, hide_index=True, height=360)

                st.markdown("---")
                st.markdown('<p class="section-header">3️⃣ Monthly Trend & All Records</p>', unsafe_allow_html=True)

                sub_trend, sub_all_log = st.tabs(["📆 Monthly Repeated vs One-Time Trend", "📜 All Records (Repeated + One-Time)"])

                with sub_trend:
                    rec_base['MONTH_DT'] = rec_base['EVENT_DATETIME'].dt.to_period('M').dt.start_time
                    rec_base['MONTH_LBL'] = rec_base['EVENT_DATETIME'].dt.strftime('%b %Y')
                    monthly_trend = (
                        rec_base.groupby(['MONTH_DT', 'MONTH_LBL', 'CASE_TYPE'])
                        .size()
                        .unstack(fill_value=0)
                        .reset_index()
                        .sort_values('MONTH_DT')
                    )
                    for col_name in ["Repeated", "One-Time"]:
                        if col_name not in monthly_trend.columns:
                            monthly_trend[col_name] = 0

                    fig_per = go.Figure()
                    fig_per.add_trace(go.Bar(x=monthly_trend['MONTH_LBL'], y=monthly_trend['Repeated'], name='Repeated Cases', marker_color='#d84315'))
                    fig_per.add_trace(go.Bar(x=monthly_trend['MONTH_LBL'], y=monthly_trend['One-Time'], name='One-Time Cases', marker_color='#81d4fa'))
                    fig_per.update_layout(
                        barmode='stack',
                        title="Repeated vs One-Time Cases Each Month",
                        xaxis_title="Month",
                        yaxis_title="Number of Cases",
                        height=380,
                        paper_bgcolor='#FFFFFF',
                        plot_bgcolor='#FFFFFF',
                        font=dict(color='#102A43', size=14)
                    )
                    st.plotly_chart(fig_per, use_container_width=True)

                with sub_all_log:
                    filter_choice = st.radio("Filter Records:", ["All Records", "Repeated Only", "One-Time Only"], horizontal=True, key="simple_log_filter")
                    log_disp = rec_base.sort_values('EVENT_DATETIME', ascending=False).copy()
                    if filter_choice == "Repeated Only":
                        log_disp = log_disp[log_disp['CASE_TYPE'] == "Repeated"]
                    elif filter_choice == "One-Time Only":
                        log_disp = log_disp[log_disp['CASE_TYPE'] == "One-Time"]

                    log_disp['Date'] = log_disp['EVENT_DATETIME'].dt.strftime('%d %b %Y')
                    log_disp['Time'] = log_disp['TIME_STR']
                    log_disp = log_disp.rename(columns={'CASE_TYPE': 'Status', 'OCCURRENCES': 'Total Repeats'})
                    pref_log = ['Status', 'Total Repeats', 'Date', 'Time', 'STATION', 'DEPARTMENT', 'ERROR MAIN CATEGORY', 'DL FAULT MESSAGE', 'REMARKS GIVEN BY S&T']
                    st.dataframe(log_disp[[c for c in pref_log if c in log_disp.columns]], use_container_width=True, hide_index=True, height=380)

                st.markdown("")
                rec_out = BytesIO()
                with pd.ExcelWriter(rec_out, engine='xlsxwriter') as writer:
                    if not rec_summary.empty:
                        write_styled_sheet(writer, rec_summary[[c for c in rec_summary.columns if c != 'EVENT_KEY']], 'Repeated_Faults_Summary')
                    exp_all = rec_base[['CASE_TYPE', 'OCCURRENCES', 'STATION', 'DEPARTMENT', 'ERROR MAIN CATEGORY', 'DL FAULT MESSAGE', 'REMARKS GIVEN BY S&T']].copy()
                    exp_all.insert(2, 'DATE', rec_base['EVENT_DATETIME'].dt.date)
                    exp_all.insert(3, 'TIME', rec_base['TIME_STR'])
                    write_styled_sheet(writer, exp_all, 'All_Cases_Log')
                st.download_button(
                    label="⬇️ Download Repeated Cases Report (Excel)",
                    data=rec_out.getvalue(),
                    file_name=f"DRISHTI_Repeated_Cases_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    key="rec_excel_dl"
                )

    # ====================== FORECAST TAB ======================
    with tab_forecast:
        st.subheader("🔮 Forecast — next 1 to 3 months")
        st.caption("Uses complete history. All other filters apply.")
        fc1, fc2, fc3 = st.columns([2, 2, 2])
        with fc1:
            horizon = st.slider("Months ahead", min_value=1, max_value=3, value=3, key="fc_horizon")
        with fc2:
            level = st.selectbox("Break-up by", ["Division total (no break-up)", "Station", "Department", "Jurisdiction", "Error Main Category"], key="fc_level")
        with fc3:
            top_n = st.number_input("Top N groups", min_value=3, max_value=25, value=10, step=1, key="fc_topn")

        global_month_index = get_global_month_index(forecast_base_df)
        hist_raw = build_monthly_series(forecast_base_df, how="count", full_index=global_month_index)
        hist = trim_incomplete_current_month(hist_raw)
        trimmed_partial_month = len(hist) < len(hist_raw)

        if hist.empty:
            st.warning("Not enough dated records to build a forecast.")
        else:
            if trimmed_partial_month:
                st.caption(f"ℹ️ **{hist_raw.index[-1].strftime('%B %Y')}** is still in progress, so it's excluded from training.")
            fc, method, resid = forecast_series(hist, horizon)
            mape = backtest_mape(hist, horizon=min(3, max(1, len(hist) // 4)))
            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.metric("Months of history", f"{len(hist)}")
            with k2:
                st.metric("Last month Cases", f"{int(hist.iloc[-1]):,}")
            with k3:
                st.metric(f"Next {horizon} months (predicted)", f"{int(fc.sum()):,}")
            with k4:
                change = ((fc.mean() - hist.iloc[-1]) / hist.iloc[-1] * 100) if hist.iloc[-1] else 0
                st.metric("vs last month", f"{change:+.1f}%")
            st.info(f"**Model used:** {method}" + (f"  •  **Back-test MAPE:** {mape:.1f}%" if mape is not None else ""))

            anchor_x = [hist.index[-1]] + list(fc.index)
            anchor_y = [float(hist.iloc[-1])] + [float(v) for v in fc.values]
            margins = [0.0] + [1.96 * resid * np.sqrt(i + 1) for i in range(len(fc))]
            upper = [y + m for y, m in zip(anchor_y, margins)]
            lower = [max(0.0, y - m) for y, m in zip(anchor_y, margins)]
            fig_fc = go.Figure()
            fig_fc.add_trace(go.Scatter(x=list(anchor_x) + list(anchor_x)[::-1], y=upper + lower[::-1], fill='toself', fillcolor='rgba(2, 136, 209, 0.18)', line=dict(color='rgba(0,0,0,0)'), hoverinfo='skip', name='95% confidence'))
            fig_fc.add_trace(go.Scatter(x=hist.index, y=hist.values, mode='lines+markers', name='Actual', line=dict(color='#0277bd', width=3), marker=dict(size=8)))
            fig_fc.add_trace(go.Scatter(x=anchor_x, y=anchor_y, mode='lines+markers+text', name='Forecast', line=dict(color='#0288d1', width=3, dash='dash'), marker=dict(size=10), text=[""] + [f"{int(v):,}" for v in fc.values], textposition='top center'))
            fig_fc.update_layout(height=460, hovermode='x unified', xaxis_title="Month", yaxis_title="Monthly Cases", legend=dict(orientation='h', y=1.12), paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF', font=dict(color='#102A43', size=14))
            st.plotly_chart(fig_fc, use_container_width=True)

            fc_table = pd.DataFrame({
                "Month": [d.strftime('%B %Y') for d in fc.index],
                "Predicted Cases": [int(v) for v in fc.values],
                "Lower estimate": [int(max(0, v - 1.96 * resid * np.sqrt(i + 1))) for i, v in enumerate(fc.values)],
                "Upper estimate": [int(v + 1.96 * resid * np.sqrt(i + 1)) for i, v in enumerate(fc.values)]
            })
            st.markdown('<p class="section-header">Predicted values</p>', unsafe_allow_html=True)
            st.dataframe(fc_table.style.format({"Predicted Cases": "{:,}", "Lower estimate": "{:,}", "Upper estimate": "{:,}"}), use_container_width=True, hide_index=True)

            group_map = {"Station": "STATION", "Department": "DEPARTMENT", "Jurisdiction": "JURISDICTION", "Error Main Category": "ERROR MAIN CATEGORY"}
            group_table = pd.DataFrame()
            if level in group_map:
                gcol = group_map[level]
                st.markdown("---")
                st.markdown(f'<p class="section-header">Forecast by {level} (top {int(top_n)})</p>', unsafe_allow_html=True)
                group_table = forecast_by_group(forecast_base_df, gcol, "count", horizon, int(top_n), full_index=global_month_index)
                if group_table.empty:
                    st.info("Not enough history for group-wise forecast.")
                else:
                    num_cols = [c for c in group_table.columns if c not in (gcol, "Model")]
                    st.dataframe(group_table.style.format({c: "{:,}" for c in num_cols}).background_gradient(subset=["Forecast total"], cmap='YlOrRd'), use_container_width=True, hide_index=True)

        # Risk Score
        st.markdown("---")
        st.markdown('<p class="section-header">🎯 Station Risk Score (Composite)</p>', unsafe_allow_html=True)
        lookback = st.slider("Look-back window (days)", 30, 180, 90, 15, key="risk_lookback")
        risk_df = calculate_station_risk_scores(forecast_base_df, lookback_days=lookback)
        if risk_df.empty:
            st.info("Not enough data to calculate risk scores.")
        else:
            def color_band(val):
                return {"Low": "background-color:#D4EDDA", "Medium": "background-color:#FFF3CD", "High": "background-color:#F8D7DA", "Critical": "background-color:#F5C6CB; font-weight:bold"}.get(val, "")
            styled = risk_df.style.format({"cases_recent": "{:,}", "trend_slope": "{:+.2f}", "avg_severity": "{:.2f}", "Risk Score": "{:.1f}"}).map(color_band, subset=["Risk Band"]).background_gradient(subset=["Risk Score"], cmap="RdYlGn_r")
            st.dataframe(styled, use_container_width=True, hide_index=True)

        # What-If
        st.markdown("---")
        st.markdown('<p class="section-header">🧪 What-If Scenario</p>', unsafe_allow_html=True)
        col_w1, col_w2, col_w3 = st.columns([2, 2, 2])
        with col_w1:
            n_top = st.number_input("Reduce cases at Top N stations", 1, 10, 3, key="whatif_n")
        with col_w2:
            red_pct = st.slider("Reduction %", 10, 70, 30, 5, key="whatif_pct")
        with col_w3:
            st.write("")
            run_whatif = st.button("Run Scenario", type="primary", key="run_whatif")
        if run_whatif and not hist.empty:
            last_month_start = hist.index[-1]
            last_month_data = forecast_base_df[(forecast_base_df['DATE'] >= last_month_start) & (forecast_base_df['DATE'] < last_month_start + pd.DateOffset(months=1))]
            if not last_month_data.empty and 'STATION' in last_month_data.columns:
                stn_share = (last_month_data.groupby('STATION').size() / len(last_month_data)).sort_values(ascending=False).head(n_top)
                top_df = stn_share.reset_index()
                top_df.columns = ['STATION', 'share']
                fc_orig, fc_scen, _ = what_if_scenario(hist, top_df, red_pct, horizon)
                if fc_orig is not None:
                    delta = int(fc_orig.sum() - fc_scen.sum())
                    pct_drop = (delta / fc_orig.sum() * 100) if fc_orig.sum() else 0
                    c1, c2, c3 = st.columns(3)
                    c1.metric("Original Forecast", f"{int(fc_orig.sum()):,}")
                    c2.metric("After Reduction", f"{int(fc_scen.sum()):,}", delta=f"-{delta:,}")
                    c3.metric("Overall Volume Drop", f"{pct_drop:.1f}%")

        # Seasonality
        st.markdown("---")
        st.markdown('<p class="section-header">📅 Seasonality Calendar</p>', unsafe_allow_html=True)
        season_group = st.selectbox("Group by", ["Year", "Department", "Error Main Category"], key="season_group")
        group_col = None if season_group == "Year" else season_group
        season_pivot = build_seasonality_data(forecast_base_df, group_col=group_col)
        if not season_pivot.empty:
            fig_season = px.imshow(season_pivot, labels=dict(x=season_group, y="Month", color="Cases"), color_continuous_scale="YlOrRd", aspect="auto", title=f"Cases by Month × {season_group}")
            fig_season.update_layout(height=420, paper_bgcolor='#FFFFFF', font=dict(color='#102A43', size=13))
            st.plotly_chart(fig_season, use_container_width=True)

    # ====================== MAP TAB ======================
    with tab_map:
        st.subheader("🗺️ Interactive Map View - Click on Station to Filter")
        if st.session_state.map_selected_station:
            col_clear1, col_clear2 = st.columns([1, 5])
            with col_clear1:
                if st.button("🔄 Clear Station Selection", type="secondary", use_container_width=True):
                    st.session_state.map_selected_station = None
                    st.rerun()
            st.success(f"📍 Currently viewing: **{st.session_state.map_selected_station}**")

        col_m1, col_m2 = st.columns([3, 2])
        with col_m1:
            if filtered_df.empty or 'STATION' not in filtered_df.columns:
                st.warning("No data available.")
            else:
                map_agg = filtered_df.groupby('STATION').size().reset_index(name='Cases')
                map_data = []
                for _, row in map_agg.iterrows():
                    station_name = str(row['STATION']).strip().upper()
                    best_match = None
                    for name, info in station_coords.items():
                        if name.upper() == station_name or name.upper() in station_name:
                            best_match = info
                            break
                    if best_match:
                        map_data.append({'STATION': row['STATION'], 'Cases': row['Cases'], 'lat': best_match['lat'], 'lon': best_match['lon']})
                map_df = pd.DataFrame(map_data)
                if not map_df.empty:
                    m = folium.Map(location=[17.85, 75.80], zoom_start=7.2, tiles=None, control_scale=True)
                    carto_key = st.secrets["carto"]["api_key"]
                    folium.TileLayer(tiles=f"https://{{s}}.basemaps.cartocdn.com/light_all/{{z}}/{{x}}/{{y}}.png?key={carto_key}", name="🗺️ Light Base", attr='© OpenStreetMap © CARTO', control=True, subdomains="abcd", max_zoom=20).add_to(m)
                    folium.TileLayer("OpenStreetMap", name="🌍 OpenStreetMap", control=True).add_to(m)
                    folium.TileLayer(tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", attr="Esri", name="🌐 Satellite", control=True).add_to(m)
                    folium.LayerControl(position="topright", collapsed=False).add_to(m)
                    Fullscreen().add_to(m)
                    for _, row in map_df.iterrows():
                        cases = int(row['Cases'])
                        color = "green" if cases < 50 else "orange" if cases <= 150 else "darkred"
                        radius = 8 + min(cases / 10, 25)
                        folium.CircleMarker(location=[row['lat'], row['lon']], radius=radius, popup=f"<h4>{row['STATION']}</h4><b>Total Cases:</b> {cases:,}", tooltip=f"{row['STATION']} ({cases:,})", color=color, fill=True, fill_color=color, fill_opacity=0.85, weight=2).add_to(m)
                    map_return = st_folium(m, width=950, height=640, key=f"folium_map_{len(filtered_df)}", returned_objects=["last_object_clicked"])
                    if map_return and map_return.get("last_object_clicked"):
                        lat = map_return["last_object_clicked"]["lat"]
                        lon = map_return["last_object_clicked"]["lng"]
                        map_df['dist'] = ((map_df['lat'] - lat)**2 + (map_df['lon'] - lon)**2)**0.5
                        selected_station = map_df.loc[map_df['dist'].idxmin(), 'STATION']
                        if st.session_state.map_selected_station != selected_station:
                            st.session_state.map_selected_station = selected_station
                            st.rerun()
        with col_m2:
            st.subheader("Station Summary")
            if not filtered_df.empty and 'STATION' in filtered_df.columns:
                summary = filtered_df.groupby('STATION').size().reset_index(name='Cases').sort_values('Cases', ascending=False)
                st.dataframe(summary.style.format({"Cases": "{:,}"}).background_gradient(subset=['Cases'], cmap='YlOrRd'), use_container_width=True, hide_index=True)
            st.markdown("---")
            st.subheader("Jurisdiction Summary")
            if not jur_sum.empty:
                st.dataframe(jur_sum.style.format({"Cases": "{:,}"}), use_container_width=True, hide_index=True)

    # ====================== ASSISTANT TAB ======================
    with tab_assistant:
        render_assistant_tab(
            df_original, filtered_df, st.session_state.user_name,
            tools={
                "pdf":  lambda d, f, t: BytesIO(generate_one_page_report(d, f, t, st.session_state.user_name)),
                "pptx": lambda d, f, t: BytesIO(generate_executive_summary_pptx(d, f, t, st.session_state.user_name)),
                "png":  lambda d, f, t: BytesIO(generate_summary_image(d, f, t, st.session_state.user_name)),
                "forecast_series": forecast_series,
            },
        )

    st.caption("🚄 DRISHTI | Safety Branch | Central Railway, Solapur Division")
