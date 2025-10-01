import streamlit as st
import pandas as pd

# CSS styling
def apply_css_styling():
    st.markdown("""
<style>
    /* HIDE ALL Streamlit elements */
    [data-testid="stDecoration"] {
        display: none !important;
    }
    
    [data-testid="stHeader"] {
        display: none !important;
    }
    
    [data-testid="stToolbar"] {
        visibility: hidden !important;
        height: 0% !important;
        position: fixed !important;
    }
    
    [data-testid="stStatusWidget"] {
        visibility: hidden !important;
        height: 0% !important;
        position: fixed !important;
    }
    
    header {
        visibility: hidden !important;
        height: 0% !important;
    }
    
    footer {
        visibility: hidden !important;
        height: 0% !important;
    }
    
    #MainMenu {
        visibility: hidden !important;
        height: 0% !important;
    }
    
    .stDeployButton {
        display: none !important;
    }
    
    [data-testid="stSidebar"] {
        display: none !important;
    }
    
    [data-testid="collapsedControl"] {
        display: none !important;
    }
    
    /* Remove top padding completely */
    .main > div {
        padding-top: 0 !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
        max-width: none !important;
    }
    
    /* Advanced padding removal */
    #root > div:nth-child(1) > div > div > div > div > section > div {
        padding-top: 0rem !important;
    }
    
    section.main > div {
        padding-top: 0px !important;
    }
    
    .stApp {
        margin-top: 0px !important;
        padding-top: 0px !important;
    }
            
    /* Global font family */
    * {
        font-family: 'Open Sans', sans-serif !important;
    }
    
    /* first header: UIDAI Officials */
    .uidai-official-header {
        background: white;
        color: #1e3a8a;
        padding: 1rem 2rem;
        margin: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        border-bottom: 1px solid #e2e8f0;
    }
    
    .uidai-left-section {
        display: flex;
        align-items: center;
        gap: 1.5rem;
    }
    .aadhaar-logo-img {
        height:35px;
        width: auto;
    }
    .uidai-logo-img {
        height: 40px;
        width: auto;
    }
    .uidai-header {
        background: linear-gradient(to right, #061A5C, #1AAAD6);
        color: white;
        padding: 1rem 2rem;
        margin: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 8px rgba(0,0,0,0.15);
    }
    
    .uidai-logo-section {
        display: flex;
        align-items: center;
        gap: 1rem;
    }
    
    .uidai-title {
        margin: 0;
        text-align: center;
        flex-grow: 1;
    }
    
    .uidai-title h1 {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
        line-height: 1.2;
    }
    
    .header-time {
        font-size: 0.9rem;
        color: rgba(255,255,255,0.9);
        font-weight: 400;
        text-align: right;
        min-width: 250px;
    }
    
    /* Tab styling*/
    .stTabs [data-baseweb="tab-list"] {
        gap: 0;
        background: #006a9c;
        padding: 0;
        margin: 0;
    }
    
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 0px 24px;
        background: #006a9c;
        border: none;
        border-radius: 0;
        color: white;
        font-weight: 600;
        font-size: 1.5rem;
        margin: 0;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255,255,255,0.1);
        color: white;
    }
    
    .stTabs [aria-selected="true"] {
        background: #14578c;
        color: white;
        border-bottom: 4px solid #fbbf24;
    }
    
    .stTabs [data-baseweb="tab-panel"] {
        padding: 2rem;
        background: #f8fafc;
        min-height: auto;
    }
    
    /* Card styling */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 8px;
        border-left: 4px solid #3b82f6;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 16px rgba(0,0,0,0.15);
    }
    
    .metric-value {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1e3a8a;
        margin: 0;
    }
    
    .metric-label {
        font-size: 0.9rem;
        color: #334155;
        font-weight: 500;
        margin-top: 0.5rem;
    }
    
    .metric-subtitle {
        font-size: 0.8rem;
        color: #64748b;
        font-weight: 400;
        margin-top: 0.2rem;
        font-style: italic;
    }
    
    /* Form styling */
    .stTextInput > div > div > input,
    .stNumberInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea {
        border: 2px solid #e2e8f0;
        border-radius: 6px;
        padding: 0.75rem;
        font-size: 0.95rem;
        transition: border-color 0.2s ease;
    }
    
    .stTextInput > div > div > input:focus,
    .stNumberInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #3b82f6;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    }
    
    /* Button styling */
    .stButton > button {
        background: #e80831;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: #e80831;
        transform: translateY(-1px);
    }
    
    .stSuccess {
        background: #dcfce7;
        border: 1px solid #bbf7d0;
        color: #166534;
        border-radius: 6px;
        border-left: 4px solid #22c55e;
    }
    
    .stError {
        background: #fef2f2;
        border: 1px solid #fecaca;
        color: #991b1b;
        border-radius: 6px;
        border-left: 4px solid #ef4444;
    }
    
    /* Section headers */
    h1, h2, h3 {
        color: #1e3a8a;
        font-weight: 600;
    }
    
    .dataframe {
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        overflow: hidden;
        hide_index: 
    }
    /* Dataframe outer container */
    div[data-testid="stDataFrame"] > div {
            border-radius: 4px !important;
            border: 1px solid #cbd5e1 !important; /* subtle border */
    }
    div[data-testid="stDataFrame"] table {
            border-radius: 0 !important;
    }
           
</style>
""", unsafe_allow_html=True)

# Custom metric cards
def create_metric_card(title, value, subtitle=""):
    subtitle_html = f'<div class="metric-subtitle">{subtitle}</div>' if subtitle else ""
    return f"""
    <div class="metric-card">
        <div class="metric-label">{title}</div>
        <div class="metric-value">{value}</div>
        {subtitle_html}
    </div>
    """

    
def style_alternate_rows(df):
    def style_with_conditions(row):
        # Base alternating colors
        if row.name % 2 == 0:
            base_style = 'background-color: #ffffff; color: #374151; text-align: left;'
        else:
            base_style = 'background-color: #f3f4f6; color: #374151; text-align: left;'
        
        # Apply base style to all columns
        styles = [base_style] * len(row)
        
        # Check for days-related columns and apply conditional coloring
        for col_idx, col_name in enumerate(df.columns):
            # Look for columns that might contain day values
            if any(keyword in col_name.lower() for keyword in ['days', 'daysbetween', 'overdue']):
                try:
                    days_value = row.iloc[col_idx]
                    if pd.notna(days_value) and isinstance(days_value, (int, float)):
                        if days_value > 30:
                            # Red background for > 30 days
                            styles[col_idx] = 'background-color: #fee2e2; color: #dc2626; text-align: left; font-weight: bold;'
                        elif days_value > 20:
                            # Yellow background for > 20 days
                            styles[col_idx] = 'background-color: #fef3c7; color: #d97706; text-align: left; font-weight: bold;'
                        # else keep base style for <= 20 days
                except (ValueError, TypeError):
                    # If conversion fails, keep base style
                    pass
        
        return styles
    
    return df.style.apply(style_with_conditions, axis=1)