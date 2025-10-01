
import streamlit as st
import pandas as pd
import ast
from datetime import datetime, date, timedelta
from utils import (format_indian_currency, add_financial_year_columns, calculate_days, clear_all_inputs, contract_exists_full, generate_amc_milestones, generate_warranty_milestones)
from components import apply_css_styling, style_alternate_rows

# --------- MANAGEMENT ---------
def tab3_manage():
    st.markdown("#### Manage Work Orders & Invoices")
    
    # Radio button selection
    manage_type = st.radio(
        "",
        options=["📋 Work Orders", "🧾 Invoices"],
        horizontal=True,
        key="manage_type_selection"
    )
    
    if manage_type == "📋 Work Orders":
        st.markdown("### Work Orders Management")
        
        if not st.session_state.get('work_orders'):
            st.info("No work orders available to manage. Create work orders first.")
        else:
            st.markdown("#### Select Work Order to Manage")
            
            all_contracts = [wo.get("Contract Number", "") for wo in st.session_state["work_orders"] if wo.get("Contract Number", "")]
            contract_numbers = list(dict.fromkeys(all_contracts)) 
            contract_numbers.sort()
            
            # Row 1: Three separate dropdowns
            col1, col2, col3, col4 = st.columns([2, 2, 2, 1.5])
            
            with col1:
                selected_contract = st.selectbox(
                    "Contract Number",
                    options=[""]+contract_numbers,
                    key="manage_contract_select",
                    placeholder="Select Contract Number"
                )

            if selected_contract:
                filtered_wos_by_contract = [wo for wo in st.session_state['work_orders'] if wo.get('Contract Number') == selected_contract]
                workorder_numbers = list(set([wo.get('Work-Order Number', '') for wo in filtered_wos_by_contract if wo.get('Work-Order Number', '')]))
                workorder_numbers.sort()
            else:
                workorder_numbers = []
            
            with col2:
                selected_workorder = st.selectbox(
                    "Work-Order Number",
                    options=[""] + workorder_numbers,
                    key="manage_workorder_select",
                    placeholder="Select Work-Order Number",
                    disabled=not selected_contract
                )
            
            if selected_contract and selected_workorder:
                filtered_wos_by_wo = [wo for wo in filtered_wos_by_contract if wo.get('Work-Order Number') == selected_workorder]
                subcontract_numbers = list(set([wo.get('Sub-Contract Number', '') for wo in filtered_wos_by_wo if wo.get('Sub-Contract Number', '')]))
                subcontract_numbers.sort()
            else:
                subcontract_numbers = []
            
            with col3:
                selected_subcontract = st.selectbox(
                    "Sub-Contract Number",
                    options=[""] + subcontract_numbers,
                    key="manage_subcontract_select",
                    placeholder="Select Sub-Contract Number",
                    disabled=not (selected_contract and selected_workorder)
                )
            
            with col4:
                action = st.selectbox(
                    "Actions",
                    options=["View", "Edit Details", "Add Item", "Delete Item", "Delete Work-Order"],
                    key="wo_action",
                    disabled=not (selected_contract and selected_workorder and selected_subcontract)
                )
            
            selected_wo = None
            selected_wo_index = None
            
            if selected_contract and selected_workorder and selected_subcontract:
                for i, wo in enumerate(st.session_state['work_orders']):
                    wo_contract = str(wo.get("Contract Number", "")).strip()
                    wo_workorder = str(wo.get("Work-Order Number", "")).strip() 
                    wo_subcontract = str(wo.get("Sub-Contract Number", "")).strip()
        
                    selected_contract_str = str(selected_contract).strip()
                    selected_workorder_str = str(selected_workorder).strip()
                    selected_subcontract_str = str(selected_subcontract).strip()

                    if (wo_contract == selected_contract_str and 
                        wo_workorder == selected_workorder_str and 
                        wo_subcontract == selected_subcontract_str):
                        selected_wo = wo
                        selected_wo_index = i
                        break
                
                if not selected_wo:
                        st.error("NOT FOUND. NO SUCH ENTRY EXISTS.")
                else:
                    if action == "View":
                        st.markdown("---")
                        st.markdown("#### Work Order Details")
                        
                        # Display all required information as specified
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.text_input("Contract Number", value=selected_wo.get('Contract Number', ''), disabled=True, key="view_contract_num")
                            st.text_input("Vendor", value=selected_wo.get('Vendor', ''), disabled=True, key="view_vendor")
                            st.text_input("Location", value=selected_wo.get('Location', ''), disabled=True, key="view_location")
                            st.number_input("Contract Value ₹ (Basic)", value=selected_wo.get('Contract Value', 0.0), disabled=True, key="view_contract_val")
                        
                        with col2:
                            st.number_input("GST (%)", value=selected_wo.get('GST (%)', 0.0), disabled=True, key="view_gst")
                            total_contract_gst = selected_wo.get('Total Contract Value (with GST)', 0.0)
                            st.number_input("Total Contract Value (with GST) ₹", value=total_contract_gst, disabled=True, key="view_total_contract")
                            st.text_input("Contract Date", value=selected_wo.get('Contract Date', ''), disabled=True, key="view_contract_date")
                            st.text_input("Work-Order Number", value=selected_wo.get('Work-Order Number', ''), disabled=True, key="view_wo_num")
                        
                        with col3:
                            st.number_input("% Work-Order", value=selected_wo.get('% Work-Order', 0.0), disabled=True, key="view_wo_pct")
                            st.number_input("Work-Order Value ₹ (Basic)", value=selected_wo.get('Work-Order Value (Basic)', 0.0), disabled=True, key="view_wo_basic")
                            st.number_input("Work-Order Value (with GST) ₹", value=selected_wo.get('Work-Order Value (with GST)', 0.0), disabled=True, key="view_wo_gst")
                            st.text_input("Sub-Contract Number", value=selected_wo.get('Sub-Contract Number', ''), disabled=True, key="view_subcontract")
                        
                        # Items count and details
                        items_count = selected_wo.get('Item(s) Count', 0)
                        st.number_input("Item(s) Count", value=items_count, disabled=True, key="view_items_count")
                        
                        # Display all item details
                        st.markdown("#### Item Details")
                        items = selected_wo.get('Items', [])
                        if items:
                            # Create comprehensive dataframe with all item details
                            items_display_data = []
                            for item in items:
                                item_row = {
                                    "Sl. No.": item.get("Item Sl. No.", ""),
                                    "Item Name": item.get("Item Name", ""),
                                    "Item Location": item.get("Item Location", ""),
                                    "Category": item.get("Category", ""),
                                    "Qty": item.get("Qty", 0),
                                    "Value per Item ₹": format_indian_currency(item.get("Value per Item", 0)),
                                    "₹ without GST": format_indian_currency(item.get("₹ without GST", 0)),
                                    "₹ with GST": format_indian_currency(item.get("₹ with GST", 0)),
                                    "Remark": item.get("Remark", "")
                                }
                                
                                # Add category-specific details
                                category = item.get("Category", "")
                                
                                if category == "Hardware":
                                    item_row.update({
                                        "Warranty Duration (Months)": item.get("Warranty Duration (Months)", ""),
                                        "Warranty Duration (Years)": f"{item.get('Warranty Duration (Years)', 0.0):.2f}",
                                        "% Warranty": f"{item.get('% Warranty', 0.0):.2f}%",
                                        "Rate incl. Warranty": format_indian_currency(item.get("Rate incl. Warranty", 0)),
                                        "Warranty Total ₹ with GST": format_indian_currency(item.get("Warranty Total ₹ with GST", 0))
                                    })
                                
                                elif category == "AMC":
                                    item_row.update({
                                        "AMC Duration (Months)": item.get("AMC Duration (Months)", ""),
                                        "AMC Duration (Years)": f"{item.get('AMC Duration (Years)', 0.0):.2f}",
                                        "% AMC": f"{item.get('% AMC', 0.0):.2f}%",
                                        "Rate incl. AMC": format_indian_currency(item.get("Rate incl. AMC", 0)),
                                        "AMC Total ₹ with GST": format_indian_currency(item.get("AMC Total ₹ with GST", 0))
                                    })
                                
                                elif category == "Hardware (+ AMC)":
                                    item_row.update({
                                        "Warranty Duration (Months)": item.get("Warranty Duration (Months)", ""),
                                        "Warranty Duration (Years)": f"{item.get('Warranty Duration (Years)', 0.0):.2f}",
                                        "% Warranty": f"{item.get('% Warranty', 0.0):.2f}%",
                                        "Rate incl. Warranty": format_indian_currency(item.get("Rate incl. Warranty", 0)),
                                        "Warranty Total ₹ with GST": format_indian_currency(item.get("Warranty Total ₹ with GST", 0)),
                                        "AMC Duration (Months)": item.get("AMC Duration (Months)", ""),
                                        "AMC Duration (Years)": f"{item.get('AMC Duration (Years)', 0.0):.2f}",
                                        "% AMC": f"{item.get('% AMC', 0.0):.2f}%",
                                        "Rate incl. AMC": format_indian_currency(item.get("Rate incl. AMC", 0)),
                                        "AMC Total ₹ with GST": format_indian_currency(item.get("AMC Total ₹ with GST", 0))
                                    })
                                
                                elif category == "Solution and Support":
                                    item_row.update({
                                        "Support Duration (Months)": item.get("Support Duration (Months)", ""),
                                        "Support Duration (Years)": f"{item.get('Support Duration (Years)', 0.0):.2f}",
                                        "Support Period": item.get("Support Period", ""),
                                        "% Support": f"{item.get('% Support', 0.0):.2f}%",
                                        "Rate incl. Support": format_indian_currency(item.get("Rate incl. Support", 0)),
                                        "Support Total ₹ with GST": format_indian_currency(item.get("Support Total ₹ with GST", 0)),
                                        "Period Start Date": item.get("Period Start Date", "")
                                    })
                                
                                elif category == "Staff Cost":
                                    item_row.update({
                                        "Staff Duration (Months)": item.get("Staff Duration (Months)", ""),
                                        "Staff Duration (Years)": f"{item.get('Staff Duration (Years)', 0.0):.2f}",
                                        "Staff Period": item.get("Staff Period", ""),
                                        "Staff From": item.get("Staff From", ""),
                                        "Staff To": item.get("Staff To", ""),
                                        "Staff Start Date": item.get("Staff Start Date", "")
                                    })
                                
                                elif category == "Telecom":
                                    item_row.update({
                                        "Sub-Vendor Name": item.get("Sub-Vendor Name", ""),
                                        "Telecom Link/Location": item.get("Telecom Link/Location", ""),
                                        "Telecom Type": item.get("Telecom Type", ""),
                                        "Telecom Capacity": item.get("Telecom Capacity", "")
                                    })
                                
                                # Add additional remarks if present
                                if item.get("Additional Remark"):
                                    item_row["Additional Remark"] = item.get("Additional Remark", "")
                                
                                items_display_data.append(item_row)
                            
                            # Display as dataframe
                            items_df = pd.DataFrame(items_display_data)
                            items_df_fy = add_financial_year_columns(items_df)
                            st.dataframe(style_alternate_rows(items_df_fy), use_container_width=True, hide_index=True)
                        else:
                            st.info("No items found in this work order.")
                    
                    elif action == "Edit Details":
                        st.markdown("---")
                        st.markdown("#### Edit Work Order Details")
                        
                        with st.form("edit_wo_form"):
                            col1, col2, col3 = st.columns(3)
                            
                            with col1:
                                edit_vendor = st.text_input("Vendor", value=selected_wo.get('Vendor', ''))
                                edit_location = st.text_input("Location", value=selected_wo.get('Location', ''))
                            
                            with col2:
                                edit_contract_value = st.number_input(
                                    "Contract Value ₹ (Basic)", 
                                    value=float(selected_wo.get('Contract Value', 0.0)),
                                    min_value=0.0,
                                    step=1.0000,
                                    format="%.4f"
                                )
                                edit_gst = st.number_input(
                                    "GST (%)", 
                                    value=float(selected_wo.get('GST (%)', 0.0)),
                                    min_value=0.0,
                                    max_value=100.0,
                                    step=1.00,
                                    format="%.2f"
                                )
                            
                            with col3:
                                edit_wo_pct = st.number_input(
                                    "% Work-Order", 
                                    value=float(selected_wo.get('% Work-Order', 0.0)),
                                    min_value=0.0,
                                    max_value=100.0,
                                    step=1.00,
                                    format="%.2f"
                                )
                                
                                edit_wo_value = edit_contract_value * (edit_wo_pct/100)
                                st.number_input(
                                    "Work-Order Value ₹ (Basic)", 
                                    value=edit_wo_value,
                                    disabled=True,
                                    format="%.4f"
                                )
                            
                            submit_edit = st.form_submit_button("Update Work Order Details")
                            
                            if submit_edit:
                                # Update work order details
                                st.session_state['work_orders'][selected_wo_index].update({
                                    'Vendor': edit_vendor,
                                    'Location': edit_location,
                                    'Contract Value': edit_contract_value,
                                    'GST (%)': edit_gst,
                                    '% Work-Order': edit_wo_pct,
                                    'Work-Order Value (Basic)': edit_wo_value,
                                    'Work-Order Value (with GST)': edit_wo_value * (1 + edit_gst/100),
                                    'Total Contract Value (with GST)': edit_contract_value * (1 + edit_gst/100)
                                })
                                st.success("Work order details updated successfully!")
                                st.rerun()
                    
                    elif action == "Add Item":
                        st.markdown("---")
                        st.markdown("#### Add New Item to Work Order")
                        
                        # Get the next serial number
                        existing_items = selected_wo.get('Items', [])
                        next_sl_no = len(existing_items) + 1
                        
                        st.info(f"Current Item(s) Count: **{len(existing_items)}**")
                        
                            # Basic item information
                        col1, col2, col3, col4 = st.columns([0.3, 0.7, 0.65, 1])
                            
                            # Display the serial number (disabled)
                        with col1:
                            st.text_input("Sl. No.", value=str(next_sl_no), disabled=True, key="add_item_sl_no")
                            
                        with col2:
                            new_item_name = st.text_input("Item Name", key="add_item_name")
                            
                        with col3:
                            new_item_location = st.text_input("Item Location", key="add_item_location")
                            
                        with col4:
                            category_options = ["Hardware", "Hardware (+ AMC)", "AMC", "Software", "Staff Cost", "Solution and Support", "Telecom", "Others"]
                            new_category = st.selectbox("Category", category_options, key="add_item_category", placeholder="Select Category")
                            
                            # Quantity and value information
                        col1, col2, col3, col4 = st.columns([0.8, 1, 1, 0.8])
                            
                        with col1:
                            new_qty = st.number_input("Qty", min_value=1, step=1, value=1, key="add_item_qty")
                            
                        with col2:
                            if new_category == "Staff Cost":
                                new_value_per_item = st.number_input("Man per Month (₹)", min_value=0.0, step=1.0000, format="%.4f", key="add_item_value")
                            else:
                                new_value_per_item = st.number_input("Value per Item (₹)", min_value=0.0, step=1.0000, format="%.4f", key="add_item_value")
                            
                        # Calculate GST using the work order's GST rate
                        current_gst = selected_wo.get('GST (%)', 0.0)
                        item_total_without_gst = new_qty * new_value_per_item
                        item_total_with_gst = item_total_without_gst * (1 + current_gst/100)
                            
                        with col3:
                            if new_category == "Staff Cost":
                                st.number_input("Total Man per Month ₹ (with Tax)", value=item_total_with_gst, disabled=True, format="%.4f", key="add_item_total_gst")
                            else:
                                st.number_input("Item Total ₹ (with Tax)", value=item_total_with_gst, disabled=True, format="%.4f", key="add_item_total_gst")
                            
                        with col4:
                            new_remark = st.text_input("Remark", key="add_item_remark")
                            
                        # Category-specific fields
                        category_fields = {}
                            
                        if new_category == "Hardware":
                            st.markdown("##### Hardware Specific Fields")
                            hcol1, hcol2, hcol3, hcol4 = st.columns([1, 0.8, 1, 0.8])
                            with hcol1:
                                warranty_duration = st.number_input("Warranty Duration (Months)", min_value=1, value=36, step=1, key="add_warranty_dur")
                                warranty_years = warranty_duration / 12
                                st.caption(f"{warranty_years:.2f} Years")
                            with hcol2:
                                warranty_pct = st.number_input("% Warranty", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key="add_warranty_pct")
                            with hcol3:
                                rate_warranty = new_value_per_item * (1 + warranty_pct/100)
                                st.number_input("Rate incl. Warranty", value=rate_warranty, disabled=True, format="%.4f", key="add_rate_warranty")
                            with hcol4:
                                warranty_total = rate_warranty * new_qty * (1 + current_gst/100)
                                st.number_input("Total Value ₹ (with Tax)", value=warranty_total, disabled=True, format="%.4f", key="add_warranty_total")
                                
                            add_remark = st.text_input("Additional Remark", key="add_hardware_remark")
                                
                            category_fields.update({
                                    'Warranty Duration (Months)': warranty_duration,
                                    'Warranty Duration (Years)': warranty_years,
                                    '% Warranty': warranty_pct,
                                    'Rate incl. Warranty': rate_warranty,
                                    'Warranty Total ₹ with GST': warranty_total,
                                    'Additional Remark': add_remark
                            })
                            
                        elif new_category == "AMC":
                            st.markdown("##### AMC Specific Fields")
                            acol1, acol2, acol3, acol4 = st.columns([1, 0.8, 1, 0.8])
                            with acol1:
                                amc_duration = st.number_input("AMC Duration (Months)", min_value=1, value=48, step=1, key="add_amc_dur")
                                amc_years = amc_duration / 12
                                st.caption(f"{amc_years:.2f} Years")
                            with acol2:
                                amc_pct = st.number_input("% AMC", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key="add_amc_pct")
                            with acol3:
                                rate_amc = new_value_per_item * (1 + amc_pct/100)
                                st.number_input("Rate incl. AMC", value=rate_amc, disabled=True, format="%.4f", key="add_rate_amc")
                            with acol4:
                                amc_total = rate_amc * new_qty * (1 + current_gst/100)
                                st.number_input("Item Total Value ₹ (with Tax)", value=amc_total, disabled=True, format="%.4f", key="add_amc_total")
                                
                            add_remark = st.text_input("Additional Remark", key="add_amc_remark")
                                
                            category_fields.update({
                                    'AMC Duration (Months)': amc_duration,
                                    'AMC Duration (Years)': amc_years,
                                    '% AMC': amc_pct,
                                    'Rate incl. AMC': rate_amc,
                                    'AMC Total ₹ with GST': amc_total,
                                    'Additional Remark': add_remark
                            })
                            
                        elif new_category == "Hardware (+ AMC)":
                            st.markdown("##### Hardware (+ AMC) Specific Fields")

                            st.markdown("###### Warranty Information")
                            hcol1, hcol2, hcol3, hcol4 = st.columns([1, 0.8, 1, 1])
                            with hcol1:
                                warranty_duration = st.number_input("Warranty Duration (Months)", min_value=1, value=36, step=1, key="add_hw_amc_warranty_dur")
                                warranty_years = warranty_duration / 12
                                st.caption(f"{warranty_years:.2f} Years")
                            with hcol2:
                                warranty_pct = st.number_input("% Warranty", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key="add_hw_amc_warranty_pct")
                            with hcol3:
                                rate_warranty = new_value_per_item * (1 + warranty_pct/100)
                                st.number_input("Rate incl. Warranty", value=rate_warranty, disabled=True, format="%.4f", key="add_hw_amc_rate_warranty")
                            with hcol4:
                                warranty_total = rate_warranty * new_qty * (1 + current_gst/100)
                                st.number_input("Item Total Value ₹ (with Tax)", value=warranty_total, disabled=True, format="%.4f", key="add_hw_amc_warranty_total")
                                
                            # AMC
                            st.markdown("###### AMC Information")
                            acol1, acol2, acol3, acol4 = st.columns([1, 0.8, 1, 1])
                            with acol1:
                                amc_duration = st.number_input("AMC Duration (Months)", min_value=1, value=48, step=1, key="add_hw_amc_amc_dur")
                                amc_years = amc_duration / 12
                                st.caption(f"{amc_years:.2f} Years")
                            with acol2:
                                amc_pct = st.number_input("% AMC", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key="add_hw_amc_amc_pct")
                            with acol3:
                                rate_amc = new_value_per_item * (1 + amc_pct/100)
                                st.number_input("Rate incl. AMC", value=rate_amc, disabled=True, format="%.4f", key="add_hw_amc_rate_amc")
                            with acol4:
                                amc_total = rate_amc * new_qty * (1 + current_gst/100)
                                st.number_input("Total Value ₹ (with Tax)", value=amc_total, disabled=True, format="%.4f", key="add_hw_amc_amc_total")
                                
                            add_remark = st.text_input("Additional Remark", key="add_hw_amc_remark")
                                
                            category_fields.update({
                                    'Warranty Duration (Months)': warranty_duration,
                                    'Warranty Duration (Years)': warranty_years,
                                    '% Warranty': warranty_pct,
                                    'Rate incl. Warranty': rate_warranty,
                                    'Warranty Total ₹ with GST': warranty_total,
                                    'AMC Duration (Months)': amc_duration,
                                    'AMC Duration (Years)': amc_years,
                                    '% AMC': amc_pct,
                                    'Rate incl. AMC': rate_amc,
                                    'AMC Total ₹ with GST': amc_total,
                                    'Additional Remark': add_remark
                            })
                            
                        elif new_category == "Solution and Support":
                            st.markdown("##### Solution and Support Specific Fields")
                            scol1, scol2, scol3 = st.columns(3)
                            with scol1:
                                support_pct = st.number_input("% Support", min_value=0.0, step=5.0, max_value=100.0, format="%.2f", key="add_support_pct")
                            with scol2:
                                support_duration = st.number_input("Support Duration (Months)", min_value=1, value=48, step=1, key="add_support_dur")
                                support_years = support_duration / 12
                                st.caption(f"{support_years:.2f} Years")
                            with scol3:
                                support_period = st.selectbox(
                                    "Support Period",
                                    options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                                    index=0,
                                    key="add_support_period"
                                )
                                if support_period == "Annually":
                                    st.caption(f"{support_years:.2f} Years")
                                elif support_period == "Half Yearly":
                                    st.caption(f"{(support_years * 2):.2f} Half Years")
                                elif support_period == "Quarterly":
                                    st.caption(f"{(support_years * 4):.2f} Quarters")
                                elif support_period == "Monthly":
                                    st.caption(f"{support_duration:.2f} Months")
                                
                            scol1, scol2 = st.columns(2)
                            with scol1:
                                support_start_date = st.date_input("Period Start Date", value=datetime.today(), format="DD/MM/YYYY", key="add_support_start")
                            with scol2:
                                rate_support = new_value_per_item * (1 + support_pct/100)
                                st.number_input("Rate incl. Support", value=rate_support, disabled=True, format="%.4f", key="add_rate_support")
                                support_total = rate_support * new_qty * (1 + current_gst/100)
                                st.number_input("Total Value ₹(with Tax)", value=support_total, disabled=True, format="%.4f", key="add_support_total")
                                
                            category_fields.update({
                                    'Support Duration (Months)': support_duration,
                                    'Support Duration (Years)': support_years,
                                    'Support Period': support_period,
                                    '% Support': support_pct,
                                    'Rate incl. Support': rate_support,
                                    'Support Total ₹ with GST': support_total,
                                    'Period Start Date': support_start_date.strftime("%d/%m/%Y")
                            })
                            
                        elif new_category == "Staff Cost":
                            st.markdown("##### Staff Cost Specific Fields")
                            stcol1, stcol2, stcol3 = st.columns(3)
                                
                            with stcol1:
                                mode = st.radio(
                                        "Duration",
                                        options=["Period", "From : To"],
                                        index=0,
                                        key="add_staff_mode",
                                        horizontal=True,
                                )
                                
                            if mode == "From : To":
                                with stcol2:
                                    staff_from = st.date_input("From", value=date.today(), format="DD/MM/YYYY", key="add_staff_from")
                                with stcol3:
                                    staff_to = st.date_input("To", value=date.today(), format="DD/MM/YYYY", key="add_staff_to")
                                    
                                if staff_to < staff_from:
                                    staff_duration = 0
                                    staff_years = 0.0
                                    stcol2.caption("0.00 Years")
                                else:
                                    start_y, start_m, start_d = staff_from.year, staff_from.month, staff_from.day
                                    end_y, end_m, end_d = staff_to.year, staff_to.month, staff_to.day
                                    months = (end_y - start_y) * 12 + (end_m - start_m)
                                    if end_d >= start_d:
                                        months += 1
                                    months = max(months, 1)
                                    staff_duration = months
                                    staff_years = months / 12.0
                                    stcol2.caption(f"{staff_years:.2f} Years")
                                    
                                category_fields.update({
                                    'Staff From': staff_from.strftime("%d/%m/%Y"),
                                    'Staff To': staff_to.strftime("%d/%m/%Y"),
                                    'Staff Duration (Months)': staff_duration,
                                    'Staff Duration (Years)': staff_years,
                                    'Staff Period': None
                                })
                                
                            else:  # Period mode
                                with stcol2:
                                    staff_duration = st.number_input("Staff Duration (Months)", min_value=12, step=1, key="add_staff_dur")
                                    staff_years = staff_duration / 12.0
                                    st.caption(f"{staff_years:.2f} Years")
                                with stcol3:
                                    staff_period = st.selectbox(
                                            "Staff Period",
                                            options=["Annually", "Half Yearly", "Quarterly", "Monthly"],
                                            index=0,
                                            key="add_staff_period"
                                    )

                                    if staff_period == "Annually":
                                        st.caption(f"{staff_years:.2f} Years")
                                    elif staff_period == "Half Yearly":
                                        st.caption(f"{(staff_duration / 6):.2f} Half Years")
                                    elif staff_period == "Quarterly":
                                        st.caption(f"{(staff_duration / 3):.2f} Quarters")
                                    elif staff_period == "Monthly":
                                        st.caption(f"{staff_duration:.2f} Months")
                                    
                                category_fields.update({
                                        'Staff Duration (Months)': staff_duration,
                                        'Staff Duration (Years)': staff_years,
                                        'Staff Period': staff_period,
                                        'Staff From': "",
                                        'Staff To': ""
                                })
                                
                            staff_start_date = st.date_input("Staff Start Date", value=date.today(), format="DD/MM/YYYY", key="add_staff_start")
                            add_remark = st.text_input("Additional Remark", key="add_staff_remark")
                                
                            category_fields.update({
                                    'Staff Start Date': staff_start_date.strftime("%d/%m/%Y"),
                                    'Additional Remark': add_remark
                            })
                            
                        elif new_category == "Telecom":
                            st.markdown("##### Telecom Specific Fields")
                            tcol1, tcol2, tcol3, tcol4 = st.columns(4)
                            with tcol1:
                                subvendor = st.text_input("Sub-Vendor Name", key="add_subvendor")
                            with tcol2:
                                telecom_link = st.text_input("Link/Location", key="add_telecom_link")
                            with tcol3:
                                telecom_type = st.text_input("Type", key="add_telecom_type")
                            with tcol4:
                                telecom_capacity = st.text_input("Capacity", key="add_telecom_capacity")
                                
                            add_remark = st.text_input("Additional Remark", key="add_telecom_remark")
                                
                            category_fields.update({
                                    'Sub-Vendor Name': subvendor,
                                    'Telecom Link/Location': telecom_link,
                                    'Telecom Type': telecom_type,
                                    'Telecom Capacity': telecom_capacity,
                                    'Additional Remark': add_remark
                            })
                            
                        st.markdown("---")
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button("Add Item", type="primary", key="submit_new_item", use_container_width=True):
                                if new_item_name and new_qty > 0 and new_value_per_item > 0:
                                    # Check for duplicates using existing function
                                    if contract_exists_full(selected_contract, selected_subcontract, selected_workorder, new_item_location, new_category):
                                        st.error("Item with same name, location, and category already exists!")
                                    else:
                                        # Create new item with proper structure
                                        new_item = {
                                            "Item Sl. No.": next_sl_no,
                                            "Item Name": new_item_name,
                                            "Item Location": new_item_location,
                                            "Category": new_category,
                                            "Qty": new_qty,
                                            "Value per Item": new_value_per_item,
                                            "₹ without GST": item_total_without_gst,
                                            "GST": current_gst,
                                            "₹ with GST": item_total_with_gst,
                                            "Remark": new_remark,
                                            **category_fields
                                        }
                                        if 'Items' not in st.session_state['work_orders'][selected_wo_index]:
                                            st.session_state['work_orders'][selected_wo_index]['Items'] = []
                                        st.session_state['work_orders'][selected_wo_index]['Items'].append(new_item)
                    
                                        new_count = len(st.session_state['work_orders'][selected_wo_index]['Items'])
                                        st.session_state['work_orders'][selected_wo_index]['Item(s) Count'] = new_count
                    
                                        st.success(f"✅ Item '{new_item_name}' added successfully! New Item(s) Count: {new_count}")
                                        st.rerun()
                                else:
                                    st.error("Please fill all required fields (Item Name, Qty > 0, Value per Item > 0)")
                        
                        with col2:
                            if st.button("Clear Form", key="clear_add_item_form", use_container_width=True):
                                keys_to_remove = [k for k in st.session_state.keys() if k.startswith("add_")]
                                for key in keys_to_remove:
                                    del st.session_state[key]
                                    st.rerun()    
                    
                    elif action == "Delete Item":
                        st.markdown("---")
                        st.markdown("#### Delete Item from Work Order")
                        
                        items = selected_wo.get('Items', [])
                        if not items:
                            st.info("No items to delete in this work order.")
                        else:
                            item_options = []
                            for i, item in enumerate(items):
                                item_display = f"Sl.{item.get('Item Sl. No.', '')} | {item.get('Item Name', '')} | {item.get('Category', '')} | {item.get('Item Location', '')} | Qty: {item.get('Qty', 0)}"
                                item_options.append((item_display, i))
                            
                            selected_item_display = st.selectbox(
                                "Select Item to Delete",
                                options=[opt[0] for opt in item_options],
                                key="delete_item_selector"
                            )
                            
                            selected_item_index = next((i for display, i in item_options if display == selected_item_display), None)
                            
                            if selected_item_index is not None:
                                selected_item = items[selected_item_index]
                                
                                # Show item details for confirmation
                                st.markdown("##### Item Details to Delete:")
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.text(f"Sl. No.: {selected_item.get('Item Sl. No.', '')}")
                                    st.text(f"Name: {selected_item.get('Item Name', '')}")
                                    st.text(f"Category: {selected_item.get('Category', '')}")
                                with col2:
                                    st.text(f"Location: {selected_item.get('Item Location', '')}")
                                    st.text(f"Quantity: {selected_item.get('Qty', 0)}")
                                    st.text(f"Value per Item: ₹{selected_item.get('Value per Item', 0):,.2f}")
                                with col3:
                                    st.text(f"Total Value: ₹{selected_item.get('₹ with GST', 0):,.2f}")
                                    st.text(f"Remark: {selected_item.get('Remark', 'N/A')}")
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    if st.button("🗑️ Confirm Delete Item", type="primary", key="confirm_delete_item"):
                                        # Remove item from work order
                                        st.session_state['work_orders'][selected_wo_index]['Items'].pop(selected_item_index)
                                        
                                        # Update serial numbers for remaining items
                                        for i, item in enumerate(st.session_state['work_orders'][selected_wo_index]['Items']):
                                            item['Item Sl. No.'] = i + 1
                                        
                                        # Update item count
                                        new_count = len(st.session_state['work_orders'][selected_wo_index]['Items'])
                                        st.session_state['work_orders'][selected_wo_index]['Item(s) Count'] = new_count
                                        
                                        st.success(f"✅ Item deleted successfully! Updated Item(s) Count: {new_count}")
                                        st.rerun()
                                
                                with col2:
                                    st.button("Cancel", key="cancel_delete_item")
                    
                    elif action == "Delete Work-Order":
                        st.markdown("---")
                        st.markdown("#### Delete Entire Work-Order")
                        st.warning("⚠️ This action will permanently delete the entire work-order and all its items!")
                        
                        # Show work order summary for confirmation
                        st.markdown("##### Work-Order to Delete:")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.text(f"Contract: {selected_wo.get('Contract Number', '')}")
                            st.text(f"Work-Order: {selected_wo.get('Work-Order Number', '')}")
                            st.text(f"Sub-Contract: {selected_wo.get('Sub-Contract Number', '')}")
                        with col2:
                            st.text(f"Vendor: {selected_wo.get('Vendor', '')}")
                            st.text(f"Location: {selected_wo.get('Location', '')}")
                            st.text(f"Item(s) Count: {selected_wo.get('Item(s) Count', 0)}")
                        with col3:
                            st.text(f"Contract Value: ₹{selected_wo.get('Contract Value', 0):,.2f}")
                            st.text(f"Work-Order Value: ₹{selected_wo.get('Work-Order Value (with GST)', 0):,.2f}")
                        
                        st.text_input(
                            "Type 'DELETE' to confirm deletion:",
                            key="delete_wo_confirmation",
                            placeholder="Type DELETE here..."
                        )
                        
                        confirmation_text = st.session_state.get("delete_wo_confirmation", "")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button(
                                "🗑️ Permanently Delete Work-Order", 
                                type="primary",
                                disabled=(confirmation_text.upper() != "DELETE"),
                                key="confirm_delete_wo"
                            ):
                                # Check if there are any invoices linked to this work order
                                linked_invoices = []
                                if 'invoices' in st.session_state:
                                    for invoice in st.session_state['invoices']:
                                        if (invoice.get('Contract Number') == selected_wo.get('Contract Number') and
                                            invoice.get('Work-Order Number') == selected_wo.get('Work-Order Number') and
                                            invoice.get('Sub-Contract Number') == selected_wo.get('Sub-Contract Number')):
                                            linked_invoices.append(invoice.get('Invoice Number', ''))
                                
                                if linked_invoices:
                                    st.error(f"Cannot delete work-order! The following invoices are linked to it: {', '.join(linked_invoices)}")
                                else:
                                    # Delete work order
                                    st.session_state['work_orders'].pop(selected_wo_index)
                                    st.success("✅ Work-order deleted successfully!")
                                    st.rerun()
                        
                        with col2:
                            st.button("Cancel", key="cancel_delete_wo")

    # manage_type == "🧾 Invoices"
    else:  
        st.markdown("### Invoices Management")
        
        if not st.session_state.get('invoices'):
            st.info("No invoices available to manage. Create invoices first.")
        else:
            st.markdown("#### Select Invoice to Manage")  
            all_inv_contracts = [inv.get("Contract Number", "") for inv in st.session_state["invoices"] if inv.get("Contract Number", "")]
            contract_numbers = list(dict.fromkeys(all_inv_contracts))      
            contract_numbers.sort()
        
            col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 2, 1.5])
        
            with col1:
                selected_inv_contract = st.selectbox(
                    "Contract Number",
                    options=contract_numbers,
                    key="manage_inv_contract_select",
                    placeholder="Select Contract Number"
                )
        
                if selected_inv_contract:
                    filtered_invs_by_contract = [inv for inv in st.session_state['invoices'] if inv.get('Contract Number') == selected_inv_contract]
                    workorder_numbers = list(set([inv.get('Work-Order Number', '') for inv in filtered_invs_by_contract if inv.get('Work-Order Number', '')]))
                    workorder_numbers.sort()
                else:
                    workorder_numbers = []
        
            with col2:
                selected_inv_workorder = st.selectbox(
                    "Work-Order Number",
                    options=workorder_numbers,
                    key="manage_inv_workorder_select",
                    placeholder="Select Work-Order Number",
                    disabled=not selected_inv_contract
                )
        
       
                if selected_inv_contract and selected_inv_workorder:
                    filtered_invs_by_wo = [inv for inv in filtered_invs_by_contract if inv.get('Work-Order Number') == selected_inv_workorder]
                    subcontract_numbers = list(set([inv.get('Sub-Contract Number', '') for inv in filtered_invs_by_wo if inv.get('Sub-Contract Number', '')]))
                    subcontract_numbers.sort()
                else:
                    subcontract_numbers = []
        
            with col3:
                selected_inv_subcontract = st.selectbox(
                "Sub-Contract Number",
                options=[""] + subcontract_numbers,
                key="manage_inv_subcontract_select",
                placeholder="Select Sub-Contract Number",
                disabled=not (selected_inv_contract and selected_inv_workorder)
                )
        
       
                if selected_inv_contract and selected_inv_workorder and selected_inv_subcontract:
                    filtered_invs_by_sub = [inv for inv in filtered_invs_by_wo if inv.get('Sub-Contract Number') == selected_inv_subcontract]
                    item_names = list(set([inv.get('Item Name', '') for inv in filtered_invs_by_sub if inv.get('Item Name', '')]))
                    item_names.sort()
                else:
                    item_names = []
        
            with col4:
                selected_inv_item = st.selectbox(
                "Item Name",
                options=[""] + item_names,
                key="manage_inv_item_select",
                placeholder="Select Item Name",
                disabled=not (selected_inv_contract and selected_inv_workorder and selected_inv_subcontract)
                )
        
            with col5:
                invoice_action = st.selectbox(
                    "Actions",
                    options=["View", "Edit Details", "Update Payment", "Delete Invoice"],
                    key="invoice_action",
                    disabled=not (selected_inv_contract and selected_inv_workorder and selected_inv_subcontract and selected_inv_item)
                )
        
            selected_invoice = None
            selected_invoice_index = None
        
            if selected_inv_contract and selected_inv_workorder and selected_inv_subcontract and selected_inv_item:
                for i, inv in enumerate(st.session_state['invoices']):
                    if (inv.get('Contract Number') == selected_inv_contract and 
                        inv.get('Work-Order Number') == selected_inv_workorder and 
                        inv.get('Sub-Contract Number') == selected_inv_subcontract and
                        inv.get('Item Name') == selected_inv_item):
                        selected_invoice = inv
                        selected_invoice_index = i
                        break
            
            if not selected_invoice:
                st.error("NOT FOUND. NO SUCH ENTRY EXISTS.")
            else:
                    if invoice_action == "View":
                        st.markdown("---")
                        st.markdown("#### Invoice Details")
                    
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.text_input("Invoice Number", value=selected_invoice.get('Invoice Number', ''), disabled=True, key="view_inv_num")
                            st.text_input("Date of Invoice", value=selected_invoice.get('Date of Invoice', ''), disabled=True, key="view_inv_date")
                            st.text_input("Invoice Location", value=selected_invoice.get('Invoice Location', ''), disabled=True, key="view_inv_loc")
                    
                        with col2:
                            st.text_input("Contract Number", value=selected_invoice.get('Contract Number', ''), disabled=True, key="view_inv_contract")
                            st.text_input("Work Order Number", value=selected_invoice.get('Work-Order Number', ''), disabled=True, key="view_inv_wo")
                            st.text_input("Sub-Contract Number", value=selected_invoice.get('Sub-Contract Number', ''), disabled=True, key="view_inv_sub")
                    
                        with col3:
                            st.number_input("Invoice Value", value=selected_invoice.get('Invoice Value', 0.0), disabled=True, key="view_inv_val")
                            st.number_input("Invoice GST (%)", value=selected_invoice.get('Invoice GST', 0.0), disabled=True, key="view_inv_gst")
                            st.text_input("Payment Status", value=selected_invoice.get('PaymentStatus', 'Pending'), disabled=True, key="view_inv_status")
                
                        st.markdown("#### Item Information")
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.text_input("Item Name", value=selected_invoice.get('Item Name', ''), disabled=True, key="view_item_name")
                            st.text_input("Category", value=selected_invoice.get('Category', ''), disabled=True, key="view_item_cat")
                    
                        with col2:
                            st.text_input("Item Location", value=selected_invoice.get('Item Location', ''), disabled=True, key="view_item_loc")
                            st.number_input("Quantity", value=selected_invoice.get('Quantity', 0), disabled=True, key="view_item_qty")
                    
                        with col3:
                            st.number_input("Value per Item", value=selected_invoice.get('Value per Item', 0.0), disabled=True, key="view_item_val")
                            st.number_input("Item Value", value=selected_invoice.get('Item Value', 0.0), disabled=True, key="view_total_val")
                    
                        with col4:
                            st.number_input("Admissible Amount", value=selected_invoice.get('Admissible Amount', 0.0), disabled=True, key="view_adm_amt")
                            st.number_input("Payable Amount", value=selected_invoice.get('Payable Amount', 0.0), disabled=True, key="view_pay_amt")
                    
                
                    elif invoice_action == "Edit Details":
                        st.markdown("---")
                        st.markdown("#### Edit Invoice Details")
                    
                        with st.form("edit_invoice_form"):
                            st.markdown("##### Basic Information")
                            col1, col2, col3 = st.columns(3)
                        
                            with col1:
                                edit_invoice_location = st.text_input("Invoice Location", value=selected_invoice.get('Invoice Location', ''))
                                edit_invoice_value = st.number_input(
                                    "Invoice Value ₹", 
                                    value=float(selected_invoice.get('Invoice Value', 0.0)),
                                    min_value=0.0,
                                    step=1.0000,
                                    format="%.4f"
                                )
                        
                            with col2:
                                edit_invoice_gst = st.number_input(
                                "Invoice GST (%)", 
                                value=float(selected_invoice.get('Invoice GST', 0.0)),
                                min_value=0.0,
                                max_value=100.0,
                                step=0.01,
                                format="%.2f"
                                )
                                edit_admissible = st.number_input(
                                "Admissible Amount ₹", 
                                value=float(selected_invoice.get('Admissible Amount', 0.0)),
                                min_value=0.0,
                                step=1.0000,
                                format="%.4f"
                            )
                        
                            with col3:
                                available_quantities = []
                                for wo in st.session_state.get('work_orders', []):
                                    if (wo.get('Contract Number') == selected_inv_contract and 
                                        wo.get('Work-Order Number') == selected_inv_workorder and 
                                        wo.get('Sub-Contract Number') == selected_inv_subcontract):
                                        for item in wo.get('Items', []):
                                            if item.get('Item Name') == selected_inv_item:
                                                max_qty = item.get('Qty', 1)
                                                available_quantities = list(range(1, max_qty + 1))
                                                break
                            
                                if not available_quantities:
                                    available_quantities = [1]
                            
                                current_qty = selected_invoice.get('Quantity', 1)
                                if current_qty not in available_quantities:
                                        available_quantities.append(current_qty)
                                        available_quantities.sort()
                            
                                edit_quantity = st.selectbox(
                                "Quantity", 
                                options=available_quantities,
                                index=available_quantities.index(current_qty) if current_qty in available_quantities else 0
                                )
                        
                            submit_edit_invoice = st.form_submit_button("Update Invoice Details")
                        
                            if submit_edit_invoice:
                            # Update invoice details (excluding process tracking and financial information)
                                st.session_state['invoices'][selected_invoice_index].update({
                                'Invoice Location': edit_invoice_location,
                                'Invoice Value': edit_invoice_value,
                                'Invoice GST': edit_invoice_gst,
                                'Admissible Amount': edit_admissible,
                                'Quantity': edit_quantity,
                                })
                                st.success("Invoice details updated successfully!")
                                st.rerun()

                
                    elif invoice_action == "Update Payment":
                        st.markdown("---")
                        cupp1, cupp2 = st.columns(2)
                        cupp1.markdown("##### Update Payment Details")
                        current_status = selected_invoice.get('PaymentStatus', 'Pending')
                        cupp1.info(f"Current Payment Status: **{current_status}**")  
                        # Show info about claimed milestones that are pending
                        claimed_milestones_list = selected_invoice.get('Claimed Milestones', [])
                        if isinstance(claimed_milestones_list, str):
                            try:
                               claimed_milestones_list = ast.literal_eval(claimed_milestones_list)
                            except:
                                claimed_milestones_list = [claimed_milestones_list] if claimed_milestones_list else []    
                        
                        cupp2.markdown("##### Claimed Milestones Information")
                        
                        if claimed_milestones_list:
                            cupp2.success(f"**{len(claimed_milestones_list)} Milestone(s) Claimed:** {', '.join(claimed_milestones_list)}")
                            milestone_type = selected_invoice.get('Selected Milestone Type', '')
                            if milestone_type:
                                cupp2.info(f"**Milestone Type:** {milestone_type}")      

                        else:
                            cupp2.warning("⚠️ No milestones claimed for this invoice. Payment updates require milestone selection.")
    
                        milestone_options = []
                        milestone_data = {}
    
                        for milestone in claimed_milestones_list:
                            milestone_key = f"milestone_{milestone.replace(' ', '_').replace('(', '').replace(')', '').replace('%', 'pct')}"
        
                            existing_ro_num = selected_invoice.get(f'{milestone_key}_RO_Number', '')
                            existing_ro_date = selected_invoice.get(f'{milestone_key}_RO_Date', '')
        
                            status = "✅ Processed" if existing_ro_num else "⏳ Pending"
                            option_display = f"{milestone} - {status}"
                            milestone_options.append((option_display, milestone))
        
                            milestone_data[milestone] = {
                                'key': milestone_key,
                                'ro_number': existing_ro_num,
                                'ro_date': existing_ro_date,
                                'status': status
                            }

                        st.markdown("##### Process Tracking Dates")
                        col1, col2, col3, col4, col5 = st.columns(5)
                        selected_milestone_display = col1.selectbox(
                            "**Select Milestone to Update**",
                            options=[opt[0] for opt in milestone_options],
                            key="update_milestone_select",
                            help="Select a milestone to update its payment details"
                        )
                    
                        selected_milestone = next((milestone for display, milestone in milestone_options if display == selected_milestone_display), None)
                        if selected_milestone:
                            milestone_key = milestone_data[selected_milestone]['key']
        
                            current_submission_date = selected_invoice.get(f'{milestone_key}_Submission_Date', selected_invoice.get('Date of Invoice SUBMISSION', ''))
                            current_received_date = selected_invoice.get(f'{milestone_key}_Received_Date', selected_invoice.get('Date of Invoice RECEIVED at TMD', ''))
                            current_artifacts_date = selected_invoice.get(f'{milestone_key}_Artifacts_Date', selected_invoice.get('Complete ARTIFACTS Receiving Date', ''))
                            current_pqp = selected_invoice.get(f'{milestone_key}_PQP', selected_invoice.get('PQP/ Planned Claim (₹)', 0.0))
                            current_pqp_gst = selected_invoice.get(f'{milestone_key}_PQP_GST', selected_invoice.get('PQP (With GST)', 0.0))
                            current_claimed = selected_invoice.get(f'{milestone_key}_Claimed', selected_invoice.get('Claimed Value (₹)', 0.0))
                            current_claimed_gst = selected_invoice.get(f'{milestone_key}_Claimed_GST', selected_invoice.get('Claimed Value (₹) (With GST)', 0.0))
                            current_ld_pct = selected_invoice.get(f'{milestone_key}_LD_Pct', selected_invoice.get('Liquidity Damage (%)', 0.0))
                            current_ld_applied = selected_invoice.get(f'{milestone_key}_LD_Applied', selected_invoice.get('LD Applied On', ''))
                            current_ld_amount = selected_invoice.get(f'{milestone_key}_LD_Amount', selected_invoice.get('LD Amount (₹)', 0.0))
                            current_payable = selected_invoice.get(f'{milestone_key}_Payable', selected_invoice.get('Payable Amount', 0.0))
                            current_payable_gst = selected_invoice.get(f'{milestone_key}_Payable_GST', selected_invoice.get('Payable Amount (With GST)', 0.0))
                            current_ro_number = selected_invoice.get(f'{milestone_key}_RO_Number', selected_invoice.get('Release Order Number', ''))
                            current_ro_amount = selected_invoice.get(f'{milestone_key}_RO_Amount', selected_invoice.get('Release Order Amount', 0.0))
                            current_ro_amount_gst = selected_invoice.get(f'{milestone_key}_RO_Amount_GST', selected_invoice.get('Release Order Amount (With GST)', 0.0))
                            current_ro_date = selected_invoice.get(f'{milestone_key}_RO_Date', selected_invoice.get('Date of RELEASE ORDER', ''))
        
        
                            with col2:
                                try:
                                    submission_date_obj = datetime.strptime(current_submission_date, "%d/%m/%Y").date() if current_submission_date else date.today()
                                except:
                                    submission_date_obj = date.today()
            
                                submission_date = st.date_input(
                                    "Date of Invoice SUBMISSION",
                                    value=submission_date_obj,
                                    format="DD/MM/YYYY",
                                    key=f"milestone_submission_{milestone_key}"
                                )
        
                            with col3:
                                try:
                                    received_date_obj = datetime.strptime(current_received_date, "%d/%m/%Y").date() if current_received_date else date.today()
                                except:
                                    received_date_obj = date.today()
            
                                received_date = st.date_input(
                                    "Date of Invoice RECEIVED at TMD",
                                    value=received_date_obj,
                                    format="DD/MM/YYYY",
                                    key=f"milestone_received_{milestone_key}"
                                )
        
                            with col4:
                                try:
                                        artifacts_date_obj = datetime.strptime(current_artifacts_date, "%d/%m/%Y").date() if current_artifacts_date else date.today()
                                except:
                                        artifacts_date_obj = date.today()
            
                                artifacts_date = st.date_input(
                                        "Complete ARTIFACTS Receiving Date",
                                        value=artifacts_date_obj,
                                        format="DD/MM/YYYY",
                                        key=f"milestone_artifacts_{milestone_key}"
                                )
        
        
                            st.markdown("##### Financial Information")
                            col1, col2, col3, col4, col5 = st.columns(5)
        
                            with col1:
                                    pqp_planned = st.number_input(
                                        "PQP/ Planned Claim (₹)",
                                        value=float(current_pqp),
                                        min_value=0.0,
                                        step=1.0000,
                                        format="%.4f",
                                        key=f"milestone_pqp_{milestone_key}"
                                        )
            
                                    invoice_gst = selected_invoice.get('Invoice GST', 0.0)
                                    pqp_with_gst = pqp_planned * (1 + invoice_gst/100)
                                    st.caption(f"PQP (With GST): {format_indian_currency(pqp_with_gst)}")
        
                            with col2:
                                    claimed_value = st.number_input(
                                        "Claimed Value (₹)",
                                        value=float(current_claimed),
                                        min_value=0.0, step=1.0000, format="%.4f",
                                        key=f"milestone_claimed_{milestone_key}"
                                    )
                                    claimed_with_gst = claimed_value * (1 + invoice_gst/100)
                                    if claimed_value > pqp_planned and pqp_planned > 0:
                                        st.caption(f"⚠️ Claimed Value exceeds PQP: {format_indian_currency(pqp_planned)}")
                                    else: 
                                        st.caption(f"Claimed (With GST): {format_indian_currency(claimed_with_gst)}")
        
                            with col3:
                                    ld_percentage = st.number_input(
                                        "Liquidity Damage (%)",
                                        value=float(current_ld_pct),
                                        min_value=0.0, max_value=100.0, step=0.0001,
                                        format="%.12f",
                                        key=f"milestone_ld_pct_{milestone_key}"
                                    )
            
                                    ld_applied_options = ["PQP", "Claimed"]
                                    current_ld_index = 0
                                    if current_ld_applied in ld_applied_options:
                                        current_ld_index = ld_applied_options.index(current_ld_applied)
            
                                    ld_applied_on = st.selectbox(
                                        "LD Applied On",
                                        options=ld_applied_options,
                                        index=current_ld_index,
                                        key=f"milestone_ld_applied_{milestone_key}"
                                    )
        
                            with col4:
                                    if ld_percentage > 0:
                                        if ld_applied_on == "PQP":
                                            auto_ld_amount = pqp_planned * (ld_percentage / 100)
                                        else:
                                            auto_ld_amount = claimed_value * (ld_percentage / 100)
                                    else:
                                        auto_ld_amount = 0.0
            
                                    ld_amount = st.number_input(
                                        "LD Amount (₹)",
                                        value=auto_ld_amount,
                                        min_value=0.0,
                                        step=0.000000000001,
                                        format="%.12f",
                                        key=f"milestone_ld_amount_{milestone_key}"
                                    )
                                    
                                    ld_reason = ""
                                    if ld_percentage > 0 or ld_amount > 0:
                                        ld_reason = st.text_input("**Reason** for Liquidity Damage", key=f"milestone_ld_reason_{milestone_key}")
                                        
        
                            with col5:
                                if ld_applied_on == "PQP":
                                        auto_payable = pqp_planned - ld_amount
                                else:  # Claimed
                                        auto_payable = claimed_value - ld_amount
                                    
                                payable_amount = st.number_input(
                                    "Payable Amount",
                                    value=max(0.0, auto_payable),
                                    min_value=0.0,
                                    step=1.0000,
                                    format="%.4f",
                                    key=f"milestone_payable_{milestone_key}"
                                )
            
                                payable_with_gst = payable_amount * (1 + invoice_gst/100)
                                st.caption(f"Payable (With GST): {format_indian_currency(payable_with_gst)}")
        
                                admissible_amount = selected_invoice.get('Admissible Amount', 0.0)
                                if payable_amount > admissible_amount:
                                    st.caption(f"⚠️ Exceeds Admissible Amount: {format_indian_currency(admissible_amount)}")
                                
        
        
                            st.markdown("##### Release Order Information")
                            col1, col2, col3, col4, col5 = st.columns(5)
        
                            with col1:
                                    ro_number = st.text_input(
                                        "Release Order Number",
                                        value=current_ro_number,
                                        key=f"milestone_ro_number_{milestone_key}"
                                    )
        
                            with col2:
                                    ro_amount = st.number_input(
                                        "Release Order Amount",
                                        value=float(current_ro_amount) if current_ro_amount else payable_amount,
                                        min_value=0.0,
                                        step=1.0000,
                                        format="%.4f",
                                        key=f"milestone_ro_amount_{milestone_key}"
                                    )
            
          
                                    ro_amount_with_gst = ro_amount * (1 + invoice_gst/100)
                                    st.caption(f"RO Amount (With GST): {format_indian_currency(ro_amount_with_gst)}")
        
                            with col3:
                                    try:
                                        ro_date_obj = datetime.strptime(current_ro_date, "%d/%m/%Y").date() if current_ro_date else None
                                    except:
                                        ro_date_obj = None
            
                                    ro_date = st.date_input(
                                        "Date of RELEASE ORDER",
                                        value=ro_date_obj,
                                        format="DD/MM/YYYY",
                                        key=f"milestone_ro_date_{milestone_key}"
                                    )

                            with col4:
                                ro_days_reason = ""
                                ro_noOfDays = calculate_days(ro_date.strftime("%d/%m/%Y") if ro_date else None, received_date.strftime("%d/%m/%Y"))
                                if ro_noOfDays is not None:
                                    if ro_noOfDays > 30:
                                        ro_days_reason = st.text_input("**Reason** for Delay", key=f"milestone_ro_delay_reason_{milestone_key}")
                                
        
                            col1, col2 = st.columns([2.5, 1.5])
        
                            with col1:
                                    if st.button(f"Update {selected_milestone} Details", type="primary", key=f"update_milestone_{milestone_key}"):
                                        if not ro_number:
                                            st.error("Release Order Number is required!")
                                        elif ro_amount <= 0:
                                                st.error("Release Order Amount must be greater than 0!")
                                        elif ro_amount > payable_amount:
                                            st.error("Release Order Amount cannot exceed Payable Amount!")
                                        elif not ro_date:
                                            st.error("Release Order Date is required!")
                                        else:
                                            try:
                                                days_between = (ro_date - received_date).days
                                            except:     
                                                days_between = 0
                    
                    
                                            milestone_updates = {
                                                f'{milestone_key}_Submission_Date': submission_date.strftime("%d/%m/%Y"),
                                                f'{milestone_key}_Received_Date': received_date.strftime("%d/%m/%Y"),
                                                f'{milestone_key}_Artifacts_Date': artifacts_date.strftime("%d/%m/%Y"),
                                                f'{milestone_key}_PQP': pqp_planned,
                                                f'{milestone_key}_PQP_GST': pqp_with_gst,
                                                f'{milestone_key}_Claimed': claimed_value,
                                                f'{milestone_key}_Claimed_GST': claimed_with_gst,
                                                f'{milestone_key}_LD_Pct': ld_percentage,
                                                f'{milestone_key}_LD_Applied': ld_applied_on,
                                                f'{milestone_key}_LD_Amount': ld_amount,
                                                f'{milestone_key}_LD_Reason': ld_reason,
                                                f'{milestone_key}_Payable': payable_amount,
                                                f'{milestone_key}_Payable_GST': payable_with_gst,
                                                f'{milestone_key}_RO_Number': ro_number,
                                                f'{milestone_key}_RO_Amount': ro_amount,
                                                f'{milestone_key}_RO_Amount_GST': ro_amount_with_gst,
                                                f'{milestone_key}_RO_Date': ro_date.strftime("%d/%m/%Y"),
                                                f'{milestone_key}_Days_Between': days_between,
                                                f'{milestone_key}_RO_Delay_Reason': ro_days_reason,
                                                f'{milestone_key}_Status': 'Processed',
                                                
                                            }
                    
                                            st.session_state['invoices'][selected_invoice_index].update(milestone_updates)
                                            all_processed = True
                                            for milestone in claimed_milestones_list:
                                                m_key = f"milestone_{milestone.replace(' ', '_').replace('(', '').replace(')', '').replace('%', 'pct')}"
                                                if not st.session_state['invoices'][selected_invoice_index].get(f'{m_key}_RO_Number'):
                                                    all_processed = False
                                                    break
                    
                                            if all_processed:
                                                st.session_state['invoices'][selected_invoice_index]['PaymentStatus'] = 'Processed'
                                            else:
                                                st.session_state['invoices'][selected_invoice_index]['PaymentStatus'] = 'Partially Processed'
                    
                                            st.success(f"✅ {selected_milestone} payment details updated successfully!")
                                            st.success(f"Release Order {ro_number} issued for {format_indian_currency(ro_amount)}")
                    
                                            if days_between > 30:
                                                st.warning(f"⚠️ Payment delayed by {days_between} days (> 30 days)")
                            
                                            st.rerun()
        
                            with col2:
                                if st.button("Clear Milestone Data", key=f"clear_milestone_{milestone_key}"):
                                    keys_to_clear = [k for k in st.session_state['invoices'][selected_invoice_index].keys() if k.startswith(milestone_key)]
                                    for key in keys_to_clear:
                                        del st.session_state['invoices'][selected_invoice_index][key]
                
                                    st.success(f"✅ {selected_milestone} data cleared!")
                                    st.rerun()


                    elif invoice_action == "Delete Invoice":
                        st.markdown("---")
                        st.markdown("#### Delete Invoice")
                        st.warning("⚠️ This action will permanently delete the invoice!")
                    
                        st.markdown("##### Invoice to Delete:")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.text(f"Invoice Number: {selected_invoice.get('Invoice Number', '')}")
                            st.text(f"Contract: {selected_invoice.get('Contract Number', '')}")
                    
                        with col2:
                            st.text(f"Work Order: {selected_invoice.get('Work-Order Number', '')}")
                            st.text(f"Item: {selected_invoice.get('Item Name', '')}")
                    
                        with col3:
                            st.text(f"Invoice Value: ₹{selected_invoice.get('Invoice Value', 0):,.2f}")
                            st.text(f"Status: {selected_invoice.get('PaymentStatus', 'Pending')}")
                    
                        st.text_input(
                            "Type 'DELETE' to confirm deletion:",
                            key="delete_invoice_confirmation",
                            placeholder="Type DELETE here..."
                        )
                    
                        invoice_confirmation_text = st.session_state.get("delete_invoice_confirmation", "")
                    
                        col1, col2 = st.columns(2)
                        with col1:
                            if st.button(
                            "🗑️ Permanently Delete Invoice", type="primary",
                            disabled=(invoice_confirmation_text.upper() != "DELETE"), key="confirm_delete_invoice"
                            ):
                            # Delete invoice
                                st.session_state['invoices'].pop(selected_invoice_index)
                                st.success("✅ Invoice deleted successfully!")
                                st.rerun()
                    
                        with col2:
                            st.button("Cancel", key="cancel_delete_invoice")