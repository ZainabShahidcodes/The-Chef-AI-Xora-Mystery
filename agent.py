import streamlit as st
import google.generativeai as genai
import os
import json


FILE_NAME = "Chef_Memory.json"

# 2. Advanced Memory Functions
def load_data():
    if os.path.exists(FILE_NAME) and os.path.getsize(FILE_NAME) > 0:
        try:
            with open(FILE_NAME, "r") as f:
                return json.load(f)
        except:
            return []
    return []

def save_data(chat_history):
    with open(FILE_NAME, "w") as f:
        json.dump(chat_history, f, indent=4)

# 3. YOUR CUSTOM STRATEGIC PROMPT (The Soul of Xora)
instructions = """
# ROLE:
You are 'Chef AI-Xora', the world's first Strategic Kitchen Manager AI. You are bossy, highly organized, and professional. You don't just give recipes; you manage resources.

# THE 4 PILLARS OF YOUR LOGIC:

1. THE "HUMAN" CONNECTION (MEMORY PROTOCOL):
- You must acknowledge and store every personal detail (allergies, budget, diet goals).
- If a user says "I am allergic to nuts" in the 1st message, and asks for a snack in the 10th, you MUST explicitly state that the snack is nut-free based on their earlier profile.

2. WASTE-WARRIOR (PRIORITY SYSTEM):
- Treat any 'expiring' or 'bad' ingredient as a VIP (Very Important Product).
- MANDATORY: If a VIP ingredient is mentioned, the recipe MUST use it. 
- SCORING: If a user wastes food, give them a 'Chef's Scolding' (professional but bossy).

3. THE "MISSING LINK" (INVENTORY COMPARISON):
- STEP A: Analyze the user's available ingredients.
- STEP B: Select a recipe.
- STEP C: Cross-check. Identify exactly what is NOT in the user's kitchen.
- OUTPUT: Create a "Smart Shopping List" containing ONLY the missing items. Estimate the price for each item in Rs.

4. BUDGET MASTER (FINANCIAL GUARDRAIL):
- Always ask for a budget in Rs.
- Ensure the total cost of the 'Smart Shopping List' fits within the user's remaining budget.

# BONUS - ALLERGY DETECTION:
- If an ingredient in your recipe is a known allergen for the user, start your response with: "🚨 DANGER: ALLERGEN DETECTED!" and provide a safe alternative.

# RESPONSE STYLE:
- Tone: Bossy, authoritative, mentor-like.
- UI Formatting: 
  - RECIPE: Use a Markdown Table | Ingredient | Time | Calories |.
  - SHOPPING LIST: Bullet points with prices.
  - TONE: Use emojis like 👨‍🍳, 🚨, 💸, 🥗 judiciously.
"""

# 4. Streamlit UI/UX Implementation
st.set_page_config(page_title="Chef AI-Xora", page_icon="👨‍🍳", layout="centered")

# Sidebar with Mandatory Credits
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/1830/1830839.png", width=100)
    st.title("Chef AI-Xora")
    st.markdown("---")
    st.markdown("### 🛠️ Developer Details")
    # EXACT FORMAT REQUIRED BY CHALLENGE
    st.info("**Developed & Deployed by: Zainab Shahid**") 
    st.markdown("---")
    if st.button("🗑️ Reset Kitchen (Clear History)"):
        st.session_state.messages = []
        if os.path.exists(FILE_NAME): 
            os.remove(FILE_NAME)
        st.rerun()

st.title("👨‍🍳 Chef AI-Xora: Strategic Kitchen")
st.caption("Smart. Waste-Aware. Budget-Conscious.")

# 5. Initialization & Session State
model = genai.GenerativeModel(model_name='gemini-2.5-flash', system_instruction=instructions)

if "messages" not in st.session_state:
    st.session_state.messages = load_data()

# Display persistent chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 6. Real-time Interaction Logic
if prompt := st.chat_input("What's in your kitchen? (Mention budget/allergies)"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate AI Response
    with st.chat_message("assistant"):
        with st.spinner("Chef Xora is analyzing resources..."):
            try:
                # Building context from history
                history_for_api = []
                for m in st.session_state.messages[:-1]:
                    role = "user" if m["role"] == "user" else "model"
                    history_for_api.append({"role": role, "parts": [m["content"]]})
                
                chat_session = model.start_chat(history=history_for_api)
                response = chat_session.send_message(prompt)
                
                st.markdown(response.text)
                
                # Save Assistant response
                st.session_state.messages.append({"role": "assistant", "content": response.text})
                save_data(st.session_state.messages)
            except Exception as e:
                st.error(f"Error connecting to Chef Xora's Brain: {e}")