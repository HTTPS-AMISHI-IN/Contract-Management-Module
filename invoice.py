import streamlit as st
import pandas as pd
from components import style_alternate_rows, apply_css_styling, create_metric_card
from utils import format_indian_currency, format_indian_currency, generate_amc_milestones, generate_warranty_milestones, calculate_days, secure_file_uploader
from math import ceil
from datetime import datetime, date, timedelta

# --------- NEW INVOICE ---------
def tab2_invoice():
    st.markdown("#### Add Invoice(s)")
    if not st.session_state.get('work_orders'):
        st.warning("⚠️ **No Work Orders Available.** Please create a work order first. Invoices can only be created for items that exist in work orders.")

    invoice_uploaded_proof = secure_file_uploader(
        "Upload **Proof** of Invoice",
        type=['pdf', 'doc', 'docx', 'jpg', 'jpeg', 'png'],
        key="invoice_uploaded_proof"
    )

    # Row 1
    r1col1, r1col2, r1col3 = st.columns(3)
    invoice_no = r1col1.text_input("Invoice Number", key="main_invoice_no")
    invoice_date = r1col2.date_input("Date of Invoice", value=date.today(), format="DD/MM/YYYY", key="main_invoice_date")
    invoice_location = r1col3.text_input("Invoice Location", key="invoice_location")

    # Row 2
    r2col1, r2col2, r2col3, r2col4 = st.columns([3, 1.5, 1.5, 3])
    all_contract_numbers = [wo.get("Contract Number", "") for wo in st.session_state["work_orders"]]
    contract_numbers = list(dict.fromkeys(all_contract_numbers))
    contract_no = r2col1.selectbox("Contract Number", options=contract_numbers, key="main_contract_no")
    selected_contract = next((wo for wo in st.session_state["work_orders"] if wo.get("Contract Number") == contract_no), None)
    

    vendor = r2col2.text_input("Vendor", value=selected_contract.get('Vendor', '') if selected_contract else '', key="wo_vendor_display", disabled=True)
    locate = r2col3.text_input("Contract Location", value=selected_contract.get('Location', '') if selected_contract else '', key="wo_location_display", disabled=True)
    contract_date_display = r2col4.text_input("Contract Date", value=selected_contract.get('Contract Date', '') if selected_contract else '', key="wo_contract_date_display", disabled=True)

    # Row 3
    r3col1, r3col2, r3col3, r3col4 = st.columns([3, 1.5, 1.5, 3])
    wo_numbers = [
        wo.get("Work-Order Number", "")
        for wo in st.session_state['work_orders']
        if wo.get('Contract Number') == contract_no
    ]
    
    selected_wonum = r3col1.selectbox("Work-Order Number", options=[""] + wo_numbers, key="main_workorder_no")

    wo_entry = next((
        wo for wo in st.session_state['work_orders']
        if wo.get('Contract Number') == contract_no and wo.get('Work-Order Number') == selected_wonum
    ), None) if (contract_no and selected_wonum) else None

    pct_wo = float(wo_entry.get("% Work-Order", 0.0) if wo_entry else 0.0)
    val_wo_basic = float(wo_entry.get("Work-Order Value (Basic)", 0.0) if wo_entry else 0.0)
    val_wo_gst = float(wo_entry.get("Work-Order Value (with GST)", 0.0) if wo_entry else 0.0)

    r3col2.text_input("% Work-Order", value=f"{pct_wo:.2f}%", key="wo_pct_display")
    r3col3.text_input("Work-Order Value Basic (₹)", value=val_wo_basic, key="wo_val_basic_display")
    r3col3.caption(f"With GST: {format_indian_currency(val_wo_gst)}")
    
    admissible_amount = r3col4.number_input("Admissible Amount (₹)", min_value=1.00, step=1.0, format="%.4f", key="main_admissible_amount")
    admissible = float(admissible_amount or 0.0)    

    # Row 4:
    r4col1, r4col2, r4col3 = st.columns(3)
    subcontract_numbers = [
        wo.get("Sub-Contract Number", "")
        for wo in st.session_state["work_orders"]
        if wo.get("Contract Number") == contract_no and wo.get("Work-Order Number") == selected_wonum
    ] if (contract_no and selected_wonum) else []
    subcontract_no = r4col1.selectbox("Sub-Contract Number", options=[""] + subcontract_numbers, key="main_subcontract_no")

    actual_contract_value = float(selected_contract.get('Contract Value', 0.0) if selected_contract else 0.0)
    actual_contract_value_gst = float(selected_contract.get('Total Contract Value (with GST)', 0.0) if selected_contract else 0.0)

    contract_value = r4col2.text_input("Total Contract Value (₹)", value=float(actual_contract_value), key="wo_contract_value_display")
    r4col2.caption(f"With GST: {format_indian_currency(float(actual_contract_value_gst))}")
    invoice_value = r4col3.number_input("Invoice Value (₹)", min_value=0.0, step=1.0000, format="%.4f", key="main_invoice_value")

    available_items = []
    if contract_no and selected_wonum and subcontract_no:
        wo_items_entry = next((
            wo for wo in st.session_state['work_orders']
            if wo.get('Contract Number') == contract_no
            and wo.get('Work-Order Number') == selected_wonum
            and wo.get('Sub-Contract Number') == subcontract_no
        ), None)
        available_items = wo_items_entry.get('Items', []) if wo_items_entry else []
    

    # Row 5: quantity, value per item, GST
    r5col1, r5col2, r5col3, r5col4 = st.columns([3, 1.5, 1.5, 3])
    item_names = [item.get('Item Name', '') for item in available_items]
    item_name = r5col1.selectbox("Item Name", options=[""] + item_names, key="main_item_name")

    selected_item = next((it for it in available_items if it.get('Item Name','') == item_name), None) if item_name else None
    derived_category = (selected_item or {}).get('Category', '')
    derived_item_location = (selected_item or {}).get('Item Location', '')
    r5col2.text_input("Category", value=derived_category, key="wo_category_display", disabled=True)
    r5col3.text_input("Item Location", value=derived_item_location, key="wo_item_location_display", disabled=True)

    tax = r5col4.number_input("Invoice GST (%)", min_value=0.00, max_value=100.00, step=5.00, key="main_tax")
    
    admissible_gst = admissible * (1 + (tax/100))
    if admissible > actual_contract_value:
        r3col4.caption(f"⚠️ Exceeds Contract Value {format_indian_currency(actual_contract_value)}")
    elif admissible > val_wo_basic:
        r3col4.caption(f"⚠️ Exceeds Work-Order Value {format_indian_currency(val_wo_basic)}")
    else:
        r3col4.caption(f"With GST: {format_indian_currency(float(admissible_gst))}")

    # Row 6
    r6col1, r6col2, r6col3 = st.columns(3)
    derived_max_qty = int((selected_item or {}).get('Qty', 0) or 0)
    derived_unit_value = float((selected_item or {}).get('Value per Item', 0.0) or 0.0)

    if selected_item and derived_max_qty > 0:
        quantity = r6col1.selectbox("Quantity", options=list(range(1, derived_max_qty + 1)), key="main_quantity")
    else:
        quantity = r6col1.number_input("Quantity", min_value=1, value=1, disabled=True, key="main_quantity")
        if not selected_item:
            r6col1.caption("Select an item to enable quantity selection")
            
    r6col2.number_input("Item Value (₹)", value=float(derived_unit_value * quantity), format="%.4f", key="wo_item_value_displayed")
    r6col2.caption(f"Value per Item: {format_indian_currency(derived_unit_value)}")
       
    if invoice_value > 0 and actual_contract_value > 0 and admissible > 0:
            if invoice_value > actual_contract_value:
                r6col3.error(f"⚠️ Invoice Value Exceeds **Contract Value** ")
            elif invoice_value > admissible:
                r6col3.warning(f"⚠️ Invoice Value Exceeds **Admissible Value**")
            else: 
                r6col3.markdown(f"Total Invoice Value (with GST): **{format_indian_currency(invoice_value * (1 + tax/100))}**")
    
    # actual values for processing
    actual_vendor = selected_contract.get('Vendor', '') if selected_contract else ''
    actual_location = selected_contract.get('Location', '') if selected_contract else ''
    actual_category = derived_category or (selected_contract.get('Category', '') if selected_contract else '')
    actual_contract_value_num = actual_contract_value


    # PROCESS TRACKING - Only show when category is selected
    category_info = {
        "Hardware": {"color": "#9333ea", "has_warranty": True},
        "Hardware (+ AMC)": {"color": "#f6ff00", "has_amc_warranty": True},
        "AMC": {"color": "#9aea61", "has_amc": True},
        "Solution and Support": {"color": "#f59e0b", "has_solution": True},
        "Software": {"color": "#3b5af6", "has_software": True},
        "Telecom": {"color": "#63f1ef", "has_telecom": True},
        "Staff Cost": {"color": "#e11d48", "has_staffcost": True},
        "Others": {"color": "#636262", "has_others": True}
    }
    
    info = category_info.get(actual_category, category_info["Others"])
    has_amc = info.get("has_amc", False)
    has_warranty = info.get("has_warranty", False)
    has_amc_warranty = info.get("has_amc_warranty", False)
    has_software = info.get("has_software", False)
    has_staffcost = info.get("has_staffcost", False)
    has_telecom = info.get("has_telecom", False)
    has_solution = info.get("has_solution", False)
    has_others = info.get("has_others", False)

    if actual_category:
        st.markdown("---")
        st.markdown("#### Process Tracking")

        st.markdown(f"""
        <div style="background: {info['color']}15; border-left: 4px solid {info['color']}; padding: 1rem; border-radius: 8px; margin: 1rem 0;">
        <strong>{actual_category} Category Selected</strong><br>
        </div>""", unsafe_allow_html=True)        


        # Warranty
        if has_warranty:
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("###### Payment Milestones")
                
            with col2:
                st.markdown("###### Warranty Payment Distribution")

            col1, col2, col3, col4, col5, col6 = st.columns(6)
            
            with col1:
                delivery_percentage = st.number_input(
                    "Delivery (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=40.0,
                    step=1.0,
                    format="%.1f",
                    key="delivery_percentage",
                )
                delivery_amount = (admissible * delivery_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(delivery_amount)}")
            
            with col2:
                uat_submission_percentage = st.number_input(
                    "Power ON / UAT Submission % ",
                    min_value=0.0,
                    max_value=100.0,
                    value=20.0,
                    step=1.0,
                    format="%.1f",
                    key="uat_submission_percentage",
                )
                uat_submission_amount = (admissible * uat_submission_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(uat_submission_amount)}")
            
            with col3:
                uat_percentage = st.number_input(
                    "UAT Completion (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=25.0,
                    step=1.0,
                    format="%.1f",
                    key="uat_percentage",
                )
                uat_amount = (admissible * uat_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(uat_amount)}")
            
            with col4:
                warranty_percentage = st.number_input(
                    "Warranty (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=15.0,
                    step=1.0,
                    format="%.1f",
                    key="warranty_percentage",
                )
                warranty_amount = (admissible * warranty_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(warranty_amount)}")

            
            with col5:
                default_warranty_m = int((selected_item or {}).get('Warranty Duration (Months)', 12) or 12)
                warranty_duration = st.number_input(
                    "Warranty Duration (Months)",
                    min_value=1, value=default_warranty_m, step=1, key="warranty_duration"
                )
                warranty_years = (warranty_duration / 12)
                st.caption(f"{warranty_years:.2f} Years")                
                

            with col6:
                warranty_period = st.selectbox(
                    "Warranty Claiming Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key=f"warranty_period"
                )

            with col1:
            # Validate total percentage
                total_milestone_percentage = delivery_percentage + uat_submission_percentage + uat_percentage + warranty_percentage
                if abs(total_milestone_percentage - 100.0) > 0.1:
                    st.warning(f"⚠️ **Total Milestone Percentage** = {total_milestone_percentage:.1f}% (Should be 100%)")
                else:
                    st.markdown(f"**Total Milestone** = {total_milestone_percentage:.2f}%")
        
        # AMC Category
        elif has_amc:
            col1, col2, col3, col4, col5 = st.columns(5)
            with col1:
                amc_percentage = st.number_input(
                    "AMC (%)",
                    min_value=0.0, max_value=100.0, value=40.0, step=1.0, format="%.1f",
                    key="amc_percentage",
                )
                st.caption(f"Amount:{admissible * (amc_percentage/100)} | With GST:{(admissible * (amc_percentage/100) * (1 + (tax/100)))}")

            with col2:
                default_amc_m = int((selected_item or {}).get('AMC Duration (Months)', 12) or 12)
                amc_duration = st.number_input(
                    "AMC Duration (Months)", min_value=1, value=default_amc_m, step=1, key="amc_duration"
                )
                st.caption(f"{(amc_duration / 12):.2f} Years")
            
            with col3:
                amc_period = st.selectbox(
                    "AMC Claiming Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key=f"amc_period"
                )
                if amc_period == "Annually":
                    st.caption(f"Amount per Year: {format_indian_currency((admissible * amc_percentage/100) / (amc_duration / 12) if admissible > 0 else 0)}")
                elif amc_period == "Half Yearly":
                    st.caption(f"Amount per Half Year: {format_indian_currency((admissible * amc_percentage/100) / (amc_duration / 6) if admissible > 0 else 0)}")
                elif amc_period == "Quarterly":
                    st.caption(f"Amount per Quarter: {format_indian_currency((admissible * amc_percentage/100) / (amc_duration / 3) if admissible > 0 else 0)}")
                elif amc_period == "Monthly":
                    st.caption(f"Amount per Month: {format_indian_currency((admissible * amc_percentage/100) / amc_duration if admissible > 0 else 0)}")

            with col4:
                amc_start_date = st.date_input(
                        "AMC Start Date",
                        value=date.today(),
                        format="DD/MM/YYYY",
                        key="amc_start_date",
                    )

            with col5:
                def build_starting_options(period: str, start_d: date, months: int):
                    months = max(1, int(months))
                    out = []
                    if period == "Annually":
                        years = ceil(months / 12)
                        for i in range(years):
                            out.append(f"Year {i+1} ({start_d.year + i})")
                    elif period == "Half Yearly":
                        halfs = ceil(months / 6)
                        for i in range(halfs):
                            out.append(f"H{i+1} {start_d.year + (i//2)}")
                    elif period == "Quarterly":
                        quarters = ceil(months / 3)
                        for i in range(quarters):
                            out.append(f"Q{i+1}")
                            
                    else:
                        for i in range(months):
                            out.append(f"Month {i+1}")
                    return out

                starting_options = build_starting_options(amc_period, amc_start_date, int(amc_duration))
                if not starting_options:
                    starting_options = ["Start"]
                starting_label = st.selectbox(
                    f"Select Starting {amc_period.split()[0]}",
                    options=starting_options,
                    index=0,
                    key="amc_starting_label",
                )
                st.caption(f"Payments will be made {amc_period} starting from {starting_label}") 

        # Warranty + AMC
        elif has_amc_warranty:
            col1, col2, col3 = st.columns([2, 2, 4])
            with col1:
                st.markdown("###### Payment Milestones")
                
            with col2:
                st.markdown("###### Warranty Payment Distribution")
            
            with col3:
                st.markdown("###### AMC Payment Distribution")

            pm1, wp2, ap3, ap4 = st.columns([2, 2, 2, 2])
            
            with pm1:
                delivery_percentage = st.number_input(
                    "Delivery (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=40.0,
                    step=1.0,
                    format="%.1f",
                    key="delivery_percentage",
                )
                delivery_amount = (admissible * delivery_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(delivery_amount)}")
            
                uat_submission_percentage = st.number_input(
                    "Power ON / UAT Submission % ",
                    min_value=0.0,
                    max_value=100.0,
                    value=20.0,
                    step=1.0,
                    format="%.1f",
                    key="uat_submission_percentage",
                )
                uat_submission_amount = (admissible * uat_submission_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(uat_submission_amount)}")
            
                uat_percentage = st.number_input(
                    "UAT Completion (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=25.0,
                    step=1.0,
                    format="%.1f",
                    key="uat_percentage",
                )
                uat_amount = (admissible * uat_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(uat_amount)}")
            
            with wp2:
                warranty_percentage = st.number_input(
                    "Warranty (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=15.0,
                    step=1.0,
                    format="%.1f",
                    key="warranty_percentage",
                )
                warranty_amount = (admissible * warranty_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(warranty_amount)}")

            
                default_warranty_m = int((selected_item or {}).get('Warranty Duration (Months)', 12) or 12)
                warranty_duration = st.number_input(
                    "Warranty Duration (Months)",
                    min_value=1, value=default_warranty_m, step=1, key="warranty_duration"
                )
                warranty_years = (warranty_duration / 12)
                st.caption(f"{warranty_years:.2f} Years")                
                

                warranty_period = st.selectbox(
                    "Warranty Claiming Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key=f"warranty_period"
                )

            with ap3:
                amc_percentage = st.number_input(
                    "AMC (%)",
                    min_value=0.0, max_value=100.0, value=40.0, step=1.0, format="%.1f",
                    key="amc_percentage",
                )
                amc_amount = admissible * (amc_percentage/100)
                st.caption(f"Amount:{amc_amount} | With GST:{( amc_amount * (1 + (tax/100)))}")


                default_amc_m = int((selected_item or {}).get('AMC Duration (Months)', 12) or 12)
                amc_duration = st.number_input(
                    "AMC Duration (Months)", min_value=1, value=default_amc_m, step=1, key="amc_duration"
                )
                st.caption(f"{(amc_duration / 12):.2f} Years")

                amc_period = st.selectbox(
                    "AMC Claiming Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key=f"amc_period"
                )
                if amc_period == "Annually":
                    st.caption(f"Amount per Year: {format_indian_currency((admissible * amc_percentage/100) / (amc_duration / 12) if admissible > 0 else 0)}")
                elif amc_period == "Half Yearly":
                    st.caption(f"Amount per Half Year: {format_indian_currency((admissible * amc_percentage/100) / (amc_duration / 6) if admissible > 0 else 0)}")
                elif amc_period == "Quarterly":
                    st.caption(f"Amount per Quarter: {format_indian_currency((admissible * amc_percentage/100) / (amc_duration / 3) if admissible > 0 else 0)}")
                elif amc_period == "Monthly":
                    st.caption(f"Amount per Month: {format_indian_currency((admissible * amc_percentage/100) / amc_duration if admissible > 0 else 0)}") 

            with ap4:
                amc_start_date = st.date_input(
                        "AMC Start Date",
                        value=date.today(),
                        format="DD/MM/YYYY",
                        key="amc_start_date",
                )
                st.caption("")
                st.caption("")

                def build_starting_options(period: str, start_d: date, months: int):
                    months = max(1, int(months))
                    out = []
                    if period == "Annually":
                        years = ceil(months / 12)
                        for i in range(years):
                            out.append(f"Year {i+1} ({start_d.year + i})")
                    elif period == "Half Yearly":
                        halfs = ceil(months / 6)
                        for i in range(halfs):
                            out.append(f"H{i+1} {start_d.year + (i//2)}")
                    elif period == "Quarterly":
                        quarters = ceil(months / 3)
                        for i in range(quarters):
                            out.append(f"Q{i+1}")
                            
                    else:
                        for i in range(months):
                            out.append(f"Month {i+1}")
                    return out

                starting_options = build_starting_options(amc_period, amc_start_date, int(amc_duration))
                if not starting_options:
                    starting_options = ["Start"]
                starting_label = st.selectbox(
                    f"Select Starting {amc_period.split()[0]}",
                    options=starting_options,
                    index=0,
                    key="amc_starting_label",
                )
                st.caption(f"Payments will be made {amc_period} starting from {starting_label}") 
                
        # Software Category
        elif has_software:    
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("###### Payment Milestones")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                delivery_percentage = st.number_input(
                    "Delivery (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=70.0,
                    step=1.0,
                    format="%.2f",
                    key="main_delivery_percentage",
                )
                delivery_amount = (admissible * delivery_percentage / 100) if admissible > 0 else 0
                st.caption(f"Amount: {format_indian_currency(delivery_amount)}")
            
            with col2:
                software_duration = st.number_input("Software Duration (Months)", min_value=1, step=1, value=12, key="main_software_duration")

                software_years = float(software_duration / 12)
                st.caption(f"{software_years:.2f} Years")

            with col3:
                software_support_percentage = st.number_input(
                    "Support Percentage (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=30.0,
                    format="%.2f",
                    step=1.00,
                    key="main_software_support_percentage",
                )

                software_support_amount = ((admissible * software_support_percentage) / 100) if admissible > 0 else 0 
                yearly_support_percentage = (software_support_percentage / software_years) if software_duration > 0 else 0
                yearly_support_amount = (software_support_amount / software_years) if software_duration > 0 else 0
                st.caption(f"**Total** = {format_indian_currency(software_support_amount)}")

            col1, col2 = st.columns([3.5, 2.33])
            with col1:
                total_percentage = delivery_percentage + software_support_percentage
                if abs(total_percentage - 100.0) > 0.1:
                    st.warning(f"⚠️ **Total Milestone Percentage** = {total_percentage:.1f}% (Should be 100%)")
                else:
                    st.markdown(f"**Total Milestone** = {total_percentage:.2f}%")
        
        elif has_solution:
            st.markdown("###### Payment Milestones")
            col1, col2 = st.columns(2)
            with col1:
                if "sol_custom_count" not in st.session_state:
                    st.session_state["sol_custom_count"] = 2
                sol_count = st.number_input(
                    "Number of Milestones",
                    min_value=1, max_value=10, step=1,
                    value=st.session_state["sol_custom_count"],
                    key="main_sol_custom_count",
                )
                st.session_state["sol_custom_count"] = int(sol_count)

            total_percentage = 0.0
            sol_rows = []

            for i in range(1, int(sol_count) + 1):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    pct_key = f"main_custom_percentage_{i}"
                    pct = st.number_input(
                        f"({i}) Support %",
                        min_value=0.0, max_value=100.0, step=1.0, format="%.2f",
                        key=pct_key,
                        value=st.session_state.get(pct_key, 0.0),
                    )
                    row_amount = (admissible or 0.0) * (pct / 100.0)
                    st.caption(f"Amount: {format_indian_currency(row_amount)}")
                    total_percentage += pct

                with col2:
                    start_key = f"main_solution_support_start_{i}"
                    sol_sup_start = st.date_input(
                        "Support Start Date",
                        value=date.today(),
                        format="DD/MM/YYYY",
                        key=start_key,
                    )
                
                with col3:
                    sol_period_key = f"main_solution_support_period_{i}"
                    sol_sup_period = st.selectbox(
                        "Support Period",
                        options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                        index=0,
                        key=sol_period_key,
                    )
                with col4:
                    sol_duration_key = f"main_solution_support_duration_{i}"
                    sol_sup_duration = st.number_input(
                        "Support Duration (Months)",
                        min_value=1, value=12, step=1,
                        key=sol_duration_key,
                    )
                    sol_sup_years = (sol_sup_duration / 12)
                    st.caption(f"{sol_sup_years:.2f} Years")
                
                sol_rows.append({
                    "idx": i,
                    "percentage": pct,
                    "amount": row_amount,
                    "period": sol_sup_period,
                    "start_date": sol_sup_start,
                    "duration": sol_sup_duration,
                })

            # Validation 
            col1, col2 = st.columns([3.5, 2.33])
            with col1:
                if abs(total_percentage - 100.0) > 0.1:
                    st.warning(f"⚠️**Total Milestone Percentage** = {total_percentage:.1f}% (Should be 100%)")
                else:
                    st.markdown(f"**Total Milestone** = {total_percentage:.2f}%")

            st.session_state["sol_custom_total"] = total_percentage
            st.session_state["sol_support_rows"] = sol_rows
            

        elif has_staffcost:
            st.markdown("##### Milestones")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                staff_duration = st.number_input(
                    "Staff Duration (Months)",
                    min_value=1, value=12, step=1,
                    key="main_staff_duration",
                )
                try:
                    staff_duration = int(staff_duration)
                except (TypeError, ValueError):
                    staff_duration = 12
                if staff_duration < 1:
                    staff_duration = 1
                staff_duration_years = max(1, int(round(staff_duration / 12.0)))
                
            with col2:
                staff_start = st.date_input(
                    "Staff Date",
                    value=date.today(),
                    format="DD/MM/YYYY",
                    key="main_staff_start_date",
                )
                
            with col3:
                staff_period = st.selectbox(
                    "Staff Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key="main_staff_period",
                )
            
            period_to_n = {"Monthly": 12, "Quarterly": 4, "Half Yearly": 2, "Annually": 1}
            installs_per_year = int(period_to_n.get(staff_period, 4))
            total_installs = int(installs_per_year * staff_duration_years)
            per_install_amount = (float(admissible or 0.0) / total_installs) if total_installs > 0 else 0.0
            total_install_amount = per_install_amount * total_installs
            
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.caption(f"Installments/year: {installs_per_year}")
            with c2:
                st.caption(f"Total installments: {total_installs}")
            with c3:
                st.caption(f"Per installment: {format_indian_currency(per_install_amount)}")
            with c4:
                st.caption(f"Total Amount: {format_indian_currency(total_install_amount)}")

            def generate_installment_labels(period: str, years: int):
                period = period or "Quarterly"
                try:
                    years = int(years)
                except (TypeError, ValueError):
                    years = 1
                if years < 1:
                    years = 1
                    
                if period == "Monthly":
                    return [f"Month {i}" for i in range(1, 12 * years + 1)]
                elif period == "Quarterly":
                    labels = []
                    for y in range(1, years + 1):
                        for q in ["Q1", "Q2", "Q3", "Q4"]:
                            labels.append(f"{q} Year {y}")
                    return labels
                elif period == "Half Yearly":
                    return [f"H1 Year {y}" for y in range(1, years + 1)] + \
                        [f"H2 Year {y}" for y in range(1, years + 1)]
                else:
                    return [f"Year {y}" for y in range(1, years + 1)]
                
            staff_installment_labels = generate_installment_labels(staff_period, staff_duration_years)
            st.session_state["main_staff_installments_per_year"] = installs_per_year
            st.session_state["main_staff_total_installments"] = total_installs
            st.session_state["main_staff_amount_per_installment"] = float(per_install_amount)
            st.session_state["main_staff_installment_labels"] = staff_installment_labels
    
        # Telecom
        elif has_telecom:
            st.markdown("##### Billing Milestones")
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                telecom_duration = st.number_input(
                    "Telecom Duration (Months)",
                    min_value=1, max_value=120, value=12, step=1,
                    key="main_telecom_duration",
                )
                try:
                    telecom_duration = int(telecom_duration)
                except (TypeError, ValueError):
                    telecom_duration = 12
                if telecom_duration < 1:
                    telecom_duration = 1

                telecom_years = max(1, int(round(telecom_duration / 12.0)))
                
            with col2:
                tel_start = st.date_input(
                    "Billing Start Date",
                    value=date.today(),
                    format="DD/MM/YYYY",
                    key="main_telecom_billing_start",
                )
            with col3:
                tel_period = st.selectbox(
                    "Billing Period",
                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                    index=0,
                    key="main_telecom_billing_period",
                )
            
            period_to_n = {"Monthly": 12, "Quarterly": 4, "Half Yearly": 2, "Annually": 1}
            tel_installs_per_year = int(period_to_n.get(tel_period, 4))
            tel_total_installs = int(tel_installs_per_year * telecom_years)
            tel_per_install_amount = (float(admissible or 0.0) / tel_total_installs) if tel_total_installs > 0 else 0.0
            tel_total_install_amount = tel_total_installs * tel_per_install_amount

            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.caption(f"Installments/year: {tel_installs_per_year}")
            with c2:
                st.caption(f"Total installments: {tel_total_installs}")
            with c3:
                st.caption(f"Per installment: {format_indian_currency(tel_per_install_amount)}")
                
            st.markdown(f"**Total Amount: {format_indian_currency(tel_total_install_amount)}**")

            def generate_tel_labels(period: str, years: int):
                period = period or "Quarterly"
                try:
                    years = int(years)
                except (TypeError, ValueError):
                    years = 1
                if years < 1:
                    years = 1
                    
                if period == "Monthly":
                    return [f"Month {i}" for i in range(1, 12 * years + 1)]
                if period == "Quarterly":
                    labels = []
                    for y in range(1, years + 1):
                        for q in ["Q1", "Q2", "Q3", "Q4"]:
                            labels.append(f"{q} Year {y}")
                    return labels
                if period == "Half Yearly":
                    return [f"H1 Year {y}" for y in range(1, years + 1)] + \
                        [f"H2 Year {y}" for y in range(1, years + 1)]
                return [f"Year {y}" for y in range(1, years + 1)]
            
            tel_installment_labels = generate_tel_labels(tel_period, telecom_years)
            st.session_state["main_telecom_installs_per_year"] = tel_installs_per_year
            st.session_state["main_telecom_total_installs"] = tel_total_installs
            st.session_state["main_telecom_per_install_amount"] = float(tel_per_install_amount)
            st.session_state["main_telecom_installment_labels"] = tel_installment_labels   

        # Others
        elif has_others:
            st.markdown("##### Custom Milestones")
            if "others_custom_count" not in st.session_state:
                st.session_state.others_custom_count = 1
            MAX_CUSTOM = 10
            col1, col2 = st.columns(2)
            with col1:
                st.session_state.others_custom_count = int(st.number_input(
                "Number of Custom Milestones",
                min_value=1, max_value=MAX_CUSTOM, step=1,
                value=st.session_state.others_custom_count,
                key="main_others_custom_count"
                ))

            total_custom_percentage = 0.0

            for i in range(1, st.session_state.others_custom_count + 1):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    key_percentage = f"main_others_custompercentage_{i}"
                    percentage = st.number_input(
                        f"Custom Milestone {i} (%)",
                        min_value=0.0, max_value=100.0, step=1.0, format="%.2f",
                        key=key_percentage,
                        value=st.session_state.get(key_percentage, 0.0),
                    )
                    amount = (admissible or 0.0) * (percentage / 100.0)
                    st.caption(f"Amount: {format_indian_currency(amount)}")

                with col2:
                    key_remark = f"main_others_customremark_{i}"
                    remark = st.text_input(f"Remark {i}", key=key_remark, value=st.session_state.get(key_remark, ""))              

                total_custom_percentage += percentage

            # Validation 
            st.markdown(f"**Total Custom Percentage:** {total_custom_percentage:.2f}%")
            if abs(total_custom_percentage - 100.0) > 0.1:
                st.warning("Total Custom Percentage should be 100%. Please adjust.")

    else:
        st.info("**Process Tracking will appear here once you select a contract.**")
    

    # Milestone Invoiced submission details 
    if actual_category:
        st.markdown("---")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            submission_date = st.date_input("Date of Invoice SUBMISSION", value=date.today(), format="DD/MM/YYYY", key="main_submission_date")
        
        with col2:
            receive_date = st.date_input("Date of Invoice RECEIVED at TMD", value=date.today(), format="DD/MM/YYYY", key="main_receive_date")
        
        with col3:       
            artifact_date = st.date_input("Complete ARTIFACTS Receiving Date", value=date.today(), format="DD/MM/YYYY", key="main_artifact_date")        
        
        with col4:
            # milestone selection dropdown
            if admissible > 0:
                milestone_options = []
                milestone_amounts = {}

                def add_opt(label: str, amount: float):
                    milestone_options.append(label)
                    milestone_amounts[label] = float(amount or 0.0)

                if has_warranty:
                    add_opt(f"Delivery ({delivery_percentage:.2f}%)", delivery_amount)
                    add_opt(f"Submission for UAT ({uat_submission_percentage:.2f}%)", uat_submission_amount)
                    add_opt(f"UAT Completion ({uat_percentage:.2f}%)", uat_amount)
                    

                    warranty_milestones = generate_warranty_milestones(
                        warranty_period, 
                        warranty_duration, 
                        warranty_percentage,
                        warranty_amount
                    )
                    
                    for milestone_label, milestone_amount in warranty_milestones:
                        add_opt(milestone_label, milestone_amount)

                elif has_amc:                    
                    amc_period = st.session_state.get("amc_period", "Quarterly")
                    amc_duration = st.session_state.get("amc_duration", 12)
                    amc_percentage = st.session_state.get("amc_percentage", 100.0)
                    total_amc_amount = (admissible * amc_percentage / 100) if admissible > 0 else 0

                    amc_milestones = generate_amc_milestones(
                        amc_period,
                        amc_duration,
                        amc_percentage,
                        total_amc_amount,                              
                    )
    
                    for milestone_label, milestone_amount in amc_milestones:
                        add_opt(milestone_label, milestone_amount)

                elif has_amc_warranty:
                    add_opt(f"Delivery ({delivery_percentage:.2f}%)", delivery_amount)
                    add_opt(f"Power ON UAT Submission ({uat_submission_percentage:.2f}%)", uat_submission_amount)
                    add_opt(f"UAT Completion ({uat_percentage:.2f}%)", uat_amount)
    
                    warranty_milestones = generate_warranty_milestones(warranty_period, warranty_duration, warranty_percentage, warranty_amount)
                    for milestone_label, milestone_amount in warranty_milestones:
                        add_opt(milestone_label, milestone_amount)

                    amc_period = st.session_state.get("amc_period", "Quarterly")
                    amc_duration = st.session_state.get("amc_duration", 12)
                    amc_percentage = st.session_state.get("amc_percentage", 100.0)
    
                    amc_milestones = generate_amc_milestones(amc_period, amc_duration, amc_percentage, amc_amount)
                    for milestone_label, milestone_amount in amc_milestones:
                        add_opt(milestone_label, milestone_amount)

    
                elif has_software:
                    if software_years == 1:
                        add_opt(f"Downpayment ({total_percentage:.2f}%)", (delivery_amount + software_support_amount))
                    else:
                        first_percentage = (delivery_percentage + yearly_support_percentage)
                        first_amount = (delivery_amount + yearly_support_amount)
                                                
                        add_opt(f"Delivery + Support Year 1 ({first_percentage:.2f}%)", first_amount)
                        for year in range(2, int(software_years) + 1):
                            add_opt(f"Support Year {year} ({yearly_support_percentage:.2f}%)", yearly_support_amount)

                elif has_solution:
                    def generate_solution_milestones(sol_rows):
                        milestones = []
            
                        for row in sol_rows:
                            try:
                                idx = row.get("idx", 1)
                                percentage = float(row.get("percentage", 0.0))
                                amount = float(row.get("amount", 0.0))
                                period = row.get("period", "Annually")
                                duration = int(row.get("duration", 12))
                                start_date = row.get("start_date")
                                period_to_n = {"Monthly": 12, "Quarterly": 4, "Half Yearly": 2, "Annually": 1}
                                periods_per_year = period_to_n.get(period, 1)
                                total_years = duration / 12
                                total_periods = int(periods_per_year * total_years)
                            
                                if total_periods <= 1:
                                    start_txt = start_date.strftime("%d-%m-%Y") if start_date else ""
                                    lbl = f"Support {idx} ({percentage:.2f}%) — {period}"
                                    if start_txt:
                                        lbl += f" (Start: {start_txt})"
                                    milestones.append((lbl, amount))
                                else:
                                    amount_per_period = amount / total_periods
                                    percentage_per_period = percentage / total_periods
                        
                                    if period == "Monthly":
                                        for month in range(1, total_periods + 1):
                                            year = ((month - 1) // 12) + 1
                                            month_in_year = ((month - 1) % 12) + 1
                                            lbl = f"Support {idx} Month {month} (Year {year}, M{month_in_year}) ({percentage_per_period:.2f}%)"
                                            milestones.append((lbl, amount_per_period))
                        
                                    elif period == "Quarterly":
                                        for quarter in range(1, total_periods + 1):
                                            year = ((quarter - 1) // 4) + 1
                                            q_in_year = ((quarter - 1) % 4) + 1
                                            lbl = f"Support {idx} Q{q_in_year} Year {year} ({percentage_per_period:.2f}%)"
                                            milestones.append((lbl, amount_per_period))
                        
                                    elif period == "Half Yearly":
                                        for half in range(1, total_periods + 1):
                                            half_index = half - 1 
                                            year = (half_index // 2) + 1 
                                            h_in_year = (half_index % 2) + 1
                                            lbl = f"Support {idx} H{h_in_year} Year {year} ({percentage_per_period:.2f}%)"
                                            milestones.append((lbl, amount_per_period))
                        
                                    else:  # Annually
                                        for year in range(1, total_periods + 1):
                                            lbl = f"Support {idx} Year {year} ({percentage_per_period:.2f}%)"
                                            milestones.append((lbl, amount_per_period))

                            except (TypeError, ValueError, KeyError):
                                lbl = f"Support {row.get('idx', 1)} ({row.get('percentage', 0.0):.2f}%)"
                                milestones.append((lbl, row.get("amount", 0.0)))     

                        return milestones
                    try:
                        rows = st.session_state.get("sol_support_rows", [])
            
                        solution_milestones = generate_solution_milestones(rows)
                        for milestone_label, milestone_amount in solution_milestones:
                            add_opt(milestone_label, milestone_amount)
                
                    except Exception:
                        rows = st.session_state.get("sol_support_rows", [])
                        for r in rows:
                            start_txt = r["start_date"].strftime("%d-%m-%Y") if r.get("start_date") else ""
                            lbl = f"Support {r['idx']} ({r['percentage']:.2f}%) — {r['period']}"
                            if start_txt:
                                lbl += f" (Start: {start_txt})"
                            add_opt(lbl, r["amount"])                    

                elif has_staffcost:
                    labels = st.session_state.get("main_staff_installment_labels", [])
                    per_install = float(st.session_state.get("main_staff_amount_per_installment", 0.0))
                    for lbl in labels:
                        add_opt(lbl, per_install)

                elif has_telecom:
                    labels = st.session_state.get("main_telecom_installment_labels", [])
                    per_install = float(st.session_state.get("main_telecom_per_install_amount", 0.0))
                    for lbl in labels:
                        add_opt(lbl, per_install)

                elif has_others:
                    others_custom_count = st.session_state.get("others_custom_count", 1)
                    for i in range(1, others_custom_count + 1):
                        perc_key = f"main_others_custompercentage_{i}"
                        percentage = float(st.session_state.get(perc_key, 0.0))
                        remark = st.session_state.get(f"main_others_customremark_{i}", "")
                        lbl = f"Custom Milestone {i}: {percentage:.2f}%"
                        if remark.strip():
                            lbl += f" ({remark.strip()})"
                        amt = (admissible or 0.0) * (percentage / 100.0)
                        add_opt(lbl, amt)
                

                claimed_milestones = st.multiselect(
                    "Claimed Milestones",
                    options=milestone_options,
                    key="selected_milestones",
                    help="Select one or more milestones for this release order"
                )

                selected_labels = claimed_milestones or []
                plan_amount = float(sum(milestone_amounts.get(lbl, 0.0) for lbl in selected_labels))

                if not selected_labels:
                    milestone_type = ""
                elif len(selected_labels) == 1:
                    milestone_type = selected_labels[0]
                else:
                    milestone_type = f"{len(selected_labels)} Milestones"
                
            else:
                milestone_type = ""
                planned_amount = 0.0


        col1, col2, col3, col4 = st.columns(4)
        with col1: 
            if has_telecom:
                claimed_amount = st.number_input(
                    "Claimed Value (₹)",
                    step=1.0000, 
                    format="%.4f",
                    key="main_claimed_telecom"
                )
                if claimed_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(claimed_amount * (1 + tax/100))}**")

            else:
                planned_amount = st.number_input("PQP/ Planned Claim (₹)", step=1.00, format="%.4f", key="planned_claim")
                if planned_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(planned_amount * (1 + tax/100))}**")
        
        with col2:            
            if has_telecom:
                liquidity_percentage = st.number_input(
                "Liquidity Damage (%)", 
                min_value=0.0,
                max_value=100.0,
                step=0.0000000001, 
                format="%.10f",
                key="main_liquidity_pct_telecom"
            )
                
            else:
                claimed_amount = st.number_input(
                    "Claimed Value (₹)",
                    step=1.0000, 
                    format="%.4f",
                    key="main_claimed"
                )
                if claimed_amount > planned_amount:
                    st.caption(f"⚠️ Exceeds **PQP {format_indian_currency(planned_amount)}**")
                elif claimed_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(claimed_amount * (1 + tax/100))}**")
        
        with col3:
            if has_telecom:
                if liquidity_percentage > 0:
                    liquidity_amount = st.number_input(
                    "LD Amount (₹)",
                    format="%.12f",  
                    key="main_liquidity_amount_telecom"
                    )
                    st.caption(f"With GST: **{format_indian_currency(liquidity_amount * (1 + tax/100))}**")

            else:
                liquidity_percentage = st.number_input(
                    "Liquidity Damage (%)", 
                    min_value=0.0, max_value=100.0,
                    step=0.0000000001, format="%.10f",
                    key="main_liquidity_pct"
                )
                cap1, cap2 = st.columns([1, 1], vertical_alignment="center")
                with cap1:
                    apply_on_pqp = st.checkbox("PQP", key="ld_apply_pqp", help="Apply LD on PQP amount.")
                with cap2:
                    apply_on_claimed = st.checkbox("Claim", key="ld_apply_claimed", help="Apply LD on Claimed amount.")

                prev_pqp = st.session_state.get("_prev_ld_apply_pqp", False)
                prev_claim = st.session_state.get("_prev_ld_apply_claimed", False)
                if apply_on_pqp and apply_on_claimed:
                    if apply_on_pqp != prev_pqp:
                        st.session_state["ld_apply_claimed"] = False
                        apply_on_claimed = False
                    else:
                        st.session_state["ld_apply_pqp"] = False
                        apply_on_pqp = False
                st.session_state["_prev_ld_apply_pqp"] = apply_on_pqp
                st.session_state["_prev_ld_apply_claimed"] = apply_on_claimed

        if not has_telecom:
            with col4:
                if liquidity_percentage > 0:
                    liquidity_amount = st.number_input(
                    "LD Amount (₹)",
                    format="%.12f",  
                    key="main_liquidity_amount"
                    )  
        
        col1, col2, col3, col4 = st.columns(4)  
        with col1:
            if has_telecom and liquidity_percentage > 0:
                payable_amount = st.number_input(
                "Payable Amount", 
                value=float(claimed_amount - liquidity_amount), 
                format="%.10f", 
                key="main_payable"
                )
                if payable_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(payable_amount * (1 + tax/100))}**")
                
            elif not has_telecom and apply_on_claimed and liquidity_percentage > 0:
                payable_claimed = claimed_amount - liquidity_amount
                payable_amount = st.number_input(
                "Payable Amount", 
                value=payable_claimed, 
                format="%.10f", 
                key="main_payable"
                )
                if payable_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                elif payable_amount > planned_amount and payable_amount < admissible:
                    st.caption(f"⚠️ Exceeds **PQP {format_indian_currency(planned_amount)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(payable_amount * (1 + tax/100))}**")

            elif not has_telecom and apply_on_pqp and liquidity_percentage > 0:
                payable_pqp = planned_amount - liquidity_amount
                payable_amount = st.number_input(
                "Payable Amount", 
                value=payable_pqp, 
                format="%.10f", 
                key="main_payable"
                )
                if payable_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                elif payable_amount > planned_amount and payable_amount < admissible:
                    st.caption(f"⚠️ Exceeds **PQP {format_indian_currency(planned_amount)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(payable_amount * (1 + tax/100))}**")
            
            else:
                payable_amount = st.number_input(
                    "Payable Amount", 
                    value=0.0, step=1.0, format="%.10f",
                    key="main_payable_default"
                )
                if payable_amount > admissible:
                    st.caption(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
                elif not has_telecom and payable_amount > planned_amount and payable_amount < admissible:
                    st.caption(f"⚠️ Exceeds **PQP {format_indian_currency(planned_amount)}**")
                else:
                    st.caption(f"With GST: **{format_indian_currency(payable_amount * (1 + tax/100))}**")

        with col2:
            ro_number = st.text_input("Release Order Number", value="", key="main_ro_number")               

        with col3:
            ro_amount = st.number_input(
                "Release Order Amount", 
                format="%.10f", 
                step=1.00,
                key="main_ro_amount"
            )
            if ro_amount > payable_amount and ro_amount < admissible:
                st.caption("⚠️ Cannot exceed Payable Amount")
            elif not has_telecom and ro_amount < admissible and ro_amount > planned_amount:
                st.caption(f"⚠️ Exceeds **PQP {format_indian_currency(planned_amount)}**")
            elif not has_telecom and ro_amount < planned_amount and ro_amount > payable_amount:
                st.caption("⚠️ Cannot exceed Payable Amount")
            elif ro_amount > admissible:
                st.error(f"⚠️ Exceeds **Admissible {format_indian_currency(admissible)}**")
            else:
                st.caption(f"With GST: **{format_indian_currency(ro_amount * (1 + tax/100))}**")   
            
        with col4:
            ro_date = st.date_input("Date of RELEASE ORDER", value=None, format="DD/MM/YYYY", key="main_ro_date")
        
        rdcol1, rdcol2, rdcol3, rdcol4 = st.columns(4)
        with rdcol3:
            damage_reason = ""
            if liquidity_percentage > 0:
                damage_reason = st.text_input("**Reason** for Liquidity Damage", key="main_damage_reason")
        with rdcol4:
            days_reason = ""
            noOfDays = calculate_days(ro_date.strftime("%d/%m/%Y") if ro_date else None, receive_date.strftime("%d/%m/%Y"))
            if noOfDays is not None:
                if noOfDays > 30:
                    days_reason = st.text_input("**Reason** for Delay", key="main_days_reason")
        
        # Validation and form submission
        col1, col2 = st.columns([2.5, 1.5])
        with col1:
            invoice_uploaded_proof = st.session_state.get('invoice_uploaded_proof', None)
            invoice_no = st.session_state.get('main_invoice_no', '')
            invoice_date = st.session_state.get('main_invoice_date', None)
            invoice_location = st.session_state.get('invoice_location', '')
            contract_no = st.session_state.get('main_contract_no', '')
            work_order_no = st.session_state.get('main_workorder_no', '')
            sub_contract_no = st.session_state.get('main_subcontract_no', '')
            invoice_value = st.session_state.get('main_invoice_value', 0.0)
            item_name = st.session_state.get('main_item_name', '')
            quantity = st.session_state.get('main_quantity', 0.0)
            gst = st.session_state.get('main_gst', 0.0)
            claimed_milestones = st.session_state.get('selected_milestones', [])
    
            # Conditional fields
            planned_amount = st.session_state.get('planned_claim', 0.0) if not has_telecom else 0.0
            ro_amount = st.session_state.get('main_ro_amount', 0.0)
            liquidity_percentage = st.session_state.get('main_liquidity_pct', 0.0)
            liquidity_amount = st.session_state.get('main_liquidity_amount', 0.0)
            damage_reason = st.session_state.get('main_damage_reason', '') if liquidity_percentage > 0 else ''
            days_reason = st.session_state.get('main_days_reason', '') if noOfDays and noOfDays > 30 else ''
    
            basic_validation = bool(
                invoice_uploaded_proof and invoice_no and invoice_date and invoice_location and
                contract_no and work_order_no and sub_contract_no and
                invoice_value > 0 and admissible_amount > 0 and
                item_name and quantity > 0 and gst >= 0 and claimed_milestones
            )    
            telecom_validation = True
            if not has_telecom:
                telecom_validation = bool(planned_amount > 0)
            
            # Payment amount validation
            payment_validation = bool(claimed_amount > 0 and payable_amount > 0)
    
            ld_validation = True
            if liquidity_percentage > 0:
                ld_validation = bool(liquidity_amount > 0)

            delay_validation = True
            if noOfDays and noOfDays > 30:
                delay_validation = bool(days_reason)
                
            amount_validation = True
            amount_errors = []
        
            if payable_amount > admissible:
                amount_validation = False
                amount_errors.append(f"Payable Amount ({format_indian_currency(payable_amount)}) exceeds Admissible Amount ({format_indian_currency(admissible)})")
    
            if ro_amount > admissible:
                amount_validation = False
                amount_errors.append(f"Release Order Amount ({format_indian_currency(ro_amount)}) exceeds Admissible Amount ({format_indian_currency(admissible)})")
    
            duplicate_validation = True
            if invoice_no:
                existing_invoices = [inv['Invoice Number'] for inv in st.session_state.get("invoices", [])]
                duplicate_validation = invoice_no not in existing_invoices
    
            form_ready = bool(
                basic_validation and telecom_validation and payment_validation and ld_validation and
                delay_validation and amount_validation and duplicate_validation)
    

            if not invoice_uploaded_proof:
                st.error("⚠️ **Upload Proof of Invoice** is required")
            elif not invoice_no:
                st.error("⚠️ **Invoice Number** is required")
            elif not duplicate_validation:
                st.error("⚠️ **Invoice Number already exists** - please use a unique number")
            elif not invoice_date:
                st.error("⚠️ **Date of Invoice** is required")
            elif not contract_no:
                st.error("⚠️ **Contract Number** is required")
            elif not work_order_no:
                st.error("⚠️ **Work-Order Number** is required")
            elif not sub_contract_no:
                st.error("⚠️ **Sub-Contract Number** is required")
            elif invoice_value <= 0:
                st.error("⚠️ **Invoice Value** must be greater than 0")
            elif not item_name:
                st.error("⚠️ **Item Name** is required")
            elif quantity <= 0:
                st.error("⚠️ **Quantity** must be greater than 0")
            elif gst < 0:
                st.error("⚠️ **GST** cannot be negative")
            elif not claimed_milestones:
                st.error("⚠️ **Claimed Milestone** selection is required")
            elif not has_telecom and planned_amount <= 0:
                st.error("⚠️ **PQP/Planned Claim** is required for non-telecom categories")
            elif claimed_amount <= 0:
                st.error("⚠️ **Claimed Value** must be greater than 0")
            elif liquidity_percentage > 0 and liquidity_amount <= 0:
                st.error("⚠️ **LD Amount** is required when Liquidity Damage % > 0")
            elif noOfDays and noOfDays > 30 and not days_reason:
                st.error("⚠️ **Reason for Delay** is required when delay > 30 days")
            elif not amount_validation:
                for error in amount_errors:
                    st.error(f"⚠️ **Critical:** {error}")
          
            submitted = st.button(
                "Create Invoice", 
                type="primary", 
                use_container_width=True, 
                disabled=not form_ready
            )
            
        with col2:
            clear_all = st.button("Clear All", use_container_width=True)

        if submitted and form_ready:
            def create_solution_fields():
                fields = {}
                sol_rows = st.session_state.get('sol_support_rows', [])
                
                for i, row in enumerate(sol_rows, 1):
                    fields[f"({i}) Sol Support %"] = row.get('percentage', 0.0)
                    fields[f"({i}) Sol Support Amount"] = row.get('amount', 0.0)
                    fields[f"({i}) Sol Support Start Date"] = row.get('start_date', '').strftime("%d/%m/%Y") if row.get('start_date') else ''
                    fields[f"Sol Support Period"] = row.get('period', '')
                    fields[f"Sol Support Duration (Months)"] = row.get('duration', 0)
                    fields[f"Support Duration (Years)"] = row.get('duration', 0) / 12 if row.get('duration', 0) > 0 else 0.0
                return fields

            def create_custom_milestone_fields():
                fields = {}
                custom_count = st.session_state.get('others_custom_count', 0)
                for i in range(1, custom_count + 1):
                    percentage = st.session_state.get(f'main_others_custompercentage_{i}', 0.0)
                    remark = st.session_state.get(f'main_others_customremark_{i}', '')
                    fields[f"Custom Milestone ({i}) %"] = percentage
                    fields[f"Custom Milestone ({i}) Amount"] = (admissible_amount * percentage / 100) if percentage > 0 else 0.0
                    fields[f"Custom Milestone Remark ({i})"] = remark
                return fields

            def get_ld_application_type():
                if has_telecom:
                    return "Claimed"
                elif st.session_state.get('ld_apply_pqp', False):
                    return "PQP"
                
                elif st.session_state.get('ld_apply_claimed', False):
                    return "Claimed"
                else:
                    return ""

            milestone_data = {
                "Delivery_Percentage": delivery_percentage if 'delivery_percentage' in locals() else 0.0,
                "Delivery_Amount": delivery_amount if 'delivery_amount' in locals() else 0.0,
                "UAT_Submission_Percentage": uat_submission_percentage if 'uat_submission_percentage' in locals() else 0.0,
                "UAT_Submission_Amount": uat_submission_amount if 'uat_submission_amount' in locals() else 0.0,
                "UAT_Percentage": uat_percentage if 'uat_percentage' in locals() else 0.0,
                "UAT_Amount": uat_amount if 'uat_amount' in locals() else 0.0,
                "Warranty_Percentage": warranty_percentage if 'warranty_percentage' in locals() else 0.0,
                "Warranty_Amount": warranty_amount if 'warranty_amount' in locals() else 0.0,
                "Total_Milestone_Percentage": total_milestone_percentage if 'total_milestone_percentage' in locals() else (total_percentage if 'total_percentage' in locals() else 0.0),
                "Selected_Milestone_Type": milestone_type if 'milestone_type' in locals() else "",
                "Selected_Milestones_List": selected_labels if 'selected_labels' in locals() else st.session_state.get('selected_milestones', []),
                "Planned_Claim": planned_amount,
                "Current_Milestone_Claim": claimed_amount,
                "Release_Order_Milestone": milestone_type if (ro_date and 'milestone_type' in locals()) else None
            }

            new_invoice = {
                # Basic Invoice Information
                "Upload_Proof": invoice_uploaded_proof.name if invoice_uploaded_proof else None,
                "Invoice Number": invoice_no,
                "Date of Invoice": invoice_date.strftime("%d/%m/%Y"),
                "Invoice Location": invoice_location,
                
                # Contract Information
                "Contract Number": contract_no,
                "Vendor": actual_vendor,
                "Contract Date": selected_contract.get('Contract Date', '') if selected_contract else '',
        
                # Work Order Information  
                "Work-Order Number": work_order_no,
                "Admissible Amount": admissible_amount,
                "Sub-Contract Number": sub_contract_no,
                "Total Contract Value": actual_contract_value,
                "Total Contract Value (With GST)": actual_contract_value_gst,
        
                # Invoice Details
                "Invoice Value": invoice_value,
                "Invoice GST": tax,
        
                # Item Information
                "Item Name": item_name,
                "Category": actual_category,
                "Item Location": derived_item_location,
                "Quantity": quantity,
                "Item Value": derived_unit_value * quantity,
                "Value per Item": derived_unit_value,
        
                # Warranty Category Fields
                "Delivery (%)": st.session_state.get('delivery_percentage', 0.0) if (has_warranty or has_amc_warranty) else 0.0,
                "Delivery Amount": (admissible_amount * st.session_state.get('delivery_percentage', 0.0) / 100) if (has_warranty or has_amc_warranty) else 0.0,
                "Total Milestone %": st.session_state.get('total_milestone_percentage', 0.0) if (has_warranty or has_amc_warranty) else 0.0,
                "Power ON / UAT Submission (%)": st.session_state.get('uat_submission_percentage', 0.0) if (has_warranty or has_amc_warranty) else 0.0,
                "Power On Amount": (admissible_amount * st.session_state.get('uat_submission_percentage', 0.0) / 100) if (has_warranty or has_amc_warranty) else 0.0,
                "UAT Completion (%)": st.session_state.get('uat_percentage', 0.0) if (has_warranty or has_amc_warranty) else 0.0,
                "Completion Amount": (admissible_amount * st.session_state.get('uat_percentage', 0.0) / 100) if (has_warranty or has_amc_warranty) else 0.0,
                "Warranty (%)": st.session_state.get('warranty_percentage', 0.0) if (has_warranty or has_amc_warranty) else 0.0,
                "Warranty Amount": (admissible_amount * st.session_state.get('warranty_percentage', 0.0) / 100) if (has_warranty or has_amc_warranty) else 0.0,
                "Warranty Duration (Months)": st.session_state.get('warranty_duration', 0) if (has_warranty or has_amc_warranty) else 0,
                "Warranty Duration (Years)": (st.session_state.get('warranty_duration', 0) / 12) if (has_warranty or has_amc_warranty) else 0.0,
                "Warranty Claiming Period": st.session_state.get('warranty_period', '') if (has_warranty or has_amc_warranty) else '',
        
        # AMC Category Fields (for has_amc OR has_amc_warranty)
        "AMC (%)": st.session_state.get('amc_percentage', 0.0) if (has_amc or has_amc_warranty) else 0.0,
        "AMC Amount": (admissible_amount * st.session_state.get('amc_percentage', 0.0) / 100) if (has_amc or has_amc_warranty) else 0.0,
        "AMC Duration (Months)": st.session_state.get('amc_duration', 0) if (has_amc or has_amc_warranty) else 0,
        "AMC Duration (Years)": (st.session_state.get('amc_duration', 0) / 12) if (has_amc or has_amc_warranty) else 0.0,
        "AMC Claiming Period": st.session_state.get('amc_period', '') if (has_amc or has_amc_warranty) else '',
        "AMC Start Date": st.session_state.get('amc_start_date', '').strftime("%d/%m/%Y") if ((has_amc or has_amc_warranty) and st.session_state.get('amc_start_date')) else '',
        "Select Starting": st.session_state.get('amc_starting_label', '') if (has_amc or has_amc_warranty) else '',
        
        # Staff Cost Category Fields
        "Staff Duration (Months)": st.session_state.get('main_staff_duration', 0) if has_staffcost else 0,
        "Staff Duration (Years)": (st.session_state.get('main_staff_duration', 0) / 12) if has_staffcost else 0.0,
        "Staff Date": st.session_state.get('main_staff_start_date', '').strftime("%d/%m/%Y") if (has_staffcost and st.session_state.get('main_staff_start_date')) else '',
        "Staff Period": st.session_state.get('main_staff_period', '') if has_staffcost else '',
        
        # Software Category Fields  
        "Delivery (%) - Software": st.session_state.get('main_delivery_percentage', 0.0) if has_software else 0.0,
        "Delivery Amount - Software": (admissible_amount * st.session_state.get('main_delivery_percentage', 0.0) / 100) if has_software else 0.0,
        "Software Duration (Months)": st.session_state.get('main_software_duration', 0) if has_software else 0,
        "Software Duration (Years)": (st.session_state.get('main_software_duration', 0) / 12) if has_software else 0.0,
        "Software support Percentage (%)": st.session_state.get('main_software_support_percentage', 0.0) if has_software else 0.0,
        "Software support Amount": (admissible_amount * st.session_state.get('main_software_support_percentage', 0.0) / 100) if has_software else 0.0,
        
        # Solution Category Fields
        "Number of Milestones": st.session_state.get('sol_custom_count', 0) if has_solution else 0,
        **(create_solution_fields() if has_solution else {}),
        
        # Telecom Category Fields
        "Telecom Duration (Months)": st.session_state.get('main_telecom_duration', 0) if has_telecom else 0,
        "Telecom Duration (Years)": (st.session_state.get('main_telecom_duration', 0) / 12) if has_telecom else 0.0,
        "Billing Start Date": st.session_state.get('main_telecom_billing_start', '').strftime("%d/%m/%Y") if (has_telecom and st.session_state.get('main_telecom_billing_start')) else '',
        "Billing Period": st.session_state.get('main_telecom_billing_period', '') if has_telecom else '',
        
        # Others/Custom Milestones
        "Number of Custom Milestones": st.session_state.get('others_custom_count', 0) if has_others else 0,
        **(create_custom_milestone_fields() if has_others else {}),
        
        # Process Tracking Dates
        "Date of Invoice SUBMISSION": submission_date.strftime("%d/%m/%Y"),
        "Date of Invoice RECEIVED at TMD": receive_date.strftime("%d/%m/%Y"),
        "Complete ARTIFACTS Receiving Date": artifact_date.strftime("%d/%m/%Y"),
        
        # Claimed Milestones
        "Claimed Milestones": st.session_state.get('selected_milestones', []),
        
        # Financial Information - PQP
        "PQP/ Planned Claim": planned_amount,
        "PQP (With GST)": planned_amount * (1 + tax/100),
        
        # Financial Information - Claimed
        "Claimed Value": claimed_amount,
        "Claimed Value (With GST)": claimed_amount * (1 + tax/100),
        
        # Liquidity Damage Information
        "Liquidity Damage (%)": liquidity_percentage,
        "LD Amount": liquidity_amount,
        "LD Applied on": get_ld_application_type(),
        
        # Payable Information
        "Payable Amount": payable_amount,
        "Payable (With GST)": payable_amount * (1 + tax/100),
        
        # Release Order Information
        "Release Order Number": ro_number,
        "Release Order Amount": ro_amount,
        "RO Amount (With GST)": ro_amount * (1 + tax/100),
        "Date of RELEASE ORDER": ro_date.strftime("%d/%m/%Y") if ro_date else None,
        
        # Reason Fields
        "Reason for Liquidity Damage": damage_reason if liquidity_percentage > 0 else '',
        "Reason for Delay": days_reason if (noOfDays and noOfDays > 30) else '',
        
        # Calculated Fields (the 3 missing ones we identified)
        "Days_Between_RO_Receive": noOfDays,
        "Payment_Status": "Paid" if (ro_date and ro_amount > 0) else "Pending",
        
        # Legacy fields from your existing structure
        "Location": actual_location,
        "GST (%)": tax,
        "LD (%)": liquidity_percentage,
        "Liquidity Damages": liquidity_amount,
        "Payable Amount": payable_amount,
        "Days": noOfDays,
        "Days_Reason": days_reason,
        "Damage_Reason": damage_reason,
        
        # Metadata
        "Created": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "Last Modified": datetime.now().strftime("%d/%m/%Y %H:%M"),
            }
            if "invoices" not in st.session_state:
                st.session_state["invoices"] = []
    
            st.session_state["invoices"].append(new_invoice)
            st.session_state["last_updated"] = datetime.now()
    
            # Success message with AMC Warranty handling
            success_msg = f"✅ {actual_category} invoice '{invoice_no}' created successfully!"
            success_msg += f"\n🔗 **Linked to Contract:** {work_order_no}--{sub_contract_no}"
            success_msg += f"\n🎯 **Milestone Tracking:** {milestone_data.get('Total_Milestone_Percentage', 0.0):.1f}% milestone structure"
    
            if ro_date and milestone_data.get('Selected_Milestone_Type'):
                success_msg += f"\n💰 **Release Order:** {ro_number} issued for {milestone_data.get('Selected_Milestone_Type')} milestone"
    
            st.success(success_msg)
            st.success(f"📊 **Summary:** Invoice Value: {format_indian_currency(invoice_value)} | Eligible: {format_indian_currency(admissible_amount)} | Payable: {format_indian_currency(payable_amount)}")
            st.success(f"📋 **Data Captured:** {len(new_invoice)} comprehensive fields including **Hardware AMC** category support!")
            st.rerun()
            
        elif clear_all:
            keys_to_clear = [
                'main_invoice_no', 'main_contract_no', 'main_item_name', 'main_quantity',
                'main_invoice_value', 'main_tax', 'main_invoice_date', 'main_submission_date',
                'main_receive_date', 'main_ro_date', 'main_claimed', 'main_claimed_telecom',
                'main_liquidity_pct', 'main_liquidity_pct_telecom', 'main_liquidity_amount',
                'main_liquidity_amount_telecom', 'main_damage_reason', 'duration_years', 
                'starting_quarter_year', 'delivery_percentage', 'uat_submission_percentage', 
                'uat_percentage', 'warranty_percentage', 'warranty_years', 'warranty_duration',
                'warranty_period', 'amc_percentage', 'amc_duration', 'amc_period', 
                'amc_start_date', 'amc_starting_label', 'main_ro_number', 'planned_claim', 
                'selected_milestones', 'invoice_uploaded_proof', 'invoice_location',
                'main_workorder_no', 'main_subcontract_no', 'main_admissible_amount',
                'main_artifact_date', 'main_payable', 'main_payable_default', 'main_payable',
                'main_ro_amount', 'main_days_reason', 'ld_apply_pqp', 'ld_apply_claimed',
                '_prev_ld_apply_pqp', '_prev_ld_apply_claimed',
        
                'main_delivery_percentage', 'main_software_duration', 'main_software_support_percentage',
        
                'sol_custom_count', 'sol_support_rows',
        
                'main_staff_duration', 'main_staff_period', 'main_staff_start_date',
        
                'main_telecom_duration', 'main_telecom_billing_period', 'main_telecom_billing_start',
        
                'others_custom_count'
            ]
            if st.session_state.get('others_custom_count', 0) > 0:
                for i in range(1, st.session_state.get('others_custom_count', 0) + 1):
                    keys_to_clear.extend([
                        f'main_others_custompercentage_{i}',
                        f'main_others_customremark_{i}'
                    ])   
                for key in keys_to_clear:
                    if key in st.session_state:
                        del st.session_state[key]    
                        
                st.success("🗑️ All fields cleared! Starting fresh.")
                st.rerun()