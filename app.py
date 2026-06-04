import os
import streamlit as st
from dotenv import load_dotenv
from google import genai

# 1. Clean up potential background enterprise variables
for var in ["GOOGLE_APPLICATION_CREDENTIALS", "GOOGLE_GENAI_USE_VERTEXAI"]:
    if var in os.environ:
        del os.environ[var]

# 2. Extract hidden config variables from your local .env file
load_dotenv(override=True)

# 3. Configure the browser page layout
st.set_page_config(page_title="Gemini AI Studio", layout="centered")

# 4. Fetch the environment key safely
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.error("Missing API Key! Please verify that GOOGLE_API_KEY is configured inside your hidden .env file.")
    st.stop()

# 5. Initialize Client in session state
if "client" not in st.session_state:
    st.session_state.client = genai.Client(api_key=api_key.strip().strip('"').strip("'"))

# 6. Sidebar Configuration Panel
st.sidebar.title("🤖 Model Settings")

# Model Selection Dropdown
selected_model = st.sidebar.selectbox(
    "Choose Gemini Model:",
    ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash", "gemini-1.5-pro"],
    index=0,
    help="Flash is incredibly fast and great for general tasks. Pro is smarter and better for complex reasoning or coding."
)

# Clear Chat History Button
if st.sidebar.button("🧹 Clear Chat History", use_container_width=True):
    # Wiping state properties forces a clean reset on the next line execution
    if "chat" in st.session_state:
        del st.session_state.chat
    if "messages" in st.session_state:
        del st.session_state.messages
    st.rerun()

# 7. Initialize Chat Engine and UI Message Tracker dynamically based on selection
if "chat" not in st.session_state or st.session_state.get("current_model") != selected_model:
    st.session_state.chat = st.session_state.client.chats.create(model=selected_model)
    st.session_state.messages = []
    st.session_state.current_model = selected_model  # Track active model to catch live dropdown switches

# Main Title Header
st.header("Gemini Interactive Chat")
st.caption(f"Currently connected to: `{selected_model}`")

# 8. Render the existing visual conversation history on page rerun
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["text"])

# 9. Modern Chat Input Widget at the bottom of the screen
if user_prompt := st.chat_input("Ask Gemini anything..."):
    
    # Display the user's message immediately on-screen
    with st.chat_message("user"):
        st.write(user_prompt)
    
    # Append the user message to our history tracker
    st.session_state.messages.append({"role": "user", "text": user_prompt})
    
    # Generate the assistant streaming bubble response
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response_text = ""
        
        try:
            # Query the persistent stream loop
            response_stream = st.session_state.chat.send_message_stream(user_prompt)
            
            for chunk in response_stream:
                if chunk.text:
                    full_response_text += chunk.text
                    # Live incremental interface rendering update
                    response_placeholder.write(full_response_text)
            
            # Save the complete assistant response to our history tracker
            st.session_state.messages.append({"role": "assistant", "text": full_response_text})
                    
        except Exception as e:
            st.error(f"API Execution Error: {e}")
