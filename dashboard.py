import streamlit as st
import pandas as pd
from components import style_alternate_rows
from utils import add_financial_year_columns
from datetime import datetime

# --------- DASHBOARD ---------
def tab0_dashboard():
    
    # Initialize data collections
    work_orders = st.session_state.get('work_orders', [])
    invoices = st.session_state.get('invoices', [])
    
    if not work_orders and not invoices:
        st.markdown(f"""
            <div style="text-align: center; padding: 3rem; background: white; border-radius: 8px;">
                <h2 style="color: #1e3a8a;">Welcome to your Contract Management Dashboard!</h2>
                <p style="font-size: 1.1rem; color: #64748b;">Create your first work order to get started.</p>
            </div>
            """, unsafe_allow_html=True)
        
    else:        
        # Calculate KPIs
        total_contracts = len(work_orders)
        total_invoices = len(invoices)
        
        total_contract_value = sum(wo.get('Total Contract Value (with GST)', 0) for wo in work_orders)
        total_workorder_value = sum(wo.get('Work-Order Value (with GST)', 0) for wo in work_orders)
        total_invoice_value = sum(inv.get('Payable (With GST)', 0) for inv in invoices)
        total_pending_value = total_workorder_value - total_invoice_value
        
        # Payment status metrics
        paid_invoices = len([inv for inv in invoices if inv.get('Payment_Status') == 'Paid'])
        pending_invoices = len([inv for inv in invoices if inv.get('Payment_Status') == 'Pending'])
        
        # Display KPI Cards
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            st.metric(
                label="📋 Total Contracts",
                value=f"{total_contracts:,}",
                help="Number of active work orders"
            )
            
        with col2:
            st.metric(
                label="💰 Contract Value",
                value=f"₹{total_contract_value:,.0f}",
                help="Total contract value including GST"
            )
            
        with col3:
            st.metric(
                label="🧾 Total Invoices", 
                value=f"{total_invoices:,}",
                help="Number of invoices generated"
            )
            
        with col4:
            st.metric(
                label="💸 Invoiced Amount",
                value=f"₹{total_invoice_value:,.0f}",
                help="Total invoiced amount with GST"
            )
            
        with col5:
            payment_rate = (paid_invoices / total_invoices * 100) if total_invoices > 0 else 0
            st.metric(
                label="✅ Payment Rate",
                value=f"{payment_rate:.1f}%",
                delta=f"{paid_invoices}/{total_invoices}",
                help="Percentage of paid invoices"
            )
        
        st.markdown("---")
        
        # ================== WORK ORDERS OVERVIEW ==================
        if work_orders:
            st.markdown("### Work Orders Overview")
            
            # Professional Control Panel for Work Orders
            col1, col2, col3 = st.columns([2, 2, 2])
            with col1:
                wo_view_mode = st.selectbox(
                    "📋 Work Orders View",
                    options=["Executive Summary", "Detailed Analysis", "Category Breakdown"],
                    help="Choose the level of detail for work orders display"
                )
            
            with col2:
                # Category filtering
                all_wo_categories = []
                for wo in work_orders:
                    for item in wo.get('Items', []):
                        cat = item.get('Category', 'Others')
                        if cat not in all_wo_categories:
                            all_wo_categories.append(cat)
                
                if len(all_wo_categories) > 1:
                    selected_wo_categories = st.multiselect(
                        "🏷️ Filter Categories",
                        options=all_wo_categories,
                        default=all_wo_categories,
                        help="Select categories to display"
                    )
                else:
                    selected_wo_categories = all_wo_categories
            
            with col3:
                wo_sort_options = ["Contract Date", "Contract Value", "Work Order Value", "Item(s) Count"]
                wo_sort_by = st.selectbox(
                    "🔄 Sort By",
                    options=wo_sort_options,
                    help="Sort work orders by selected criteria"
                )
            
            # Filter and Sort Work Orders
            filtered_work_orders = []
            for wo in work_orders:
                wo_categories = [item.get('Category', 'Others') for item in wo.get('Items', [])]
                if any(cat in selected_wo_categories for cat in wo_categories):
                    filtered_work_orders.append(wo)
            
            # Sort work orders
            if wo_sort_by == "Contract Date":
                try:
                    filtered_work_orders = sorted(filtered_work_orders, 
                        key=lambda x: datetime.strptime(x.get('Contract Date', '01/01/2025'), "%d/%m/%Y"), 
                        reverse=True)
                except:
                    pass
            elif wo_sort_by == "Contract Value":
                filtered_work_orders = sorted(filtered_work_orders, 
                    key=lambda x: x.get('Total Contract Value (with GST)', 0), reverse=True)
            elif wo_sort_by == "Work Order Value":
                filtered_work_orders = sorted(filtered_work_orders, 
                    key=lambda x: x.get('Work-Order Value (with GST)', 0), reverse=True)
            elif wo_sort_by == "Item(s) Count":
                filtered_work_orders = sorted(filtered_work_orders, 
                    key=lambda x: x.get('Item(s) Count', 0), reverse=True)
            
            st.markdown("---")
            
            # Display Work Orders based on view mode
            if wo_view_mode == "Executive Summary":
                # Clean Executive Summary Table
                wo_summary_data = []
                for wo in filtered_work_orders:
                    wo_summary_data.append({
                        "Contract": wo.get('Contract Number', 'N/A'),
                        "Vendor": wo.get('Vendor', 'N/A'),
                        "Location": wo.get('Location', 'N/A'),
                        "Date": wo.get('Contract Date', 'N/A'),
                        "Items": wo.get('Item(s) Count', 0),
                        "Contract Value": f"₹{wo.get('Total Contract Value (with GST)', 0):,.0f}",
                        "WO Value": f"₹{wo.get('Work-Order Value (with GST)', 0):,.0f}",
                        "WO %": f"{wo.get('% Work-Order', 0):.1f}%"
                    })
                
                if wo_summary_data:
                    wo_summary_df = pd.DataFrame(wo_summary_data)
                    st.dataframe(
                        style_alternate_rows(wo_summary_df),
                        use_container_width=True,
                        hide_index=True,
                        height=min(400, len(wo_summary_data) * 35 + 50)
                    )
            
            elif wo_view_mode == "Detailed Analysis":
                # Comprehensive Analysis with Items
                for i, wo in enumerate(filtered_work_orders[:5]):  # Show top 5 for performance
                    with st.expander(
                        f"📋 {wo.get('Contract Number', 'Unknown')} - {wo.get('Vendor', 'Unknown')} (₹{wo.get('Work-Order Value (with GST)', 0):,.0f})",
                        expanded=(i == 0)
                    ):
                        # Work Order Summary
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Contract Value", f"₹{wo.get('Total Contract Value (with GST)', 0):,.0f}")
                        with col2:
                            st.metric("WO Value", f"₹{wo.get('Work-Order Value (with GST)', 0):,.0f}")
                        with col3:
                            st.metric("WO Percentage", f"{wo.get('% Work-Order', 0):.1f}%")
                        with col4:
                            st.metric("Item(s) Count", wo.get('Item(s) Count', 0))
                        
                        # Items Summary
                        items = wo.get('Items', [])
                        if items:
                            items_summary = []
                            for item in items:
                                items_summary.append({
                                    "Item": item.get('Item Name', 'N/A'),
                                    "Category": item.get('Category', 'N/A'),
                                    "Qty": item.get('Qty', 0),
                                    "Value": f"₹{item.get('₹ with GST', 0):,.0f}"
                                })
                            
                            items_df = pd.DataFrame(items_summary)
                            items_df_fy = add_financial_year_columns(items_df)
                            st.dataframe(style_alternate_rows(items_df_fy), use_container_width=True, hide_index=True)
                
                if len(filtered_work_orders) > 5:
                    st.info(f"Showing top 5 work orders. Total: {len(filtered_work_orders)} work orders available.")
            
            else:  # Category Breakdown
                # Category Analysis
                category_summary = {}
                for wo in filtered_work_orders:
                    for item in wo.get('Items', []):
                        category = item.get('Category', 'Others')
                        if category not in category_summary:
                            category_summary[category] = {
                                'count': 0,
                                'total_value': 0,
                                'contracts': set()
                            }
                        category_summary[category]['count'] += 1
                        category_summary[category]['total_value'] += item.get('₹ with GST', 0)
                        category_summary[category]['contracts'].add(wo.get('Contract Number', 'Unknown'))
                
                # Display category cards
                for category, data in category_summary.items():
                    with st.expander(
                        f"📦 {category} ({data['count']} items | ₹{data['total_value']:,.0f} | {len(data['contracts'])} contracts)",
                        expanded=True
                    ):
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Items", data['count'])
                        with col2:
                            st.metric("Total Value", f"₹{data['total_value']:,.0f}")
                        with col3:
                            st.metric("Contracts", len(data['contracts']))
            
            # Work Orders Footer Summary
            if filtered_work_orders:
                filtered_wo_value = sum(wo.get('Work-Order Value (with GST)', 0) for wo in filtered_work_orders)
                st.markdown("---")
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**Showing:** {len(filtered_work_orders)} of {len(work_orders)} work orders")
                with col2:
                    st.info(f"**Filtered Value:** ₹{filtered_wo_value:,.2f}")
        
        # ================== INVOICES OVERVIEW ==================
        if invoices:
            st.markdown("---")
            st.markdown("### Invoices Overview")
            
            # Professional Control Panel for Invoices
            col1, col2, col3 = st.columns([2, 2, 2])
            with col1:
                inv_view_mode = st.selectbox(
                    "🧾 Invoices View",
                    options=["Executive Summary", "Payment Analysis", "Status Breakdown"],
                    help="Choose the level of detail for invoices display"
                )
            
            with col2:
                # Payment status filtering
                payment_statuses = list(set([inv.get('Payment_Status', 'Pending') for inv in invoices]))
                selected_statuses = st.multiselect(
                    "💳 Payment Status",
                    options=payment_statuses,
                    default=payment_statuses,
                    help="Filter by payment status"
                )
            
            with col3:
                inv_sort_options = ["Invoice Date", "Invoice Value", "Payable Amount", "Contract Number"]
                inv_sort_by = st.selectbox(
                    "🔄 Sort By",
                    options=inv_sort_options,
                    help="Sort invoices by selected criteria"
                )
            
            # Filter and Sort Invoices
            filtered_invoices = [inv for inv in invoices if inv.get('Payment_Status', 'Pending') in selected_statuses]
            
            # Sort invoices
            if inv_sort_by == "Invoice Date":
                try:
                    filtered_invoices = sorted(filtered_invoices, 
                        key=lambda x: datetime.strptime(x.get('Date of Invoice', '01/01/2025'), "%d/%m/%Y"), 
                        reverse=True)
                except:
                    pass
            elif inv_sort_by == "Invoice Value":
                filtered_invoices = sorted(filtered_invoices, 
                    key=lambda x: x.get('Invoice Value', 0), reverse=True)
            elif inv_sort_by == "Payable Amount":
                filtered_invoices = sorted(filtered_invoices, 
                    key=lambda x: x.get('Payable Amount', 0), reverse=True)
            elif inv_sort_by == "Contract Number":
                filtered_invoices = sorted(filtered_invoices, 
                    key=lambda x: x.get('Contract Number', ''))
            
            st.markdown("---")
            
            # Display Invoices based on view mode
            if inv_view_mode == "Executive Summary":
                # Clean Executive Summary Table
                inv_summary_data = []
                for inv in filtered_invoices:
                    inv_summary_data.append({
                        "Invoice #": inv.get('Invoice Number', 'N/A'),
                        "Date": inv.get('Date of Invoice', 'N/A'),
                        "Contract": inv.get('Contract Number', 'N/A'),
                        "Item": inv.get('Item Name', 'N/A'),
                        "Category": inv.get('Category', 'N/A'),
                        "Invoice Value": f"₹{inv.get('Invoice Value', 0):,.0f}",
                        "Payable": f"₹{inv.get('Payable Amount', 0):,.0f}",
                        "Status": inv.get('Payment_Status', 'Pending')
                    })
                
                if inv_summary_data:
                    inv_summary_df = pd.DataFrame(inv_summary_data)
                    inv_summary_df_fy = add_financial_year_columns(inv_summary_df)
                    st.dataframe(
                        style_alternate_rows(inv_summary_df_fy),
                        use_container_width=True,
                        hide_index=True,
                        height=min(400, len(inv_summary_data) * 35 + 50)
                    )
            
            elif inv_view_mode == "Payment Analysis":
                # Payment Analysis with Financial Metrics
                payment_analysis = {}
                for inv in filtered_invoices:
                    status = inv.get('Payment_Status', 'Pending')
                    if status not in payment_analysis:
                        payment_analysis[status] = {
                            'count': 0,
                            'total_invoice_value': 0,
                            'total_payable': 0,
                            'total_ro_amount': 0
                        }
                    payment_analysis[status]['count'] += 1
                    payment_analysis[status]['total_invoice_value'] += inv.get('Invoice Value', 0)
                    payment_analysis[status]['total_payable'] += inv.get('Payable Amount', 0)
                    payment_analysis[status]['total_ro_amount'] += inv.get('Release Order Amount', 0)
                
                # Display payment status cards
                for status, data in payment_analysis.items():
                    status_color = "#22c55e" if status == "Paid" else "#f59e0b" if status == "Pending" else "#ef4444"
                    
                    with st.container():
                        st.markdown(f"""
                        <div style="background: {status_color}15; border-left: 4px solid {status_color}; padding: 1rem; border-radius: 8px; margin: 0.5rem 0;">
                        <strong>{status} Invoices ({data['count']})</strong>
                        </div>""", unsafe_allow_html=True)
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Invoice Value", f"₹{data['total_invoice_value']:,.0f}")
                        with col2:
                            st.metric("Payable Amount", f"₹{data['total_payable']:,.0f}")
                        with col3:
                            st.metric("RO Amount", f"₹{data['total_ro_amount']:,.0f}")
            
            else:  # Status Breakdown
                # Detailed status breakdown with individual invoices
                status_groups = {}
                for inv in filtered_invoices:
                    status = inv.get('Payment_Status', 'Pending')
                    if status not in status_groups:
                        status_groups[status] = []
                    status_groups[status].append(inv)
                
                for status, invs in status_groups.items():
                    status_color = "#22c55e" if status == "Paid" else "#f59e0b" if status == "Pending" else "#ef4444"
                    total_value = sum(inv.get('Payable Amount', 0) for inv in invs)
                    
                    with st.expander(
                        f"💳 {status} ({len(invs)} invoices | ₹{total_value:,.0f})",
                        expanded=(status == "Pending")
                    ):
                        status_data = []
                        for inv in invs:
                            status_data.append({
                                "Invoice": inv.get('Invoice Number', 'N/A'),
                                "Contract": inv.get('Contract Number', 'N/A'),
                                "Item": inv.get('Item Name', 'N/A')[:20] + "..." if len(inv.get('Item Name', '')) > 20 else inv.get('Item Name', 'N/A'),
                                "Payable": f"₹{inv.get('Payable Amount', 0):,.0f}",
                                "RO Date": inv.get('Date of RELEASE ORDER', 'N/A')
                            })
                        
                        if status_data:
                            status_df = pd.DataFrame(status_data)
                            status_df_fy = add_financial_year_columns(status_df)
                            st.dataframe(style_alternate_rows(status_df_fy), use_container_width=True, hide_index=True)
            
            # Invoices Footer Summary
            if filtered_invoices:
                filtered_inv_value = sum(inv.get('Payable Amount', 0) for inv in filtered_invoices)
                st.markdown("---")
                col1, col2 = st.columns(2)
                with col1:
                    st.info(f"**Showing:** {len(filtered_invoices)} of {len(invoices)} invoices")
                with col2:
                    st.info(f"**Filtered Value:** ₹{filtered_inv_value:,.2f}")