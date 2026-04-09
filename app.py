import streamlit as st
from src.chatbot import SupportChatbot

# Page config
st.set_page_config(
    page_title="AI Customer Support Chatbot",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Customer Support Chatbot")

# Initialize bot
if "bot" not in st.session_state:
    st.session_state.bot = SupportChatbot("data/knowledge_base")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
user_input = st.chat_input("Type your question here...")

if user_input:
    # Show user message
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.bot.respond(user_input)
            st.markdown(response)

    # Save response
    st.session_state.messages.append({"role": "assistant", "content": response})