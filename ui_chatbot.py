import streamlit as st
from calendar_bot import handle_user_message

st.set_page_config(page_title="Google Calendar AI Bot")

st.title("🤖 Google Calendar AI Bot")

if "messages" not in st.session_state:
    st.session_state.messages = []

user_input = st.chat_input("Ask me to manage your calendar...")

if user_input:
    st.session_state.messages.append(("user", user_input))

    try:
        response = handle_user_message(user_input)
    except Exception as e:
        response = f"Error: {e}"

    st.session_state.messages.append(("assistant", response))

for role, msg in st.session_state.messages:
    with st.chat_message(role):
        st.write(msg)
