import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from components import style_alternate_rows, apply_css_styling
from utils import add_financial_year_columns


# --------- ANALYTICS ---------
def tab5_report():
    st.markdown("#### Financial Analytics & Insights")
    
    work_orders = st.session_state.get('work_orders', [])
    invoices = st.session_state.get('invoices', [])
    
    if not work_orders and not invoices:
        st.info("📊 No data available for analytics. Create work orders and invoices to see comprehensive insights.")
    else:
        # Analytics Navigation
        analytics_view = st.selectbox(
            "Select Analytics View:",
            options=[
                "📈 Financial Overview", 
                "📊 Category Analysis",
                "⏱️ Performance Metrics",
                "💰 Payment Analysis",
                "📅 Timeline Analysis",
                "🎯 Milestone Tracking"
            ]
        )
        
        if analytics_view == "📈 Financial Overview":
            st.markdown("### Financial Overview Dashboard")
            
            # Key Financial Metrics
            col1, col2, col3, col4 = st.columns(4)
            
            total_contracts = len(work_orders)
            total_contract_value = sum([wo.get('Total Contract Value (with GST)', 0) for wo in work_orders])
            total_invoices = len(invoices)
            total_invoice_value = sum([inv.get('Invoice Value', 0) for inv in invoices])
            
            with col1:
                st.metric("Total Contracts", f"{total_contracts:,}")
            with col2:
                st.metric("Contract Value", f"₹{total_contract_value:,.0f}")
            with col3:
                st.metric("Total Invoices", f"{total_invoices:,}")
            with col4:
                st.metric("Invoice Value", f"₹{total_invoice_value:,.0f}")
            
            # Revenue vs Claims Analysis
            st.markdown("#### Revenue vs Claims Analysis")
            col1, col2 = st.columns(2)
            
            with col1:
                total_claimed = sum([inv.get('Claimed Value', 0) for inv in invoices])
                total_payable = sum([inv.get('Payable Amount', 0) for inv in invoices])
                total_ld = sum([inv.get('LD Amount', 0) for inv in invoices])
                
                revenue_data = {
                    'Metric': ['Total Claimed', 'Total Payable', 'LD Deductions', 'Net Revenue'],
                    'Amount': [total_claimed, total_payable, total_ld, total_payable - total_ld],
                    'Formatted': [f"₹{total_claimed:,.2f}", f"₹{total_payable:,.2f}", 
                                f"₹{total_ld:,.2f}", f"₹{(total_payable - total_ld):,.2f}"]
                }
                
                revenue_df = pd.DataFrame(revenue_data)
                st.dataframe(style_alternate_rows(revenue_df[['Metric', 'Formatted']]), hide_index=True, use_container_width=True)
            
            with col2:
                # Payment Status Distribution
                payment_status_counts = {}
                for inv in invoices:
                    status = inv.get('Payment_Status', 'Pending')
                    payment_status_counts[status] = payment_status_counts.get(status, 0) + 1
                
                if payment_status_counts:
                    status_data = {
                        'Status': list(payment_status_counts.keys()),
                        'Count': list(payment_status_counts.values())
                    }
                    status_df = pd.DataFrame(status_data)
                    status_df_fy = add_financial_year_columns(status_df)
                    st.dataframe(style_alternate_rows(status_df_fy), hide_index=True, use_container_width=True)
        
        elif analytics_view == "📊 Category Analysis":
            st.markdown("### Category-wise Analysis")
            
            # Category distribution from work orders
            category_analysis = {}
            
            for wo in work_orders:
                for item in wo.get('Items', []):
                    category = item.get('Category', 'Others')
                    if category not in category_analysis:
                        category_analysis[category] = {
                            'wo_count': 0,
                            'wo_value': 0,
                            'item_count': 0,
                            'inv_count': 0,
                            'inv_value': 0
                        }
                    
                    category_analysis[category]['wo_count'] += 1
                    category_analysis[category]['wo_value'] += item.get('₹ with GST', 0)
                    category_analysis[category]['item_count'] += item.get('Qty', 0)
            
            # Add invoice data
            for inv in invoices:
                category = inv.get('Category', 'Others')
                if category in category_analysis:
                    category_analysis[category]['inv_count'] += 1
                    category_analysis[category]['inv_value'] += inv.get('Payable Amount', 0)
            
            # Create category analysis table
            if category_analysis:
                category_data = []
                for category, data in category_analysis.items():
                    category_data.append({
                        'Category': category,
                        'WO Items': data['wo_count'],
                        'WO Value': f"₹{data['wo_value']:,.2f}",
                        'Total Items': data['item_count'],
                        'Invoices': data['inv_count'],
                        'Invoice Value': f"₹{data['inv_value']:,.2f}",
                        'Utilization %': f"{(data['inv_value'] / data['wo_value'] * 100):.1f}%" if data['wo_value'] > 0 else "0%"
                    })
                
                category_df = pd.DataFrame(category_data)
                category_df_fy = add_financial_year_columns(category_df)
                st.dataframe(style_alternate_rows(category_df_fy), hide_index=True, use_container_width=True)
                
                # Top categories by value
                st.markdown("#### Top Categories by Value")
                sorted_categories = sorted(category_analysis.items(), 
                                         key=lambda x: x[1]['wo_value'], reverse=True)[:5]
                
                for i, (category, data) in enumerate(sorted_categories, 1):
                    st.markdown(f"{i}. **{category}**: ₹{data['wo_value']:,.2f} ({data['wo_count']} items)")
        
        elif analytics_view == "⏱️ Performance Metrics":
            st.markdown("### Performance Metrics")
            
            # Calculate performance metrics
            if invoices:
                # Payment processing time analysis
                processing_times = []
                for inv in invoices:
                    submit_date = inv.get('Date of Invoice SUBMISSION', '')
                    ro_date = inv.get('Date of RELEASE ORDER', '')
                    
                    if submit_date and ro_date:
                        try:
                            submit_dt = datetime.strptime(submit_date, "%d/%m/%Y")
                            ro_dt = datetime.strptime(ro_date, "%d/%m/%Y")
                            days_diff = (ro_dt - submit_dt).days
                            processing_times.append(days_diff)
                        except:
                            pass
                
                if processing_times:
                    avg_processing = sum(processing_times) / len(processing_times)
                    min_processing = min(processing_times)
                    max_processing = max(processing_times)
                    
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Avg Processing Time", f"{avg_processing:.1f} days")
                    with col2:
                        st.metric("Fastest Processing", f"{min_processing} days")
                    with col3:
                        st.metric("Slowest Processing", f"{max_processing} days")
                
                # Efficiency metrics
                st.markdown("#### Efficiency Metrics")
                
                total_admissible = sum([inv.get('Admissible Amount', 0) for inv in invoices])
                total_claimed = sum([inv.get('Claimed Value', 0) for inv in invoices])
                total_payable = sum([inv.get('Payable Amount', 0) for inv in invoices])
                
                claim_efficiency = (total_claimed / total_admissible * 100) if total_admissible > 0 else 0
                approval_rate = (total_payable / total_claimed * 100) if total_claimed > 0 else 0
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Claim Efficiency", f"{claim_efficiency:.1f}%", 
                             help="Percentage of admissible amount claimed")
                with col2:
                    st.metric("Approval Rate", f"{approval_rate:.1f}%",
                             help="Percentage of claimed amount approved")

    st.markdown("#### Reports & Data Export")
    
    if not st.session_state.get('work_orders') and not st.session_state.get('invoices'):
        st.info("No data available for reports. Create work orders and invoices first.")
    else:
        report_type = st.selectbox(
            "Select Report Type:",
            options=[
                "📋 Complete Work Orders Report",
                "🧾 Complete Invoices Report", 
                "💰 Financial Summary Report",
                "📊 Category Analysis Report",
                "⏱️ Payment Status Report",
                "📈 Performance Metrics Report",
                "🔍 Custom Filtered Report"
            ]
        )
        
        col1, col2 = st.columns([3, 1])
        
        with col2:
            export_format = st.selectbox("Export Format:", ["CSV", "Excel"])
            
        with col1:
            if st.button("📥 Generate & Download Report", type="primary", use_container_width=True):
                if report_type == "📋 Complete Work Orders Report":
                    # Generate comprehensive work orders report
                    if st.session_state.get('work_orders'):
                        wo_report_data = []
                        for wo in st.session_state['work_orders']:
                            base_data = {
                                'Contract Number': wo.get('Contract Number', ''),
                                'Vendor': wo.get('Vendor', ''),
                                'Location': wo.get('Location', ''),
                                'Contract Date': wo.get('Contract Date', ''),
                                'Contract Value': wo.get('Contract Value', 0),
                                'GST (%)': wo.get('GST (%)', 0),
                                'Total Contract Value (with GST)': wo.get('Total Contract Value (with GST)', 0),
                                'Work-Order Number': wo.get('Work-Order Number', ''),
                                '% Work-Order': wo.get('% Work-Order', 0),
                                'Work-Order Value (with GST)': wo.get('Work-Order Value (with GST)', 0),
                                'Sub-Contract Number': wo.get('Sub-Contract Number', ''),
                                'Item(s) Count': wo.get('Item(s) Count', 0),
                                'Created Date': wo.get('Created', '')
                            }
                            
                            items = wo.get('Items', [])
                            if items:
                                for item in items:
                                    item_data = base_data.copy()
                                    item_data.update({
                                        'Item Name': item.get('Item Name', ''),
                                        'Category': item.get('Category', ''),
                                        'Item Location': item.get('Item Location', ''),
                                        'Quantity': item.get('Qty', 0),
                                        'Value per Item': item.get('Value per Item', 0),
                                        'Item Total (with GST)': item.get('₹ with GST', 0),
                                        'Remark': item.get('Remark', ''),
                                        
                                        # Category-specific fields
                                        'Warranty Duration (Months)': item.get('Warranty Duration (Months)', ''),
                                        'Warranty %': item.get('% Warranty', ''),
                                        'AMC Duration (Months)': item.get('AMC Duration (Months)', ''),
                                        'AMC %': item.get('% AMC', ''),
                                        'Support Duration (Months)': item.get('Support Duration (Months)', ''),
                                        'Staff Duration (Months)': item.get('Staff Duration (Months)', ''),
                                        'Additional Remark': item.get('Additional Remark', '')
                                    })
                                    wo_report_data.append(item_data)
                            else:
                                wo_report_data.append(base_data)
                        
                        # Create and download report
                        df_report = pd.DataFrame(wo_report_data)
                        df_report_fy = add_financial_year_columns(df_report)
                        
                        if export_format == "CSV":
                            csv_data = df_report_fy.to_csv(index=False)
                            st.download_button(
                                label="📥 Download Work Orders CSV",
                                data=csv_data,
                                file_name=f"work_orders_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                        else:
                            # Excel export (requires openpyxl)
                            from io import BytesIO
                            output = BytesIO()
                            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                                df_report_fy.to_excel(writer, sheet_name='Work Orders', index=False)
                            
                            st.download_button(
                                label="📥 Download Work Orders Excel",
                                data=output.getvalue(),
                                file_name=f"work_orders_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                        
                        st.success(f"✅ Work Orders report generated with {len(wo_report_data)} rows!")
                        st.dataframe(style_alternate_rows(df_report_fy.head()), use_container_width=True)
                
                elif report_type == "🧾 Complete Invoices Report":
                    # Generate comprehensive invoices report
                    if st.session_state.get('invoices'):
                        invoices_report_data = []
                        for invoice in st.session_state['invoices']:
                            invoice_data = {
                                # Basic Information
                                'Invoice Number': invoice.get('Invoice Number', ''),
                                'Date of Invoice': invoice.get('Date of Invoice', ''),
                                'Invoice Location': invoice.get('Invoice Location', ''),
                                'Contract Number': invoice.get('Contract Number', ''),
                                'Work-Order Number': invoice.get('Work-Order Number', ''),
                                'Sub-Contract Number': invoice.get('Sub-Contract Number', ''),
                                'Vendor': invoice.get('Vendor', ''),
                                
                                # Financial Information
                                'Invoice Value': invoice.get('Invoice Value', 0),
                                'Invoice GST (%)': invoice.get('Invoice GST', 0),
                                'Admissible Amount': invoice.get('Admissible Amount', 0),
                                'PQP/Planned Claim': invoice.get('PQP/ Planned Claim', 0),
                                'Claimed Value': invoice.get('Claimed Value', 0),
                                'Liquidity Damage (%)': invoice.get('Liquidity Damage (%)', 0),
                                'LD Amount': invoice.get('LD Amount', 0),
                                'Payable Amount': invoice.get('Payable Amount', 0),
                                'Payable (With GST)': invoice.get('Payable (With GST)', 0),
                                
                                # Item Information
                                'Item Name': invoice.get('Item Name', ''),
                                'Category': invoice.get('Category', ''),
                                'Item Location': invoice.get('Item Location', ''),
                                'Quantity': invoice.get('Quantity', 0),
                                'Value per Item': invoice.get('Value per Item', 0),
                                
                                # Process Tracking
                                'Date of Submission': invoice.get('Date of Invoice SUBMISSION', ''),
                                'Date Received at TMD': invoice.get('Date of Invoice RECEIVED at TMD', ''),
                                'Artifacts Receiving Date': invoice.get('Complete ARTIFACTS Receiving Date', ''),
                                'Release Order Number': invoice.get('Release Order Number', ''),
                                'Release Order Amount': invoice.get('Release Order Amount', 0),
                                'Date of Release Order': invoice.get('Date of RELEASE ORDER', ''),
                                'Payment Status': invoice.get('Payment_Status', 'Pending'),
                                
                                # Category-specific fields
                                'Delivery (%)': invoice.get('Delivery (%)', 0),
                                'UAT Submission (%)': invoice.get('Power ON / UAT Submission (%)', 0),
                                'UAT Completion (%)': invoice.get('UAT Completion (%)', 0),
                                'Warranty (%)': invoice.get('Warranty (%)', 0),
                                'Warranty Duration (Months)': invoice.get('Warranty Duration (Months)', 0),
                                'Warranty Claiming Period': invoice.get('Warranty Claiming Period', ''),
                                'AMC (%)': invoice.get('AMC (%)', 0),
                                'AMC Duration (Months)': invoice.get('AMC Duration (Months)', 0),
                                'AMC Claiming Period': invoice.get('AMC Claiming Period', ''),
                                'AMC Start Date': invoice.get('AMC Start Date', ''),
                                
                                # Metadata
                                'Created Date': invoice.get('Created', ''),
                                'Days Between RO & Receive': invoice.get('Days_Between_RO_Receive', ''),
                                'Payment Remarks': invoice.get('Payment_Remarks', '')
                            }
                            invoices_report_data.append(invoice_data)
                        
                        # Create and download report
                        df_report = pd.DataFrame(invoices_report_data)
                        df_report_fy = add_financial_year_columns(df_report)
                        
                        if export_format == "CSV":
                            csv_data = df_report_fy.to_csv(index=False)
                            st.download_button(
                                label="📥 Download Invoices CSV",
                                data=csv_data,
                                file_name=f"invoices_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                        else:
                            from io import BytesIO
                            output = BytesIO()
                            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                                df_report_fy.to_excel(writer, sheet_name='Invoices', index=False)
                            
                            st.download_button(
                                label="📥 Download Invoices Excel",
                                data=output.getvalue(),
                                file_name=f"invoices_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                            )
                        
                        st.success(f"✅ Invoices report generated with {len(invoices_report_data)} rows!")
                        st.dataframe(style_alternate_rows(df_report_fy.head()), use_container_width=True)
                
                elif report_type == "💰 Financial Summary Report":
                    # Generate financial summary report
                    financial_data = []
                    
                    # Work Orders Summary
                    if st.session_state.get('work_orders'):
                        for wo in st.session_state['work_orders']:
                            financial_data.append({
                                'Type': 'Work Order',
                                'Reference': wo.get('Work-Order Number', ''),
                                'Contract Number': wo.get('Contract Number', ''),
                                'Vendor': wo.get('Vendor', ''),
                                'Contract Value': wo.get('Contract Value', 0),
                                'GST (%)': wo.get('GST (%)', 0),
                                'Total Value (with GST)': wo.get('Total Contract Value (with GST)', 0),
                                'Work Order Value': wo.get('Work-Order Value (with GST)', 0),
                                'Item(s) Count': wo.get('Item(s) Count', 0),
                                'Date': wo.get('Contract Date', ''),
                                'Status': 'Active'
                            })
                    
                    # Invoices Summary
                    if st.session_state.get('invoices'):
                        for invoice in st.session_state['invoices']:
                            financial_data.append({
                                'Type': 'Invoice',
                                'Reference': invoice.get('Invoice Number', ''),
                                'Contract Number': invoice.get('Contract Number', ''),
                                'Vendor': invoice.get('Vendor', ''),
                                'Contract Value': invoice.get('Invoice Value', 0),
                                'GST (%)': invoice.get('Invoice GST', 0),
                                'Total Value (with GST)': invoice.get('Payable (With GST)', 0),
                                'Work Order Value': invoice.get('Admissible Amount', 0),
                                'Item(s) Count': 1,
                                'Date': invoice.get('Date of Invoice', ''),
                                'Status': invoice.get('Payment_Status', 'Pending')
                            })
                    
                    if financial_data:
                        df_financial = pd.DataFrame(financial_data)
                        
                        if export_format == "CSV":
                            csv_data = df_financial.to_csv(index=False)
                            st.download_button(
                                label="📥 Download Financial Summary CSV",
                                data=csv_data,
                                file_name=f"financial_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                        
                        st.success(f"✅ Financial summary generated with {len(financial_data)} entries!")
                        st.dataframe(style_alternate_rows(df_financial.head()), use_container_width=True)
                
                
        st.markdown("---")
        st.markdown("#### Quick Data Overview")
        
        # Show summary stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            wo_count = len(st.session_state.get('work_orders', []))
            st.metric("Work Orders", wo_count)
            
        with col2:
            inv_count = len(st.session_state.get('invoices', []))
            st.metric("Invoices", inv_count)
            
        with col3:
            total_contract_value = sum([wo.get('Total Contract Value (with GST)', 0) for wo in st.session_state.get('work_orders', [])])
            st.metric("Total Contract Value", f"₹{total_contract_value:,.0f}")
            
        with col4:
            total_payable = sum([inv.get('Payable Amount', 0) for inv in st.session_state.get('invoices', [])])
            st.metric("Total Payable", f"₹{total_payable:,.0f}")