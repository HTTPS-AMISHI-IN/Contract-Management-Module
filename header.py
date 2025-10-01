import streamlit as st
from utils import get_current_time, get_base64_of_bin_file

def header():
    uidai_logo_base64 = get_base64_of_bin_file('assets/uidai_english_logo.png')
    aadhaar_logo_base64 = get_base64_of_bin_file('assets/logo.png')
    if uidai_logo_base64 or aadhaar_logo_base64:
        st.markdown(f"""
    <div class="uidai-official-header">
        <div class="uidai-left-section">
            {f'<img src="data:image/png;base64,{uidai_logo_base64}" class="uidai-logo-img" alt="UIDAI Logo">' if uidai_logo_base64 else '<div style="width:70px;height:70px;background:#e2e8f0;border-radius:4px;"></div>'}
        </div>
        <div>
            {f'<img src="data:image/png;base64,{aadhaar_logo_base64}" class="aadhaar-logo-img" alt="Aadhaar Logo">' if aadhaar_logo_base64 else '<div style="width:60px;height:60px;background:#e2e8f0;border-radius:4px;"></div>'}
        </div>
    </div>
    """, unsafe_allow_html=True)

# Header - A Logo, U Logo, Time, CMS
    current_time = get_current_time()
    st.markdown(f"""
                <div class="uidai-header">
                <div class="uidai-logo-section">
                <div class="uidai-title">
                <h1>CONTRACT MANAGEMENT SYSTEM</h1>
                </div>
                </div>
                <div class="header-time">
                <div>Date & Time</div>
                <div style="font-weight: 600;">{current_time}
                </div></div></div>
            """, unsafe_allow_html=True)

# Initialize -- Begins here.
def initialize_session_state():
    if "work_orders" not in st.session_state:
        st.session_state["work_orders"] = []
    if "invoices" not in st.session_state:
        st.session_state["invoices"] = []

