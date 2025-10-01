import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from utils import get_fy_from_date, format_indian_currency, add_financial_year_columns
from components import style_alternate_rows, apply_css_styling

# --------- SEARCH ---------
def tab6_search():
    st.markdown("### Advanced Search & Filter")
    
    if not st.session_state.get("work_orders", []) and not st.session_state.get("invoices", []):
        st.info("No data available to search. Create work orders and invoices first.")
    else:
        # Search Type Selection
        search_type = st.radio("Search in:", options=["Work Orders", "Invoices", "All Data"], horizontal=True)
        
        st.markdown("---")
        
        # Enhanced Filter Section
        col1, col2, col3 = st.columns([2, 1.5, 1.5])
        
        with col1:
            search_query = st.text_input("Search Query", placeholder="Enter contract number, vendor, item name, etc.")
        
        with col2:
            # Location Filter - Dynamic options from data
            all_locations = set()
            if search_type in ["Work Orders", "All Data"]:
                for wo in st.session_state.get("work_orders", []):
                    location = wo.get("Location", "").strip()
                    if location:
                        all_locations.add(location)
                    # Also get item locations
                    for item in wo.get("Items", []):
                        item_location = item.get("Item Location", "").strip()
                        if item_location:
                            all_locations.add(item_location)
            
            if search_type in ["Invoices", "All Data"]:
                for inv in st.session_state.get("invoices", []):
                    location = inv.get("Invoice Location", "").strip()
                    if location:
                        all_locations.add(location)
            
            location_options = ["All Locations"] + sorted(list(all_locations))
            selected_location = st.selectbox("Filter by Location", options=location_options, key="search_location_filter")
        
        with col3:
            # Name Filter (Vendor/Item Name) - Dynamic options from data
            all_names = set()
            if search_type in ["Work Orders", "All Data"]:
                for wo in st.session_state.get("work_orders", []):
                    vendor = wo.get("Vendor", "").strip()
                    if vendor:
                        all_names.add(vendor)
                    # Also get item names
                    for item in wo.get("Items", []):
                        item_name = item.get("Item Name", "").strip()
                        if item_name:
                            all_names.add(item_name)
            
            if search_type in ["Invoices", "All Data"]:
                for inv in st.session_state.get("invoices", []):
                    vendor = inv.get("Vendor", "").strip()
                    if vendor:
                        all_names.add(vendor)
                    item_name = inv.get("Item Name", "").strip()
                    if item_name:
                        all_names.add(item_name)
            
            name_options = ["All Names"] + sorted(list(all_names))
            selected_name = st.selectbox("Filter by Name", options=name_options, key="search_name_filter")
        
        # Search Fields Selection
        search_fields = st.multiselect(
            "Search Fields", 
            options=["Contract Number", "Vendor", "Item Name", "Category", "Invoice Number", "Location", "Sub-Contract Number"],
            default=["Contract Number", "Vendor", "Item Name"],
            key="search_fields_selection"
        )
        
        # Category Filter
        categories = set()
        if search_type in ["Work Orders", "All Data"]:
            for wo in st.session_state.get("work_orders", []):
                for item in wo.get("Items", []):
                    categories.add(item.get("Category", "Others"))
        
        if categories:
            category_filter = st.multiselect(
                "Filter by Category", 
                options=list(categories), 
                default=list(categories),
                key="search_category_filter"
            )
        
        # Advanced Filters in Expander
        with st.expander("🔧 Advanced Filters"):
            filter_col1, filter_col2, filter_col3 = st.columns(3)
            
            with filter_col1:
                # Date Range Filter
                date_filter = st.checkbox("Filter by Date Range")
                if date_filter:
                    start_date = st.date_input("Start Date", value=date.today() - timedelta(days=365))
                    end_date = st.date_input("End Date", value=date.today())
            
            with filter_col2:
                # Value Range Filter
                value_filter = st.checkbox("Filter by Value Range")
                if value_filter:
                    min_value = st.number_input("Min Value ₹", min_value=0, value=0)
                    max_value = st.number_input("Max Value ₹", min_value=0, value=1000000)
            
            with filter_col3:
                # Financial Year Filter
                fy_filter = st.checkbox("Filter by Financial Year")
                if fy_filter:
                    # Get all unique FY values from data
                    all_fys = set()
                    if search_type in ["Work Orders", "All Data"]:
                        for wo in st.session_state.get("work_orders", []):
                            contract_date = wo.get("Contract Date", "")
                            if contract_date:
                                fy = get_fy_from_date(contract_date)
                                if fy != "N/A":
                                    all_fys.add(fy)
                    
                    fy_options = ["All FY"] + sorted(list(all_fys), reverse=True)
                    selected_fy = st.selectbox("Select Financial Year", options=fy_options)
        
        # Search Button
        if st.button("🔍 Search", type="primary"):
            results = []
            
            # Search in Work Orders
            if search_type in ["Work Orders", "All Data"]:
                for wo in st.session_state.get("work_orders", []):
                    match_found = False
                    
                    # Apply search query filter
                    if not search_query:
                        match_found = True
                    else:
                        search_lower = search_query.lower()
                        if "Contract Number" in search_fields and search_lower in wo.get("Contract Number", "").lower():
                            match_found = True
                        elif "Vendor" in search_fields and search_lower in wo.get("Vendor", "").lower():
                            match_found = True
                        elif "Location" in search_fields and search_lower in wo.get("Location", "").lower():
                            match_found = True
                        elif "Sub-Contract Number" in search_fields and search_lower in wo.get("Sub-Contract Number", "").lower():
                            match_found = True
                        
                        # Search in items
                        if not match_found:
                            for item in wo.get("Items", []):
                                if "Item Name" in search_fields and search_lower in item.get("Item Name", "").lower():
                                    match_found = True
                                    break
                                elif "Category" in search_fields and search_lower in item.get("Category", "").lower():
                                    match_found = True
                                    break
                    
                    # Apply location filter
                    if match_found and selected_location != "All Locations":
                        location_match = False
                        if wo.get("Location", "") == selected_location:
                            location_match = True
                        # Check item locations too
                        if not location_match:
                            for item in wo.get("Items", []):
                                if item.get("Item Location", "") == selected_location:
                                    location_match = True
                                    break
                        if not location_match:
                            match_found = False
                    
                    # Apply name filter (Vendor/Item Name)
                    if match_found and selected_name != "All Names":
                        name_match = False
                        if wo.get("Vendor", "") == selected_name:
                            name_match = True
                        # Check item names too
                        if not name_match:
                            for item in wo.get("Items", []):
                                if item.get("Item Name", "") == selected_name:
                                    name_match = True
                                    break
                        if not name_match:
                            match_found = False
                    
                    # Apply category filter
                    if match_found and 'category_filter' in locals() and categories:
                        wo_categories = [item.get("Category", "Others") for item in wo.get("Items", [])]
                        if not any(cat in category_filter for cat in wo_categories):
                            match_found = False
                    
                    # Apply date filter
                    if match_found and 'date_filter' in locals() and date_filter:
                        try:
                            wo_date = datetime.strptime(wo.get("Contract Date", ""), "%d/%m/%Y").date()
                            if not (start_date <= wo_date <= end_date):
                                match_found = False
                        except:
                            match_found = False
                    
                    # Apply value filter
                    if match_found and 'value_filter' in locals() and value_filter:
                        wo_value = wo.get("Total Contract Value with GST", 0)
                        if not (min_value <= wo_value <= max_value):
                            match_found = False
                    
                    # Apply FY filter
                    if match_found and 'fy_filter' in locals() and fy_filter and selected_fy != "All FY":
                        wo_fy = get_fy_from_date(wo.get("Contract Date", ""))
                        if wo_fy != selected_fy:
                            match_found = False
                    
                    if match_found:
                        results.append({
                            "Type": "Work Order",
                            "Reference": wo.get("Work-Order Number", ""),
                            "Contract": wo.get("Contract Number", ""),
                            "Sub-Contract": wo.get("Sub-Contract Number", ""),
                            "Vendor": wo.get("Vendor", ""),
                            "Location": wo.get("Location", ""),
                            "Date": wo.get("Contract Date", ""),
                            "FY Contract": get_fy_from_date(wo.get("Contract Date", "")),
                            "Value": wo.get("Total Contract Value with GST", 0),
                            "Status": "Active",
                            "Items": wo.get("Item(s) Count", 0)
                        })
            
            # Search in Invoices
            if search_type in ["Invoices", "All Data"]:
                for inv in st.session_state.get("invoices", []):
                    match_found = False
                    
                    # Apply search query filter
                    if not search_query:
                        match_found = True
                    else:
                        search_lower = search_query.lower()
                        if "Contract Number" in search_fields and search_lower in inv.get("Contract Number", "").lower():
                            match_found = True
                        elif "Vendor" in search_fields and search_lower in inv.get("Vendor", "").lower():
                            match_found = True
                        elif "Invoice Number" in search_fields and search_lower in inv.get("Invoice Number", "").lower():
                            match_found = True
                        elif "Item Name" in search_fields and search_lower in inv.get("Item Name", "").lower():
                            match_found = True
                        elif "Category" in search_fields and search_lower in inv.get("Category", "").lower():
                            match_found = True
                        elif "Location" in search_fields and search_lower in inv.get("Invoice Location", "").lower():
                            match_found = True
                        elif "Sub-Contract Number" in search_fields and search_lower in inv.get("Sub-Contract Number", "").lower():
                            match_found = True
                    
                    # Apply location filter
                    if match_found and selected_location != "All Locations":
                        if inv.get("Invoice Location", "") != selected_location:
                            match_found = False
                    
                    # Apply name filter
                    if match_found and selected_name != "All Names":
                        if inv.get("Vendor", "") != selected_name and inv.get("Item Name", "") != selected_name:
                            match_found = False
                    
                    # Apply date filter
                    if match_found and 'date_filter' in locals() and date_filter:
                        try:
                            inv_date = datetime.strptime(inv.get("Date of Invoice", ""), "%d/%m/%Y").date()
                            if not (start_date <= inv_date <= end_date):
                                match_found = False
                        except:
                            match_found = False
                    
                    # Apply value filter
                    if match_found and 'value_filter' in locals() and value_filter:
                        inv_value = inv.get("Invoice Value", 0)
                        if not (min_value <= inv_value <= max_value):
                            match_found = False
                    
                    # Apply FY filter
                    if match_found and 'fy_filter' in locals() and fy_filter and selected_fy != "All FY":
                        inv_fy = get_fy_from_date(inv.get("Date of Invoice", ""))
                        if inv_fy != selected_fy:
                            match_found = False
                    
                    if match_found:
                        results.append({
                            "Type": "Invoice",
                            "Reference": inv.get("Invoice Number", ""),
                            "Contract": inv.get("Contract Number", ""),
                            "Sub-Contract": inv.get("Sub-Contract Number", ""),
                            "Vendor": inv.get("Vendor", ""),
                            "Location": inv.get("Invoice Location", ""),
                            "Date": inv.get("Date of Invoice", ""),
                            "Invoice FY": get_fy_from_date(inv.get("Date of Invoice", "")),
                            "Value": inv.get("Invoice Value", 0),
                            "Status": inv.get("PaymentStatus", "Pending"),
                            "Items": 1
                        })
            
            # Display Results
            if results:
                st.success(f"✅ Found {len(results)} matching results")
                results_df = pd.DataFrame(results)
                
                # Format currency values
                if "Value" in results_df.columns:
                    results_df["Value"] = results_df["Value"].apply(lambda x: format_indian_currency(x) if isinstance(x, (int, float)) else str(x))
                
                # Add Financial Year columns and apply styling
                results_df_with_fy = add_financial_year_columns(results_df)
                st.dataframe(
                    style_alternate_rows(results_df_with_fy), 
                    hide_index=True, 
                    use_container_width=True
                )
                
                # Summary Statistics
                st.markdown("### Search Results Summary")
                summary_col1, summary_col2, summary_col3, summary_col4 = st.columns(4)
                
                with summary_col1:
                    wo_count = len([r for r in results if r["Type"] == "Work Order"])
                    st.metric("Work Orders", wo_count)
                
                with summary_col2:
                    inv_count = len([r for r in results if r["Type"] == "Invoice"])
                    st.metric("Invoices", inv_count)
                
                with summary_col3:
                    total_value = sum([r["Value"] if isinstance(r["Value"], (int, float)) else 0 for r in results])
                    st.metric("Total Value", format_indian_currency(total_value))
                
                with summary_col4:
                    unique_vendors = len(set([r["Vendor"] for r in results if r["Vendor"]]))
                    st.metric("Unique Vendors", unique_vendors)
                
                # Download Results
                st.markdown("### Export Results")
                download_col1, download_col2 = st.columns(2)
                
                with download_col1:
                    if st.button("📥 Download Search Results (CSV)"):
                        csv_data = results_df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv_data,
                            file_name=f"search_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv"
                        )
                
                with download_col2:
                    if st.button("📊 Download Search Results (Excel)"):
                        from io import BytesIO
                        output = BytesIO()
                        with pd.ExcelWriter(output, engine='openpyxl') as writer:
                            results_df.to_excel(writer, sheet_name='Search Results', index=False)
                        st.download_button(
                            label="📊 Download Excel",
                            data=output.getvalue(),
                            file_name=f"search_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                        )
            else:
                st.warning("❌ No results found matching your search criteria.")
                st.info("💡 Try adjusting your search filters or query to find matching records.")