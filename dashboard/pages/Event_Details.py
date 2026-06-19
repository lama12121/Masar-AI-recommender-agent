import streamlit as st
import pandas as pd

st.title("📄 Event Details")

events = pd.read_csv("data/events.csv")

event_id = st.number_input("Enter Event ID")

event = events[events["event_id"] == event_id]

if not event.empty:
    event = event.iloc[0]

    st.markdown(f"""
### {event['title']}

📍 City: {event['city']}  
🏷️ Category: {event['category']}  
""")

    if st.button("Join Event"):
        st.success("You joined the event 🎟️")
