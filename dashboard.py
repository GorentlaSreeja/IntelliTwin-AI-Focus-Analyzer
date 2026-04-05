import streamlit as st
import pandas as pd

st.title("📊 IntelliTwin Study Dashboard")

try:
    data = pd.read_csv("session_report.csv", names=["Session", "Duration"])
    st.line_chart(data["Duration"])
    st.write(data)
except:
    st.write("No session data yet.")
import streamlit as st
import pandas as pd
import time

st.set_page_config(page_title="IntelliTwin Dashboard", layout="wide")

st.title("📊 IntelliTwin Study Dashboard")

while True:
    try:
        data = pd.read_csv("session_report.csv",
                           names=["Time","Focus %","Distraction %","Score"])

        st.subheader("Session Data")
        st.dataframe(data)

        st.subheader("Focus Trend")
        st.line_chart(data["Score"])

        st.subheader("Focus vs Distraction")
        st.bar_chart(data[["Focus %","Distraction %"]])

        latest = data.iloc[-1]

        st.success(f"Focus: {latest['Focus %']}%")
        st.warning(f"Distraction: {latest['Distraction %']}%")

        # AI Feedback
        if latest["Focus %"] > 80:
            st.success("🔥 Excellent focus!")
        elif latest["Focus %"] > 60:
            st.info("👍 Good focus, keep going!")
        else:
            st.error("⚠️ Low focus. Consider taking a short break.")

    except:
        st.write("No session data yet.")

    time.sleep(5)
    st.rerun()


