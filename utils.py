import streamlit as st
import pandas as pd
import base64
import os
import pytz
from datetime import datetime, date, timedelta
from typing import Union, Tuple
import dateutil.parser as du_parser
from dateutil.relativedelta import relativedelta
from decimal import Decimal, getcontext

def secure_file_validator(uploaded_file):
    """Simplified file validation without magic dependency"""
    if not uploaded_file:
        return False, "No file provided"
    
    # 1. Size limit check
    MAX_SIZE = 50 * 1024 * 1024  # 50MB
    if uploaded_file.size > MAX_SIZE:
        return False, f"File too large. Maximum size: {MAX_SIZE/1024/1024:.0f}MB"
    
    # 2. File extension validation
    from pathlib import Path
    file_ext = Path(uploaded_file.name).suffix.lower()
    
    ALLOWED_EXTENSIONS = ['.pdf', '.jpg', '.jpeg', '.png', '.doc', '.docx']
    
    if file_ext not in ALLOWED_EXTENSIONS:
        return False, f"File type '{file_ext}' not allowed"
    
    # 3. Basic file header validation (without magic)
    file_content = uploaded_file.read(1024)  # Read first 1KB
    uploaded_file.seek(0)  # Reset file pointer
    
    # Simple header checks
    if file_ext == '.pdf' and not file_content.startswith(b'%PDF'):
        return False, "Invalid PDF file"
    elif file_ext in ['.jpg', '.jpeg'] and not file_content.startswith(b'\xff\xd8\xff'):
        return False, "Invalid JPEG file"
    elif file_ext == '.png' and not file_content.startswith(b'\x89PNG'):
        return False, "Invalid PNG file"
    
    return True, "Valid file"

def secure_file_uploader(label, key):
    uploaded_file = st.file_uploader(
        label, 
        type=['pdf', 'jpg', 'jpeg', 'png', 'doc', 'docx'],
        key=key,
        help="📁 Supported: PDF, Images, Word docs | 📊 Max: 50MB per file"
    )
    
    if uploaded_file:
        is_valid, message = secure_file_validator(uploaded_file)
        
        if is_valid:
            st.success(f"✅ **{uploaded_file.name}** - Validated ({uploaded_file.size/1024:.1f} KB)")
            return uploaded_file
        else:
            st.error(f"❌ **{uploaded_file.name}** - {message}")
            return None
    
    return None


# Conversion of image to base64
def get_base64_of_bin_file(bin_file):
    try:
        if os.path.exists(bin_file):
            with open(bin_file, 'rb') as f:
                data = f.read()
            return base64.b64encode(data).decode()
        else:
            st.warning(f"Image file {bin_file} not found. Using placeholder.")
            return ""
    except Exception as e:
        st.warning(f"Error loading image {bin_file}: {str(e)}")
        return ""

# Get current time in IST
def get_current_time():
    ist = pytz.timezone('Asia/Kolkata')
    current_time = datetime.now(ist)
    return (current_time.strftime("%A, %B %d, %Y<br>%I:%M %p IST"))

# Indian number format functions
def format_indian_currency(num):
    # for defining lakhs, crores
    if pd.isna(num) or num == 0:
        return "₹ 0"

    is_negative = num < 0
    num = abs(num)

    s = f"{num:.4f}"
    integer_part, decimal_part = s.split('.')
    decimal_part = decimal_part.rstrip('0').rstrip('.')
    if len(integer_part) <= 3:
        formatted_integer = integer_part
    else:
        # Last 3 digits
        last_three = integer_part[-3:]
        other_digits = integer_part[:-3]

        # Add commas every 2 digits for the remaining part
        formatted_other = ""
        for i in range(len(other_digits) - 1, -1, -1):
            if (len(other_digits) - i) % 2 == 1 and len(other_digits) - i > 1:
                formatted_other = "," + formatted_other
            formatted_other = other_digits[i] + formatted_other

        formatted_integer = formatted_other + "," + last_three

    result = formatted_integer
    if decimal_part and decimal_part != "00":
        result += "." + decimal_part

    result = "₹ " + result
    if is_negative:
        result = "-" + result

    return result



getcontext().prec = 50

