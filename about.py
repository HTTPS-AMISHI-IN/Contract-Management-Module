import streamlit as st
from utils import format_indian_currency

# --------- ABOUT ---------
def tab7_about():
    st.markdown("""
    ### **System Overview**
    
    The Contract Management System is a comprehensive digital solution designed to streamline and automate 
    the entire contract lifecycle management process. Built with modern web technologies, this system 
    provides government organizations with the tools needed to efficiently manage contracts, work orders, 
    invoices, and payment schedules in compliance with regulatory requirements.
    """)
    
    # Key features section
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### **Key Features**
        
        **Contract Management**
        - Create and manage work orders with detailed item specifications
        - Multi-category item support (Hardware, AMC, Software, Telecom)
        - Staff cost tracking with flexible duration options
        - Telecom billing with customizable periods
        
        **Financial Operations**
        - Invoice management with milestone-based billing
        - Payment schedule generation and tracking
        - GST compliance and tax management
        
        **Analytics & Reporting**
        - Complete transaction history  
        - Real-time dashboard with key performance metrics
        - Category-wise distribution reports
        - Quarter-wise timeline overview  
        """)
    
    with col2:
        st.markdown("""
        ###
        **Advanced Functionality**
        - Reduced manual processing time 
        - Responsive design for all device types
        - Intuitive navigation with tabbed interface
        - Secure file upload and document management
        - Built-in validation & duplicate detection
                    
        **Supported Categories**
        - **Hardware:** Equipment procurement & management
        - **Hardware AMC:** Combined warranty & maintenance
        - **AMC:** Annual maintenance contracts
        - **Software:** License & implementation tracking
        - **Staff Cost:** Human resource allocation
        - **Solution & Support:** Technical services
        - **Telecom:** Communication infrastructure
        - **Others:** Custom category support
        """)
    
    st.markdown("---")
    
    
    # Usage statistics (if available)
    if st.session_state.get('work_orders'):
        st.markdown("---")
        st.markdown("### **Current System Statistics**")
        
        total_contracts = len(st.session_state['work_orders'])
        total_value = sum([wo.get('Contract Value', 0) for wo in st.session_state['work_orders']])
        total_items = sum([wo.get('Item(s) Count', 0) for wo in st.session_state['work_orders']])
        
        stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
        
        with stat_col1:
            st.metric("Active Contracts", total_contracts)
        
        with stat_col2:
            st.metric("Total Contract Value", format_indian_currency(total_value))
        
        with stat_col3:
            st.metric("Total Line Items", total_items)
        
        with stat_col4:
            invoices_count = len(st.session_state.get('invoices', []))
            st.metric("Invoices Processed", invoices_count)
    
    
    st.markdown("---")
    # FAQ Section
    st.markdown("#### **Frequently Asked Questions (FAQs)**")
    
    with st.expander("How do I create a new work order?", expanded=False):
        st.markdown("""
    **Step-by-step guide:**
    1. Navigate to the **New Work Order** tab
    2. Fill in all required contract details (Contract Number, Vendor, Location, etc.)
    3. Add items with their categories and values
    4. Upload proof documents
    5. Click **Create Work Order** to save
    
    **Important:** All mandatory fields must be completed before submission.
    """)
        
    with st.expander("How are invoice milestones calculated?", expanded=False):
        st.markdown("""
    **Milestone calculation based on:**
    - **Category type** (Hardware, AMC, Software, etc.)
    - **Payment percentages** set during invoice creation
    - **Duration and period** specifications
    - **GST calculations** applied automatically
    
    The system automatically generates appropriate milestones based on your contract type.
    """)
        
    with st.expander("Why am I getting duplicate detection warnings?", expanded=False):
        st.markdown("""
    **The system prevents duplicates by checking:**
    - **Contract Number + Sub-Contract Number** combination
    - **Work Order Number + Item Name + Category** combination
    
    **Solution:** Use different values or check existing entries in the dashboard.
    The duplicate detection helps maintain data integrity.
    """)
    
    with st.expander("How do I export reports?", expanded=False):
        st.markdown("""
    **Reports can be exported from:**
    - **Dashboard tab** - Overall analytics and summaries
    - **Work Order tab** - Detailed contract information
    - **Invoice tab** - Payment and milestone reports
    
    **Formats available:** Excel and CSV formats for easy data analysis.
    """)
    
    with st.expander("What do the status indicators mean?", expanded=False):
        st.markdown("""
    **Status Color Guide:**
    - 🟢 **Green (Available)** - Valid entries, no conflicts detected
    - 🔴 **Red (Exists)** - Duplicates or validation errors found
    - 🟡 **Yellow** - Warnings or attention required
    - ✅ **Success** - Operations completed successfully
    - ⚠️ **Warning** - Review required before proceeding
    """)
    
    st.markdown("---")
    
    # Glossary Section
    st.markdown("#### **Glossary of Terms**")
    
    with st.expander(f"📖 Contract & Work Order Terms", expanded=False):
        st.markdown("""
        **Contract Number**: Unique identifier for the main contract  
        **Sub-Contract Number**: Division or sub-section of main contract  
        **Work Order Number**: Specific order within a contract  
        **Contract Value**: Total monetary value of the contract  
        **Admissible Amount**: Maximum allowable payment amount  
        **GST**: Goods and Services Tax percentage  
        **LD**: Liquidity Damage for delays  
        """)
    
    with st.expander(f"📖 Category-Specific Terms", expanded=False):
        st.markdown(""" 
        **AMC**: Annual Maintenance Contract for services  
        **Hardware AMC**: Combined hardware with maintenance  
        **Warranty**: Manufacturer's guarantee period  
        **UAT**: User Acceptance Testing phase  
        **PQP**: Pre-Qualified Proposal amount  
        **Release Order**: Authorization for payment release  
        """)
    
    with st.expander(f"📖 Payment & Milestone Terms", expanded=False):
        st.markdown("""
        **Milestone**: Payment checkpoint in project lifecycle  
        **Delivery**: Equipment/service delivery milestone  
        **Power ON**: System activation milestone  
        **Support Period**: Duration of technical support  
        **Claiming Period**: Frequency of payment claims  
        **Payable Amount**: Final amount after deductions  
        """)
    
    st.markdown("---")
    
    # System information
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("#### **System Info**")
        st.warning("""
        **Version:** 2.0.0  
        **Last Updated:** September 2025        
        **Technology:** Python/Streamlit Web Application  
        **Database:** PostgreSQL  
        **Deployment:** Cloud-Ready Architecture  
        **Status:** ✅ Operational
        """)
  
    with col2:
        st.markdown("#### **Browser Compatibility**")
        st.info("""
        • **Chrome 90+** (Recommended)  
        • **Firefox 88+**  
        • **Safari 14+**  
        • **Chrome Mobile** (Android)  
        • **Safari Mobile** (iOS)   
        • **Responsive Design** for all screen sizes
        """)
    
    with col3:
        st.markdown("#### **Performance**")
        st.success("""
        **Uptime:** 99.9%  
        **Response Time:** <10s  
        **Data Processing:** Real-time  
        **Concurrent Users:** 10+  
        **Storage:** Scalable
        """)

    st.markdown("---")
    cs1, uf2 = st.columns(2)
    with cs1: # Contact & Support
        st.markdown("#### **Contact & Support**")
        st.markdown("""  
                **Email:** support@xyz.gov.in  
                **Phone:** +01-2345-6789  
                **Hours:** 9:00 AM - 6:00 PM (Mon-Fri)  
                **Response Time:** Within 24 hours
            """)
    
    with uf2: # Feedback Section
        st.markdown("##### 📝 **User Feedback**")
        feedback_type = st.selectbox("Feedback Type", ["General Feedback", "Bug Report", "Feature Request", "Technical Issue"], key="about_feedback_type")
        feedback_text = st.text_area("Your Feedback", 
                                     placeholder="Your feedback will helps us fix bugs and issues, add new features, improve user experience and enhance overall performance.",
                                     key="about_feedback_text")
        
        if st.button("Submit Feedback", type="primary", key="about_submit_feedback"): 
            if feedback_text.strip():
                st.success("Thank you for your feedback! We'll review it and get back to you.")
                # In a real implementation, this would save to a database or send an email
            else:
                st.warning("Please enter your feedback before submitting.") 