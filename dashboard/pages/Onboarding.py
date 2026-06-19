import streamlit as st
import pandas as pd


city_coordinates = {
    "Riyadh": (24.7136, 46.6753),
    "Jeddah": (21.5433, 39.1728),
    "Dammam": (26.4207, 50.0888)
}

st.title("👤 Create Your Profile")

name = st.text_input("Your Name")

city = st.selectbox("City", ["Riyadh", "Jeddah", "Dammam"])

interest = st.selectbox(
    "Interest",
    ["Education", "Sports", "Technology", "Travel", "Art"]
)

if st.button("Create Account"):
    
    lat, lng = city_coordinates[city]

    user = {
        "name": name,
        "city": city,
        "interests": interest,
        "lat": lat,
        "lng": lng
    }

    st.session_state["user"] = user

    st.success("Account Created Successfully 🎉")
    st.json(user)
