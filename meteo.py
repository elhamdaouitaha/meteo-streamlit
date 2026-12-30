import requests
import streamlit as st
st.set_page_config(page_title="Météo", page_icon="☀️")
st.markdown("""<style>.stApp{background:linear-gradient(140deg,#eefaff,#dbe9ff);color:#16334b}.block-container{max-width:800px;padding-top:3rem}h1,h2,h3,p,label,[data-testid="stMetric"]{color:#16334b!important}[data-testid="stMetric"]{background:white;padding:1rem;border-radius:18px;box-shadow:0 10px 25px #82a8cc33}[data-baseweb="input"]{background:white!important;border-radius:12px}input{color:#16334b!important}</style>""", unsafe_allow_html=True)
st.markdown('<style>[data-testid="stTextInput"] input{background:#fff!important;color:#16334b!important}[data-testid="stMetricDelta"]{background:#fff!important;color:#16334b!important}[data-testid="stMetricDelta"] *{color:#16334b!important;fill:#16334b!important}[data-testid="stCaptionContainer"] p{color:#385b78!important;opacity:1!important}</style>', unsafe_allow_html=True)
st.markdown('''<style>.stApp{background:radial-gradient(circle at 85% 12%,#366186 0,transparent 38%),radial-gradient(circle at 10% 85%,#234e61 0,transparent 36%),linear-gradient(135deg,#101d32,#1a3653)!important}.block-container{max-width:900px;padding-top:3rem}h1,h2,h3,p,label{color:#eef6ff!important}[data-testid="stMetric"]{background:linear-gradient(145deg,#294860,#20394f)!important;border:1px solid #54738d;border-radius:20px;box-shadow:0 12px 30px #06121d55;color:#f4f9ff!important}[data-testid="stMetric"] *{color:#f4f9ff!important}[data-testid="stMetricDelta"]{background:transparent!important}[data-testid="stMetricDelta"] svg{display:none!important}[data-testid="stTextInput"] input{background:#294760!important;color:#f4f9ff!important}[data-testid="stCaptionContainer"] p{color:#c5d9ea!important;opacity:1!important}</style>''', unsafe_allow_html=True)
st.caption("MÉTÉO / LE CIEL EN UN COUP D’ŒIL")
st.markdown('''<style>.stApp::before,.stApp::after{content:"☁";position:fixed;left:0;z-index:0;pointer-events:none;font-family:"Segoe UI Symbol",sans-serif;line-height:1;color:#d9efff;opacity:.14;will-change:transform}.stApp::before{top:10%;font-size:190px;animation:cloudDrift 38s linear -9s infinite}.stApp::after{top:52%;font-size:135px;opacity:.10;animation:cloudDrift 53s linear -28s infinite}@keyframes cloudDrift{from{transform:translateX(-240px)}to{transform:translateX(calc(100vw + 240px))}}[data-testid="stMain"]{position:relative;z-index:1}[data-testid="stMetric"]{transition:transform .25s ease,border-color .25s ease}[data-testid="stMetric"]:hover{transform:translateY(-4px);border-color:#9fc6df}@media(prefers-reduced-motion:reduce){.stApp::before,.stApp::after{animation:none}}</style>''', unsafe_allow_html=True)

st.title("☀️ Ma météo")
city = st.text_input("Ville", "Casablanca")
if not city.strip(): st.stop()
try:
    places = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": city, "count": 1, "language": "fr"}, timeout=10).json().get("results", [])
    if not places: st.warning("Ville introuvable"); st.stop()
    p = places[0]
    st.subheader(f"📍 {p['name']} · {p.get('country', '')}")
    params = {"latitude": p["latitude"], "longitude": p["longitude"], "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code", "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max", "timezone": "auto", "forecast_days": 4}
    weather = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=10).json()
    now = weather["current"]
    code = now["weather_code"]
    if 51 <= code <= 67 or 80 <= code <= 82 or code >= 95: st.markdown('''<style>.stApp::after{content:"";top:0;width:100vw;height:100vh;opacity:.32;background-image:radial-gradient(ellipse 1px 8px at 22px 28px,#b8e1f7 98%,transparent),radial-gradient(ellipse 1px 7px at 70px 85px,#b8e1f7 98%,transparent);background-size:110px 130px;animation:rainFall 1.2s linear infinite;transform:none}@keyframes rainFall{from{background-position:0 -130px}to{background-position:0 0}}@media(prefers-reduced-motion:reduce){.stApp::after{animation:none}}</style>''', unsafe_allow_html=True)
    
    label = "☀️ Ciel dégagé" if code == 0 else "⛅ Nuageux" if code <= 3 else "🌫️ Brouillard" if code <= 48 else "🌧️ Pluie" if code <= 67 else "❄️ Neige" if code <= 77 or code in (85, 86) else "🌦️ Averses" if code <= 82 else "⛈️ Orage"
    st.markdown(f"### {label}")
    a, b, c = st.columns(3)
    a.metric("Température", f"{now['temperature_2m']} °C")
    b.metric("Humidité", f"{now['relative_humidity_2m']} %")
    c.metric("Vent", f"{now['wind_speed_10m']} km/h")
    st.markdown("### Les prochains jours")
    daily = weather["daily"]
    for i, col in enumerate(st.columns(4)):
        col.metric(daily["time"][i], f"{daily['temperature_2m_max'][i]} °C", f"Min. {daily['temperature_2m_min'][i]} °C", delta_color="off")
        col.caption(f"💧 Pluie : {daily['precipitation_probability_max'][i]} %")
    st.caption("Données : Open-Meteo · horaires locaux")
except (requests.RequestException, KeyError, ValueError, IndexError, TypeError):
    st.error("Impossible de charger la météo. Vérifie ta connexion et réessaie.")
