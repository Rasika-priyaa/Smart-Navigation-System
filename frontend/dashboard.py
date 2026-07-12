import streamlit as st
import requests
import base64
import time

st.set_page_config(
    page_title="Smart Ambulance AI Dashboard",
    layout="wide"
)


st.markdown("""
<style>

html, body, [class*="css"] {
    background-color: #050816;
    color: white;
}

.main-title {
    font-size: 48px;
    font-weight: 800;
    color: white;
    margin-bottom: 20px;
}

.section-title {
    font-size: 30px;
    font-weight: 700;
    margin-bottom: 15px;
    color: white;
}

.alert-box {
    padding: 20px;
    border-radius: 14px;
    font-size: 22px;
    font-weight: bold;
    color: white;
    margin-top: 15px;
}

.green {
    background-color: #166534;
}

.yellow {
    background-color: #854d0e;
}

.red {
    background-color: #7f1d1d;
}

.info-box {
    background-color: #1e3a8a;
    padding: 18px;
    border-radius: 14px;
    font-size: 20px;
    font-weight: 600;
    color: white;
    margin-bottom: 20px;
}

.object-card {
    padding: 16px;
    border-radius: 14px;
    margin-bottom: 12px;
    color: white;
    font-size: 17px;
    font-weight: 600;
    box-shadow: 0px 0px 10px rgba(0,0,0,0.4);
    overflow-x: auto;
    white-space: nowrap;
    line-height: 1.2;
}

</style>
""", unsafe_allow_html=True)


st.markdown("""
<div class='main-title'>
🚑 Smart Ambulance AI Dashboard
</div>
""", unsafe_allow_html=True)


left, right = st.columns([4,1])


while True:

    try:

        response = requests.get(
            "http://127.0.0.1:8000/live"
        )

        data = response.json()

        
        with left:

            st.markdown("""
            <div class='section-title'>
            🚑 Ambulance Monitoring
            </div>
            """, unsafe_allow_html=True)

            image_bytes = base64.b64decode(
                data["image"]
            )

            st.image(
                image_bytes,
                use_container_width=True
            )

            st.markdown("""
            <div class='section-title'>
            🚘 Detected Objects
            </div>
            """, unsafe_allow_html=True)

            objects_container = st.empty()

            objects_html = ""

            if len(data["objects"]) == 0:

                objects_html += """
                <div class="object-card"
                     style="background:#1f2937;">
                ✅ No Objects Detected
                </div>
                """

            else:

                for obj in data["objects"]:

                    risk = obj["risk"]

                    if risk == "HIGH":
                        color = "#7f1d1d"

                    elif risk == "MEDIUM":
                        color = "#854d0e"

                    else:
                        color = "#166534"

                    objects_html += f"""
                    <div class="object-card"
                         style="background:{color};">

                    ID:{obj['id']} |
                    Object:{obj['label'].upper()} |
                    Risk:{obj['risk']} |
                    Action:{obj['action']} |
                    Siren:{obj['siren']} |
                    Reason:{obj['reason']}

                    </div>
                    """

            objects_container.markdown(
                objects_html,
                unsafe_allow_html=True
            )

        with right:

            st.markdown("""
            <div class='section-title'>
            🏥 Hospital Monitoring
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class='info-box'>
            🚑 Ambulance ID : A01
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div style='font-size:20px;
                        font-weight:700;
                        margin-bottom:15px;'>
            📍 Emergency Route Active
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div style='font-size:20px;
                        font-weight:700;
                        margin-bottom:20px;'>
            🚨 Emergency Mode : ON
            </div>
            """, unsafe_allow_html=True)

            high_count = 0
            medium_count = 0

            for obj in data["objects"]:

                if obj["risk"] == "HIGH":
                    high_count += 1

                elif obj["risk"] == "MEDIUM":
                    medium_count += 1

            if high_count > 0:

                st.markdown(f"""
                <div class='alert-box red'>
                🚨 HIGH ALERT<br><br>
                {high_count} high-risk obstacle(s)
                </div>
                """, unsafe_allow_html=True)

            elif medium_count > 0:

                st.markdown(f"""
                <div class='alert-box yellow'>
                ⚠️ MEDIUM ALERT<br><br>
                {medium_count} medium-risk obstacle(s)
                </div>
                """, unsafe_allow_html=True)

            else:

                st.markdown("""
                <div class='alert-box green'>
                ✅ ALL CLEAR
                </div>
                """, unsafe_allow_html=True)


        time.sleep(5)

        st.rerun()

    except Exception as e:

        st.error(f"Backend Error: {e}")

        time.sleep(5)

        st.rerun()