# Date Parsing
def _parse_any_date_streamlit(x: "Union[date, datetime, str]", *, dayfirst=True, yearfirst=False) -> date:
    if isinstance(x, date) and not isinstance(x, datetime):
        return x
    if isinstance(x, datetime):
        return x.date()
    if not isinstance(x, str):
        raise TypeError("Expected date, datetime, or str")

    s = x.strip()

    # Hard-coded compact digits like 01042025 (DDMMYYYY), 20250401 (YYYYMMDD)
    if len(s) == 8 and s.isdigit():
        try:
            # Prefer DMY for India; if invalid, try YMD
            return datetime.strptime(s, "%d%m%Y").date()
        except ValueError:
            try:
                return datetime.strptime(s, "%Y%m%d").date()
            except ValueError:
                pass

    # Preferred DMY parse for India
    try:
        return du_parser.parse(s, dayfirst=dayfirst, yearfirst=yearfirst).date()
    except Exception:
        pass

    # ISO-first fallback (YYYY-MM-DD or similar)
    try:
        return du_parser.parse(s, yearfirst=True, dayfirst=False).date()
    except Exception:
        pass

    # US MDY fallback
    try:
        return du_parser.parse(s, dayfirst=False, yearfirst=False).date()
    except Exception:
        pass

    # Final explicit formats sweep for stubborn inputs
    fmts = [
        "%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y",
        "%Y/%m/%d", "%Y-%m-%d", "%Y.%m.%d",
        "%m/%d/%Y", "%m-%d-%Y", "%m.%d.%Y",
        "%d %b %Y", "%d %B %Y",
        "%b %d, %Y", "%B %d, %Y",
        "%d-%m-%y", "%d/%m/%y", "%y-%m-%d",
    ]
    for fmt in fmts:
        try:
            return datetime.strptime(s, fmt).date()
        except Exception:
            continue

    # Last resort: let dateutil guess with defaults
    try:
        return du_parser.parse(s).date()
    except Exception as e:
        raise ValueError(f"Unrecognized date format: {x}") from e


def get_fy_from_date(input_date):
    if input_date is None:
        return
    
    try:
        if isinstance(input_date, str):
            # Try to parse string date in various formats
            try:
                date_obj = datetime.strptime(input_date.strip(), "%d/%m/%Y").date()
            except ValueError:
                try:
                    date_obj = datetime.strptime(input_date.strip(), "%d-%m-%Y").date()
                except ValueError:
                    try:
                        date_obj = du_parser.parse(input_date).date()
                    except:
                        return
        elif isinstance(input_date, datetime):
            date_obj = input_date.date()
        elif isinstance(input_date, date):
            date_obj = input_date
        else:
            return
        
        if date_obj.month >= 4:  # April onwards
            return f"FY{date_obj.year}-{date_obj.year + 1}"
        else:  # January to March
            return f"FY{date_obj.year - 1}-{date_obj.year}"
            
    except Exception:
        return

def add_financial_year_columns(df):
    if df.empty:
        return df
    
    df_copy = df.copy()
    
    # Check for Contract Date column and add "FY Contract"
    if 'Contract Date' in df_copy.columns:
        df_copy['FY Contract'] = df_copy['Contract Date'].apply(get_fy_from_date)
    
    # Check for Date of Invoice column and add "Invoice FY"
    if 'Date of Invoice' in df_copy.columns:
        df_copy['Invoice FY'] = df_copy['Date of Invoice'].apply(get_fy_from_date)
    
    # Check for Release Order Date column and add "RO FY"
    if 'Release Order Date' in df_copy.columns:
        df_copy['RO FY'] = df_copy['Release Order Date'].apply(get_fy_from_date)
    
    return df_copy


