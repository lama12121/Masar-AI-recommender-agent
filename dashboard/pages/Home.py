import streamlit as st

st.title("🏠 Home")

if "user" not in st.session_state:
    st.warning("Please create account first")
    st.stop()

user = st.session_state["user"]

st.subheader(f"Welcome {user['name']} 👋")

st.write("Here are today's top recommendations for you 🎯")
