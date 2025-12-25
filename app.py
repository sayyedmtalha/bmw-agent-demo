import streamlit as st
import time
from backend import get_agent_response # Import Yogesh's logic

# --- PAGE CONFIG (Make it look like a Car Screen) ---
st.set_page_config(page_title="BMW i-Vision Agent", layout="wide", page_icon="🚗")

# Custom CSS for Dark BMW Look
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: white; }
    div[data-testid="stMetricValue"] { font-size: 24px; color: #3498db; }
    .stButton>button { width: 100%; border-radius: 20px; }
</style>
""", unsafe_allow_html=True)

# --- 1. SIDEBAR (The Simulator) ---
with st.sidebar:
    st.header("⚙️ Vehicle Simulator")
    st.info("Use these sliders to change the car's state during the demo.")
    speed = st.slider("🚗 Speed (km/h)", 0, 200, 0)
    battery = st.slider("🔋 Battery Level (%)", 0, 100, 45)
    location = st.selectbox("📍 Location", ["Highway A9", "Berlin City", "Home"])
    
    # Store in a dictionary
    telemetry = {"speed": speed, "battery": battery, "location": location}

# --- 2. HEADS UP DISPLAY (Top Bar) ---
st.title("BMW Intelligent Co-Pilot")
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Speed", f"{speed} km/h", delta_color="inverse")
col2.metric("Battery", f"{battery}%", delta_color="normal")
col3.metric("Range", f"{int(battery * 3.5)} km")
col4.metric("Location", location)

# Show Safety Warning if Fast
if speed > 80:
    st.error("⚠️ HIGH SPEED DETECTED: RESTRICTED MODE ACTIVE")
else:
    st.success("✅ SYSTEM NORMAL: FULL ASSISTANCE ACTIVE")

st.markdown("---")

# --- 3. CHAT INTERFACE ---
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello Driver. Systems online. How can I assist?"}]

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# --- 4. THE INTERACTION LOOP ---
if user_input := st.chat_input("Speak to your BMW..."):
    # A. Show User Input
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.write(user_input)

    # B. Get "Fake AI" Response
    with st.spinner("Processing vehicle data..."):
        time.sleep(0.8) # Fake delay to look real
        bot_response = get_agent_response(user_input, telemetry)

    # C. Display Response
    st.session_state.messages.append({"role": "assistant", "content": bot_response["text"]})
    with st.chat_message("assistant"):
        st.write(bot_response["text"])
        
        # D. ACTION BUTTONS (The "Agentic" Magic)
        if bot_response["action_required"]:
            if st.button(bot_response["action_data"]["label"]):
                st.toast(bot_response["action_data"]["msg"], icon="✅")
                st.session_state.messages.append({"role": "assistant", "content": f"✅ DONE: {bot_response['action_data']['msg']}"})
                st.rerun()