import streamlit as st
import pandas as pd
from components import style_alternate_rows, create_metric_card, apply_css_styling
from utils import format_indian_currency, add_financial_year_columns, secure_file_uploader
from datetime import datetime, date, timedelta

# --------- NEW WORK ORDER TAB ---------
def tab1_workorder():
    st.markdown("#### Create New Work Order")

    wo_uploaded_proof = secure_file_uploader(
        "Upload **Proof** of Contract",
        type=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'],
        key="wo_uploaded_proof"
    )

    if 'work_orders' not in st.session_state:
        st.session_state['work_orders'] = []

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

    # Row 1
    r1c1, r1c2, r1c3, r1c4  = st.columns([2.5, 0.5, 1.5, 1.5])
    contract_number = r1c1.text_input("Contract Number", key="wo_contract_number")
    cn_value = contract_number.strip()
    cn_dup = is_duplicate_cn(cn_value)
    if cn_value:
        if cn_dup:
            r1c2.markdown("""<div style="margin-top:1.9rem;padding:6px 10px;border-radius:999px;
                display:inline-flex;align-items:center;gap:8px;font-size:0.85rem;
                background:#fee2e2;border:1px solid #fecaca;color:#991b1b;box-shadow:0 1px 0 rgba(0,0,0,0.02);">
                <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background:#ef4444;"></span> Exists
            </div>""", unsafe_allow_html=True)
        else:
            r1c2.markdown("""<div style="margin-top:1.9rem;padding:6px 10px;border-radius:999px;
                display:inline-flex;align-items:center;gap:8px;font-size:0.85rem;
                background:#ecfdf5;border:1px solid #bbf7d0;color:#065f46;box-shadow:0 1px 0 rgba(0,0,0,0.02);">
                <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background:#22c55e;"></span> Available
            </div>""", unsafe_allow_html=True)
    
    vendor = r1c3.text_input("Vendor", key="wo_vendor")
    location = r1c4.text_input("Location", key="wo_location")

    # Row 2
    r2c1, r2c2, r2c3 = st.columns([1.5, 1.5, 3])
    contract_value = r2c1.number_input("Contract Value ₹ (Basic)", min_value=0.0, step=1.0000, format="%.4f", key="wo_contract_value")
    gst_value = r2c2.number_input("GST (%)", min_value=0.0, max_value=100.0, value=5.0, step=1.00, format="%.2f", key="wo_gst_custom")
    contract_date = r2c3.date_input("Contract Date", value=datetime.today(), format="DD/MM/YYYY", key="wo_contract_date")

    # Row 3
    r3c1, r3c2, r3c3, r3c4 = st.columns([2.5, 0.5, 1.5, 1.5])
    workorder_number = r3c1.text_input("Work-Order Number", key="wo_workorder_number")
    wonum_value = workorder_number.strip()
    wonum_dup = is_duplicate_wonum(wonum_value)

    if wonum_value:
        if wonum_dup:
            r3c2.markdown("""<div style="margin-top:1.9rem;padding:6px 10px;border-radius:999px;
                display:inline-flex;align-items:center;gap:8px;font-size:0.85rem;
                background:#fee2e2;border:1px solid #fecaca;color:#991b1b;box-shadow:0 1px 0 rgba(0,0,0,0.02);">
                <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background:#ef4444;"></span> Exists
            </div>""", unsafe_allow_html=True)
        else:
            r3c2.markdown("""<div style="margin-top:1.9rem;padding:6px 10px;border-radius:999px;
                display:inline-flex;align-items:center;gap:8px;font-size:0.85rem;
                background:#ecfdf5;border:1px solid #bbf7d0;color:#065f46;box-shadow:0 1px 0 rgba(0,0,0,0.02);">
                <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background:#22c55e;"></span> Available
            </div>""", unsafe_allow_html=True)

    workorder_pct = r3c3.number_input("% Work-Order", min_value=0.0, max_value=100.00, step=1.00, format="%.2f", key="wo_workorder_pct")
    workorder_value = r3c4.number_input("Work-Order Value ₹ (Basic)", value=contract_value * (workorder_pct/100), min_value=0.0, step=1.0000, format="%.4f", key="wo_workorder_value")
    total_workorder_withgst = workorder_value * (1 + (gst_value/100))
    if workorder_value > contract_value:
        r3c4.caption(f"⚠️ Exceeds Contract Value: **{format_indian_currency(contract_value)}**")
    else: 
        r3c4.caption(f"Workorder Value (with GST): **{format_indian_currency(total_workorder_withgst)}**")
    
    # Row 4
    r4c1, r4c2, r4c3 = st.columns([2.5, 0.5, 3])
    subcontract_number = r4c1.text_input("Sub-Contract Number", key="wo_subcontract_number")
    subcn_value = subcontract_number.strip()
    subcn_dup = is_duplicate_subcn(subcn_value)
    if subcn_value:
        if subcn_dup:
            r4c2.markdown("""<div style="margin-top:1.9rem;padding:6px 10px;border-radius:999px;
                display:inline-flex;align-items:center;gap:8px;font-size:0.85rem;
                background:#fee2e2;border:1px solid #fecaca;color:#991b1b;box-shadow:0 1px 0 rgba(0,0,0,0.02);">
                <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background:#ef4444;"></span> Exists
            </div>""", unsafe_allow_html=True)
        else:
            r4c2.markdown("""<div style="margin-top:1.9rem;padding:6px 10px;border-radius:999px;
                display:inline-flex;align-items:center;gap:8px;font-size:0.85rem;
                background:#ecfdf5;border:1px solid #bbf7d0;color:#065f46;box-shadow:0 1px 0 rgba(0,0,0,0.02);">
                <span style="display:inline-block;width:8px;height:8px;border-radius:999px;background:#22c55e;"></span> Available
            </div>""", unsafe_allow_html=True)

    if "wo_prev_cn" not in st.session_state:
        st.session_state["wo_prev_cn"] = cn_value

    if "wo_prev_subcn" not in st.session_state:
        st.session_state["wo_prev_subcn"] = subcn_value
    
    if "wo_prev_wonum" not in st.session_state:
        st.session_state["wo_prev_wonum"] = wonum_value


    items_count = r4c3.number_input("Item(s) Count", min_value=1, value=1, step=1, key="wo_items_count")    
    
    # Row 5
    r5c1, r5c2 = st.columns(2)
    total_contract_with_gst = contract_value * (1 + (gst_value/100))
    r5c1.success(f"Total Contract Value (with GST): **{format_indian_currency(total_contract_with_gst)}**")
    
    # Validation (unchanged)
    missing_fields = []    
    if not cn_value: 
        missing_fields.append("Contract Number")
    if not location.strip():
        missing_fields.append("Location")
    if not vendor.strip(): 
        missing_fields.append("Vendor")
    if contract_value <= 0:
        missing_fields.append("Contract Value (₹)")
    if not subcontract_number.strip():
        missing_fields.append("Sub-Contract Number")
    if gst_value is None or gst_value < 0:
        missing_fields.append("GST")

    if not wo_uploaded_proof and missing_fields:
        r5c2.warning("Please upload the proof and fill all mandatory fields: " + ", ".join(missing_fields))
    elif not wo_uploaded_proof:
        r5c2.warning("Please upload the proof")
    elif missing_fields:
        r5c2.warning("Please fill all mandatory fields: " + ", ".join(missing_fields))
    
    
    st.markdown("#### Item Details")
    items_data = []
    calculated_total_value = 0.0
    item_validities = []
    any_full_exists = False

    for idx in range(1, items_count + 1):
        c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
        item_serial_no = c_a.text_input("Sl.", value=str(idx), disabled=True, key=f"item_sl_no_{idx}")
        item_name = c_b.text_input("Item Name", key=f"item_name_{idx}")
        item_location = c_c.text_input("Location", key=f"item_location_{idx}")

        category_options = ["Hardware", "Hardware (+ AMC)", "AMC", "Software", "Staff Cost", "Solution and Support", "Telecom", "Others",]
        category_disabled = not (cn_value and subcn_value and wonum_value)
        category = c_d.selectbox(
            "Category",
            category_options,
            placeholder="Select Category",
            key=f"item_category_{idx}",
            disabled=category_disabled,
        )

        item_qty = c_e.number_input("Qty", min_value=1, step=1, key=f"item_qty_{idx}")

        if category == "Staff Cost":
            item_val = c_f.number_input("Man per Month (₹)", min_value=0.0, step=1.0000, format="%.4f", key=f"item_value_{idx}")
        else:
            item_val = c_f.number_input("Value per Item (₹)", min_value=0.0, step=1.0000, format="%.4f", key=f"item_value_{idx}")

        item_val_qty = item_qty * item_val
        item_val_withtax = item_qty * item_val * (1 + (gst_value/100))
        
        if category == "Staff Cost":
            item_val_tax = c_g.number_input("Total Man per Month ₹ (with Tax)", value=item_val_withtax, step=1.0000, format="%.4f", key=f"item_val_withtax_{idx}")
        else:
            item_val_tax = c_g.number_input("Item Total ₹ (with Tax)", value=item_val_withtax, format="%.4f", key=f"item_val_withtax_{idx}")       

        item_remark = c_h.text_input("Remark", key=f"item_remark_{idx}")

        item_row = {
            "Item Sl. No.": idx,
            "Item Name": item_name,
            "Item Location": item_location,
            "Category": category,
            "Qty": item_qty,
            "Value per Item": float(item_val),
            "₹ without GST": float(item_val_qty),
            "GST": float(gst_value),
            "₹ with GST": float(item_val_tax),
            "Remark": item_remark,
        }
        
        if category == "Hardware":
            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            
            item_warranty_duration = c_d.number_input("Warranty Duration (Months)", min_value=1, value=36, step=1, key=f"item_warranty_duration_{idx}")
            item_warranty_years = (item_warranty_duration / 12)
            c_d.caption(f"{item_warranty_years:.2f} Years")
            item_warranty_pct = c_e.number_input("% Warranty", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key=f"item_warranty_pct_{idx}")
            item_rate_warranty = c_f.number_input("Rate per Item incl. Warranty", value=float(item_val * (1 + (item_warranty_pct/100))), format="%.4f", step=0.10, key=f"item_rate_warranty_{idx}")
            item_warranty_val_withtax = c_g.number_input("Total Value ₹ (with Tax)", value=float(item_rate_warranty * item_qty * (1 + (gst_value/100))), format="%.4f", key=f"item_warranty_val_withtax_{idx}") 
            add_remark = c_h.text_input("Addnl. Remark", key=f"add_remark_{idx}")

            item_row.update({ 
                "Warranty Duration (Months)": item_warranty_duration,
                "Warranty Duration (Years)": item_warranty_years,
                "% Warranty": item_warranty_pct,
                "Rate incl. Warranty": item_rate_warranty,
                "Warranty Total ₹ with GST": item_warranty_val_withtax,
                "Additional Remark": add_remark
            })

            to_add = float(item_warranty_val_withtax)

        elif category == "AMC":
            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            
            item_amc_duration = c_d.number_input("AMC Duration (Months)", min_value=1, value=48, step=1, key=f"item_amc_duration_{idx}")
            item_amc_years = (item_amc_duration / 12)
            c_d.caption(f"{item_amc_years:.2f} Years")
            item_amc_pct = c_e.number_input("% AMC", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key=f"item_amc_pct_{idx}")
            item_rate_amc = c_f.number_input("Rate per Item incl. AMC", value=float(item_val * (1 + (item_amc_pct/100))), format="%.4f", step=0.10, key=f"item_rate_amc_{idx}")
            item_amc_val_withtax = c_g.number_input("Item Total Value ₹ (with Tax)", value=float(item_rate_amc * item_qty * (1 + (gst_value/100))), format="%.4f", key=f"item_value_withtax_{idx}") 
            add_remark = c_h.text_input("Addnl. Remark", key=f"add_remark_{idx}")
            item_row.update({
                "AMC Duration (Months)": item_amc_duration,
                "AMC Duration (Years)": item_amc_years,
                "% AMC": item_amc_pct,
                "Rate incl. AMC": item_rate_amc,
                "AMC Total ₹ with GST": item_amc_val_withtax,
                "Additional Remark": add_remark
            })

            to_add = float(item_amc_val_withtax)

        elif category == "Telecom":
            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            subvendor = c_d.text_input("Sub-Vendor Name", key=f"item_subvendor_{idx}")         
            telecom_link = c_e.text_input("Link/Location", key=f"item_telecom_link_{idx}")
            telecom_type = c_f.text_input("Type", key=f"item_telecom_type_{idx}")
            telecom_capacity = c_g.text_input("Capacity", key=f"item_capacity_{idx}")
            add_remark = c_h.text_input("Addnl. Remark", key=f"add_remark_{idx}")
            item_row.update({
                "Telecom Link/Location": telecom_link,
                "Telecom Type": telecom_type,
                "Telecom Capacity": telecom_capacity,
                "Additional Remark": add_remark
            })
            
            to_add = float(item_val_tax)

        elif category == "Solution and Support":
            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            item_support_pct = c_c.number_input("% Support", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key=f"item_support_pct_{idx}")
            item_support_duration = c_d.number_input("Support Duration (Months)", min_value=1, value=48, step=1, key=f"item_support_duration_{idx}")
            item_support_years = (item_support_duration / 12)
            c_d.caption(f"{item_support_years:.2f} Years")

            item_support_period = c_e.selectbox(
                "Support Period",
                options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                index=0,
                key=f"item_support_period_{idx}"
            )
            if item_support_period == "Annually":
                c_e.caption(f"{item_support_years:.2f} Years")
            elif item_support_period == "Half Yearly":
                c_e.caption(f"{(item_support_years * 2):.2f} Half Years")
            elif item_support_period == "Quarterly":
                c_e.caption(f"{(item_support_years * 4):.2f} Quarters")
            elif item_support_period == "Monthly":
                c_e.caption(f"{item_support_duration:.2f} Months")


            item_support_start_date = c_f.date_input("Period Start Date", value=datetime.today(), format="DD/MM/YYYY", key=f"item_support_start_{idx}")
            item_rate_support = c_g.number_input("Rate per Item incl. Support", value=float(item_val * (1 + (item_support_pct/100))), format="%.4f", step=0.10, key=f"item_rate_support_{idx}")            
            item_support_val_withtax = c_h.number_input("Total Value ₹(with Tax)", value=float(item_rate_support * item_qty * (1 + (gst_value/100))), format="%.4f", key=f"item_value_withtax_{idx}") 

            item_row.update({
                "Support Duration (Months)":item_support_duration, 
                "Support Duration (Years)": item_support_years,
                "Support Period": item_support_period,
                "% Support": item_support_pct,
                "Rate incl. Support": item_rate_support,
                "Support Total ₹ with GST": item_support_val_withtax,
                "Period Start Date": item_support_start_date.strftime("%d/%m/%Y")
            })

            to_add =float(item_support_val_withtax)

        elif category == "Staff Cost":
            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            item_staff_period = None
            item_staff_from = None
            item_staff_to = None
            item_staff_start_date = None
            item_staff_duration = 0
            item_staff_years = 0.0

            mode = c_c.radio(
                "Duration",
                options=["Period", "From : To"],
                index=0,
                key=f"item_staff_mode_{idx}",
                horizontal=True,
            )
            
            if mode == "From : To":
                item_staff_from = c_d.date_input(
                    "From",
                    value=date.today(),
                    format="DD/MM/YYYY",
                    key=f"item_staff_from_{idx}",
                    )
                item_staff_to = c_e.date_input(
                    "To",
                    value=date.today(),
                    format="DD/MM/YYYY",
                    key=f"item_staff_to_{idx}",
                )
                
                if item_staff_to < item_staff_from:
                    c_d.caption("0.00 Years")
                    item_staff_duration = 0
                    item_staff_years = 0.0
                else:
                    start_y, start_m, start_d = item_staff_from.year, item_staff_from.month, item_staff_from.day
                    end_y, end_m, end_d = item_staff_to.year, item_staff_to.month, item_staff_to.day
                    months = (end_y - start_y) * 12 + (end_m - start_m)
                    if end_d >= start_d:
                        months += 1
                        months = max(months, 1)
                
                    item_staff_duration = months
                    item_staff_years = months / 12.0  
                c_d.caption(f"{(item_staff_years or 0.0):.2f} Years") 
            
            elif mode == "Period":
                item_staff_duration = c_d.number_input(
                    "Staff Duration (Months)",
                    min_value=12,
                    step=1,
                    key=f"item_staff_duration_{idx}",
                )
                item_staff_years = item_staff_duration / 12.0
                c_d.caption(f"{item_staff_years:.2f} Years")

                item_staff_period = c_e.selectbox(
                    "Staff Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key=f"item_staff_period_{idx}"
                    )
                if item_staff_period == "Annually":
                    c_e.caption(f"{item_staff_years:.2f} Years")
                elif item_staff_period == "Half Yearly":
                    c_e.caption(f"{(item_staff_duration / 6):.2f} Half Years")
                elif item_staff_period == "Quarterly":
                    c_e.caption(f"{(item_staff_duration / 3):.2f} Quarters")
                elif item_staff_period == "Monthly":
                    c_e.caption(f"{item_staff_duration:.2f} Months")                
        
            item_staff_start_date = c_f.date_input(
                "Staff Start Date",
                value=date.today(),
                format="DD/MM/YYYY",
                key=f"item_staff_start_{idx}",
            )
            
            add_remark = c_h.text_input("Addnl. Remark", key=f"add_remark_{idx}")

            item_row.update({
                "Staff Duration (Months)": item_staff_duration,
                "Staff Duration (Years)": item_staff_years,
                "Staff Period": item_staff_period,
                "Staff From": item_staff_from.strftime("%d/%m/%Y") if item_staff_from else "",
                "Staff To": item_staff_to.strftime("%d/%m/%Y") if item_staff_to else "",
                "Staff Start Date": item_staff_start_date.strftime("%d/%m/%Y"),
                "Additional Remark": add_remark,
            })
            
            to_add = float(item_val_tax)

        elif category == "Hardware (+ AMC)":
            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            item_warranty_duration = c_d.number_input("Warranty Duration (Months)", min_value=1, value=36, step=1, key=f"item_warranty_duration_{idx}")
            item_warranty_years = (item_warranty_duration / 12)
            c_d.caption(f"{item_warranty_years:.2f} Years")
            item_warranty_pct = c_e.number_input("% Warranty", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key=f"item_warranty_pct_{idx}")
            item_rate_warranty = c_f.number_input("Rate per Item incl. Warranty", value=float(item_val * (1 + (item_warranty_pct/100))), format="%.4f", step=0.10, key=f"item_rate_warranty_{idx}")
            item_warranty_val_withtax = c_g.number_input("Item Total Value ₹ (with Tax)", value=float(item_rate_warranty * item_qty * (1 + (gst_value/100))), format="%.4f", key=f"item_warranty_val_withtax_{idx}") 

            c_a, c_b, c_c, c_d, c_e, c_f, c_g, c_h = st.columns([0.3, 0.7, 0.65, 1, 0.8, 1, 1, 0.8])
            item_amc_duration = c_d.number_input("AMC Duration (Months)", min_value=1, value=48, step=1, key=f"item_amc_duration_{idx}")
            item_amc_years = (item_amc_duration / 12)
            c_d.caption(f"{item_amc_years:.2f} Years")
            item_amc_pct = c_e.number_input("% AMC", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key=f"item_amc_pct_{idx}")
            item_rate_amc = item_val * (1 + (item_amc_pct/100))
            item_rate_amc_pct = c_f.number_input("Rate per Item incl. AMC", value=item_rate_amc, format="%.4f", step=0.10, key=f"item_rate_amc_{idx}")            
            item_amc_val_withtax = item_rate_amc_pct * item_qty * (1 + (gst_value/100))
            item_total_amc_with = c_g.number_input("Total Value ₹ (with Tax)", value=item_amc_val_withtax, format="%.4f", key=f"item_value_withtax_{idx}") 
            add_remark = c_h.text_input("Addnl. Remark", key=f"add_remark_{idx}")

            item_row.update({
                "Warranty Duration (Months)": item_warranty_duration,
                "Warranty Duration (Years)": item_warranty_years,
                "% Warranty": item_warranty_pct,
                "Rate incl. Warranty": item_rate_warranty,
                "Warranty Total ₹ with GST": item_warranty_val_withtax,

                "AMC Duration (Months)": item_amc_duration,
                "AMC Duration (Years)": item_amc_years,
                "% AMC": item_amc_pct,
                "Rate incl. AMC": item_rate_amc,
                "AMC Total ₹ with GST": item_amc_val_withtax,

                "Additional Remark": add_remark
            })    
            to_add = float(item_total_amc_with) + float(item_warranty_val_withtax)
        
        else: 
            to_add = float(item_val_tax)
        
        calculated_total_value += float(to_add)
                
        effective_category = (category or "").strip()
        exists_item_full = contract_exists_full(cn_value, subcn_value, wonum_value, item_name, item_location, effective_category)
        any_full_exists = any_full_exists or exists_item_full

        if effective_category:
            c_a.caption(
                """<div style="margin-top:0.2rem;padding:4px 8px;border-radius:999px;display:inline-flex;align-items:center;gap:6px;font-size:0.75rem;{bg}{bd}{fg}"><span style="display:inline-block;width:6px;height:6px;border-radius:999px;{dot}"></span> {txt}</div>""".format(
                    bg="background:#fee2e2;" if exists_item_full else "background:#ecfdf5;",
                    bd="border:1px solid #fecaca;" if exists_item_full else "border:1px solid #bbf7d0;",
                    fg="color:#991b1b;" if exists_item_full else "color:#065f46;",
                    dot="background:#ef4444;" if exists_item_full else "background:#22c55e;",
                    txt="Exists" if exists_item_full else "Available",
                ),
                unsafe_allow_html=True,
            )

        ok = bool(item_name.strip()) and item_qty >= 1 and item_val > 0
        item_validities.append(ok)
        items_data.append(item_row)
        

    if not (all(item_validities) and len(items_data) >= 1):
        st.warning("Ensure each item has a name, quantity ≥ 1, and value per item > 0.")

    if abs(calculated_total_value - float(total_workorder_withgst)) > 0.01:
        st.warning(
            f"Value Mismatch: Total Value {format_indian_currency(calculated_total_value)} "
            f"vs Work Order value {format_indian_currency(total_workorder_withgst)}"
        )
    else:
        st.success("Value Verified: Items total matches the contract value.")
    
    if any_full_exists:
        st.warning("Submission disabled. Duplicate detected: Same Contract Number Sub-Contract Number, Work-Order Number, Item Name and Item Category already exist.")

    is_valid = (cn_value) and (not missing_fields) and all(item_validities) and (wo_uploaded_proof) and (not any_full_exists)

    

    a1, a2 = st.columns([2.5, 1.5])
    with a1:
        create_clicked = st.button("Create Work Order", key="create_wo", disabled=not is_valid, use_container_width=True)
    with a2:
        clear_clicked = st.button("Clear All", key="clear_wo", use_container_width=True)

    if clear_clicked:
        clear_all_inputs()
        st.rerun()

    if create_clicked and is_valid:
        work_order_summary = {
            "Contract Number": cn_value,
            "Sub-Contract Number": subcn_value,
            "Work-Order Number": wonum_value,
            "% Work-Order": float(workorder_pct),
            "Work-Order Value (Basic)": float(workorder_value),
            "Work-Order Value (with GST)": float(total_workorder_withgst),
            "Vendor": vendor.strip(),
            "Location": location.strip(),
            "Contract Date": contract_date.strftime("%d/%m/%Y"),
            "GST (%)": float(gst_value),
            "Contract Value": float(contract_value),
            "Total Contract Value (with GST)": float(total_contract_with_gst),
            "Item(s) Count": int(items_count),
            "Items": items_data,
            "Proof Filename": getattr(wo_uploaded_proof, "name", None),
            "Created": datetime.now().strftime("%d/%m/%Y %H:%M"),
        }
        st.session_state['work_orders'].append(work_order_summary)
        st.success(f"✅ Contract '{cn_value}' | Work Order '{wonum_value}' | Sub-Contract '{subcn_value}' created successfully!")
        st.rerun()

    # DISPLAY EXISTING WORK ORDERS
    if st.session_state.get('work_orders'):
        st.markdown("---")
        st.markdown("#### Existing Work Orders")

        wo_detailed_rows = []
        current_date = datetime.now()

        #contract-level columns
        
        base_cols = [
            "Contract Number", "Vendor Name", "Location", "Contract Date", "Contract Value", "GST", "Total Contract Value (with GST)",
            "Work-Order Number", "% Work-Order", "Work-Order Value (Basic)", "Work-Order Value (with GST)",
            "Sub-Contract Number", "Item(s) Count", "Item Sl. No.", "Item Name", "Category", "Qty", "Value per Item",
            "₹ without GST", "₹ with GST", "Ageing", "Remark"
        ]
        
        # category-specific columns
        extra_cols = [
            "Warranty Duration (Months)", "Warranty Duration (Years)", "% Warranty", "Rate incl. Warranty", "Warranty Total with GST",
            "AMC Duration (Months)", "AMC Duration (Years)", "% AMC", "Rate incl. AMC", "AMC Total with GST",
            "Telecom Link/Location", "Telecom Type", "Telecom Capacity",
            "% Support", "Support Duration (Months)", "Support Duration (Years)", "Support Period", "Rate incl. Support", "Support Total ₹ with GST",
            "Staff Duration (Months)", "Staff Duration (Years)", "Staff Period", "Staff From", "Staff To", "Staff Start Date",
            "Additional Remark"
        ]
       
        all_columns = base_cols + extra_cols

        for wo in st.session_state['work_orders']:
            try:
                contract_date_dt = datetime.strptime(wo.get("Contract Date", "01/01/2025"), "%d/%m/%Y")
                age_delta = current_date - contract_date_dt
                total_days = age_delta.days
                years = total_days // 365
                remaining_days = total_days % 365
                ageing = f"{years} year{'s' if years != 1 else ''}, {remaining_days} day{'s' if remaining_days != 1 else ''}" if years > 0 else f"{remaining_days} day{'s' if remaining_days != 1 else ''}"
            except:
                ageing = "N/A"

            items = wo.get("Items", [])
            if items:
                for i, item in enumerate(items):
                    row = {col: "" for col in all_columns}
                    if i == 0:
                        row.update({
                            "Contract Number": wo.get("Contract Number", ""),
                            "Sub-Contract Number": wo.get("Sub-Contract Number", ""),
                            "Vendor Name": wo.get("Vendor", ""),
                            "Location": wo.get("Location", ""),
                            "Contract Date": wo.get("Contract Date", ""),
                            "Contract Value": format_indian_currency(wo.get("Contract Value", 0.0)),
                            "GST": f"{wo.get('GST (%)', 0.0):.2f}%",
                            "Total Contract Value (with GST)": format_indian_currency(wo.get("Total Contract Value (with GST)", 0.0)),
                            "Work-Order Number": wo.get("Work-Order Number", ""),
                            "% Work-Order": f"{wo.get('% Work-Order', 0.0):.2f}%",
                            "Work-Order Value (Basic)": format_indian_currency(wo.get("Work-Order Value (Basic)", 0.0)),
                            "Work-Order Value (with GST)": format_indian_currency(wo.get("Work-Order Value (with GST)", 0.0)),
                            "Item(s) Count": wo.get("Item(s) Count", 0),
                            "Ageing": ageing,
                        })
                        
                    row.update({
                        "Item Sl. No.": item.get("Item Sl. No.", ""),
                        "Item Name": item.get("Item Name", ""),
                        "Item Location": item.get("Item Location", ""),
                        "Category": item.get("Category", ""),
                        "Qty": item.get("Qty", 0),
                        "Value per Item": format_indian_currency(item.get("Value per Item", 0)),
                        "₹ without GST": format_indian_currency(item.get("₹ without GST", 0)),
                        "₹ with GST": format_indian_currency(item.get("₹ with GST", 0)),
                        "Remark": item.get("Remark", ""),
                    })
                    
                    # Category extras if present
                    for ec in extra_cols:
                        if ec in item:
                            if "Rate" in ec or "Total" in ec or "₹" in ec:
                                row[ec] = format_indian_currency(item.get(ec, 0.0))
                            else:
                                row[ec] = item.get(ec, "")
                    wo_detailed_rows.append(row)

            else:
                row = {col: "" for col in all_columns}
                row.update({
                    "Contract Number": wo.get("Contract Number", ""),
                    "Sub-Contract Number": wo.get("Sub-Contract Number", ""),
                    "Vendor Name": wo.get("Vendor", ""),
                    "Location": wo.get("Location", ""),
                    "Contract Date": wo.get("Contract Date", ""),
                    "Contract Value": format_indian_currency(wo.get("Contract Value", 0.0)),
                    "Total Contract Value (with GST)": format_indian_currency(wo.get("Total Contract Value (with GST)", 0.0)),
                    "Work-Order Number": wo.get("Work-Order Number", ""),
                    "% Work-Order": f"{wo.get('% Work-Order', 0.0):.2f}%",
                    "Work-Order Value (Basic)": format_indian_currency(wo.get("Work-Order Value (Basic)", 0.0)),
                    "Work-Order Value (with GST)": format_indian_currency(wo.get("Work-Order Value (with GST)", 0.0)),
                    "Item(s) Count": wo.get("Item(s) Count", 0),
                    "Item Sl. No.": "",
                    "Item Name": "",
                    "Item Location": "",
                    "Category": "",
                    "Qty": 0,
                    "Value per Item": "",
                    "₹ without GST": "",
                    "GST": f"{gst_value:.2f}%",
                    "₹ with GST": "",
                    "Ageing": ageing
                })
                wo_detailed_rows.append(row)

        if wo_detailed_rows:
            df_wo_detailed = pd.DataFrame(wo_detailed_rows)[all_columns]
            df_wo_detailed_with_fy = add_financial_year_columns(df_wo_detailed)
            st.dataframe(style_alternate_rows(df_wo_detailed_with_fy), use_container_width=True, hide_index=True)

            unique_contracts = len(st.session_state['work_orders'])
            total_contract_value_sum = sum([wo.get("Contract Value", 0) for wo in st.session_state['work_orders']])
            total_value_with_gst_sum = sum([wo.get("Contract Value", 0) * (1 + wo.get("GST (%)", 0) / 100) for wo in st.session_state['work_orders']])
            total_items = sum([wo.get("Item(s) Count", 0) for wo in st.session_state['work_orders']])

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Work Orders", unique_contracts)
            with col2:
                st.metric("Total Contract Value", format_indian_currency(total_contract_value_sum))
            with col3:
                st.metric("Total Value with GST", format_indian_currency(total_value_with_gst_sum))
            with col4:
                st.metric("Total Items", int(total_items))