def generate_warranty_milestones(period, duration_months, percentage, amount):
    period_to_n = {"Monthly": 12, "Quarterly": 4, "Half Yearly": 2, "Annually": 1}
    periods_per_year = period_to_n.get(period, 1)
    total_years = duration_months / 12
    total_periods = int(periods_per_year * total_years)
                        
    if total_periods <= 0:
        return []
                        
    amount_per_period = amount / total_periods
    percentage_per_period = percentage / total_periods
                        
    milestones = []
    
    if period == "Monthly":
        for month in range(1, total_periods + 1):
            year = ((month - 1) // 12) + 1
            month_in_year = ((month - 1) % 12) + 1
            label = f"Warranty Month {month} (Year {year}, M{month_in_year}) ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
                                
    elif period == "Quarterly":
        for quarter in range(1, total_periods + 1):
            year = ((quarter - 1) // 4) + 1
            q_in_year = ((quarter - 1) % 4) + 1
            label = f"Warranty Q{q_in_year} Year {year} ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
                                
    elif period == "Half Yearly":
        for half in range(1, total_periods + 1):
            year = ((half - 1) // 2) + 1
            h_in_year = ((half - 1) % 2) + 1
            label = f"Warranty H{h_in_year} Year {year} ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
                                
    else:  # Annually
        for year in range(1, total_periods + 1):
            label = f"Warranty Year {year} ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))

    return milestones


def generate_amc_milestones(period, duration_months, percentage, total_amount):
    period_to_n = {"Monthly": 12, "Quarterly": 4, "Half Yearly": 2, "Annually": 1}
    periods_per_year = period_to_n.get(period, 1)
    total_years = duration_months / 12
    total_periods = int(periods_per_year * total_years)

    if total_periods <= 0:
        return []
                        
    amount_per_period = total_amount / total_periods
    percentage_per_period = percentage / total_periods
    milestones = []
    
    if period == "Monthly":
        for month in range(1, total_periods + 1):
            year = ((month - 1) // 12) + 1
            month_in_year = ((month - 1) % 12) + 1
            label = f"AMC Month {month} (Year {year}, M{month_in_year}) ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
        
    elif period == "Quarterly":
        for quarter in range(1, total_periods + 1):
            year = ((quarter - 1) // 4) + 1
            q_in_year = ((quarter - 1) % 4) + 1
            label = f"AMC Q{q_in_year} Year {year} ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
        
    elif period == "Half Yearly":
        for half in range(1, total_periods + 1):
            year = ((half - 1) // 2) + 1
            h_in_year = ((half - 1) % 2) + 1
            label = f"AMC H{h_in_year} Year {year} ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
        
    else:  # Annually
        for year in range(1, total_periods + 1):
            label = f"AMC Year {year} ({percentage_per_period:.2f}%)"
            milestones.append((label, amount_per_period))
                        
    return milestones


def calculate_days(ro_date_str, receive_date_str):
    if not ro_date_str or not receive_date_str:
        return None
    try:
        ro_date = datetime.strptime(ro_date_str, "%d/%m/%Y")
        receive_date = datetime.strptime(receive_date_str, "%d/%m/%Y")
        delta = (ro_date - receive_date).days
        return delta if delta >= 0 else None
    except:
        return None
    

# Duplicate functions
def is_duplicate_cn(cn: str) -> bool:
    if not cn:
        return False
    return cn in {wo.get('Contract Number', '') for wo in st.session_state['work_orders']}

def is_duplicate_subcn(subcn: str) -> bool:
    if not subcn:
        return False
    return subcn in {wo.get('Sub-Contract Number', '') for wo in st.session_state['work_orders']}
    
def is_duplicate_wonum(wonum: str) -> bool:
    if not wonum:
        return False
    return wonum in {wo.get('Work-Order Number', '') for wo in st.session_state['work_orders']}
    
def contract_exists_full(cn: str, subcn: str, wonum: str, item_name: str, item_location: str, item_category: str) -> bool:
        cn = (cn or "").strip()
        subcn = (subcn or "").strip()
        wonum = (wonum or "").strip()
        item_name = (item_name or "").strip()
        item_location = (item_location or "").strip()
        item_category = (item_category or "").strip()
        if not (cn and subcn and wonum and item_name and item_location and item_category):
            return False
        
        for wo in st.session_state.get('work_orders', []):
            if cn == (wo.get("Contract Number","") or "").strip() and subcn == (wo.get("Sub-Contract Number","") or "").strip() and wonum == (wo.get("Work-Order Number","") or "").strip():
                for it in wo.get("Items", []):
                    if (item_name == (it.get("Item Name","") or "").strip()
                        and item_location == (it.get("Item Location","") or "").strip()
                        and item_category == (it.get("Category","") or "").strip()):
                        return True
        return False    
    

def clear_all_inputs():
        keys = list(st.session_state.keys())
        for k in keys:
            if k.startswith("wo_"):
                del st.session_state[k]
        for k in list(st.session_state.keys()):
            if k.startswith("wo_sl_no_") or k.startswith("wo_name_") or k.startswith("wo_qty_") or k.startswith("wo_value_"):
                del st.session_state[k]
        # Also reset category locking trackers
        for k in ["wo_prev_cn", "wo_prev_subcn", "wo_prev_wonum"]:
            if k in st.session_state:
                del st.session_state[k]