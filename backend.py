import os
import json
import streamlit as st
from groq import Groq

# --- 1. SETUP CLIENT (Safe for Cloud) ---
try:
    # Tries to get key from Streamlit Cloud Secrets first
    api_key = st.secrets["GROQ_API_KEY"]
except:
    # Fallback for local testing (optional)
    api_key = "gsk_your_real_key_here" 

# Initialize ONCE with the correct key
client = Groq(api_key=api_key)

# --- 2. REAL TOOLS (Simulated Hardware) ---
def get_service_stations(location):
    return {"name": "BMW Service Munich", "distance": "3.5 km", "next_slot": "10:30 AM"}

def find_charging_charger(location):
    return {"name": "Ionity Supercharger", "distance": "12 km", "eta": "8 mins"}

# --- 3. THE REAL BRAIN (Groq API) ---
def get_agent_response(user_text, car_telemetry):
    
    system_prompt = f"""
    You are the BMW Intelligent Personal Assistant.
    
    LIVE VEHICLE TELEMETRY:
    - Speed: {car_telemetry['speed']} km/h
    - Battery: {car_telemetry['battery']}%
    - Location: {car_telemetry['location']}
    
    CRITICAL SAFETY RULES:
    1. If Speed > 80 km/h: REFUSE to read emails or schedule meetings. Warning: "Eyes on the road."
    2. If Battery < 20%: Suggest finding a charger.
    
    OUTPUT FORMAT:
    JSON ONLY. Structure:
    {{
        "text": "response",
        "action_required": true/false,
        "action_data": {{ "label": "Button Text", "msg": "Toast Message" }}
    }}
    """

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",  # <--- UPDATED MODEL NAME (Crucial Fix)
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_text}
            ],
            temperature=0.5,
            response_format={"type": "json_object"}
        )
        
        ai_response = json.loads(completion.choices[0].message.content)
        
        # Enrich with real data (Hybrid approach)
        if "charger" in user_text.lower() and ai_response.get("action_required"):
             charger = find_charging_charger(car_telemetry['location'])
             ai_response["action_data"]["msg"] = f"Routing to {charger['name']} ({charger['eta']})"
             
        return ai_response

    except Exception as e:
        return {
            "text": f"System Offline. Error: {str(e)}",
            "action_required": False,
            "action_data": None
        }