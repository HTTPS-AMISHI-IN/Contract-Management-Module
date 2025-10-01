import streamlit as st
from pageconfig import configure_page
from components import apply_css_styling
from header import header, initialize_session_state
from dashboard import tab0_dashboard
from workorder import tab1_workorder
from invoice import tab2_invoice
from manage import tab3_manage
from payment import tab4_payment
from reportanalysis import tab5_report
from search import tab6_search
from about import tab7_about

def main():
    configure_page()
    apply_css_styling()
    initialize_session_state()
    header()

    # Tabs
    tabs = st.tabs([
    "Dashboard",
    "New Work Order",
    "New Invoice", 
    "Manage",
    "Payment Schedule",
    "Analytics & Reports",
    "Search",
    "About"
    ])

    with tabs[0]:
        tab0_dashboard()
    with tabs[1]:
        tab1_workorder()
    with tabs[2]:
        tab2_invoice()
    with tabs[3]:
        tab3_manage()
    with tabs[4]:
        tab4_payment()
    with tabs[5]:
        tab5_report()
    with tabs[6]:
        tab6_search()
    with tabs[7]:
        tab7_about()

    
    # Footer
    st.markdown(f"""
                <div style="background: #1e3a8a; color: white; text-align: center; padding: 1rem; margin-top: 2rem;">
                <p style="margin: 0; font-size: 0.9rem;">© 2025 Contract Management System</p>
                <p style="margin: 0; font-size: 0.8rem; opacity: 0.8;">Developed for UIDAI</p>
                </div>
                """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
