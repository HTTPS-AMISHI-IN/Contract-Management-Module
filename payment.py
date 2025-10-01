import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
from utils import generate_warranty_milestones, generate_amc_milestones, add_financial_year_columns
from components import style_alternate_rows, apply_css_styling


# --------- PAYMENT SCHEDULE ---------
def tab4_payment():
    st.markdown("#### Payment Schedule & Milestone Tracking")
    
    if not st.session_state.get('invoices'):
        st.info("No invoices available. Create invoices first to see payment schedules.")
    else:
        # Tab selection for different schedule views
        schedule_type = st.radio(
            "Schedule View:",
            options=["📅 Upcoming Payments", "⏰ Overdue Payments", "✅ Completed Payments", "📊 Payment Calendar"],
            horizontal=True
        )
        
        invoices = st.session_state['invoices']
        current_date = datetime.now().date()
        
        if schedule_type == "📅 Upcoming Payments":
            st.markdown("### Upcoming Payment Schedule")
            
            upcoming_payments = []
            for invoice in invoices:
                if invoice.get('Payment_Status', 'Pending') == 'Pending':
                    category = invoice.get('Category', '')
                    
                    # Extract payment milestones based on category
                    if category in ['Hardware', 'Hardware (+ AMC)']:
                        # Warranty milestones
                        warranty_period = invoice.get('Warranty Claiming Period', 'Annually')
                        warranty_duration = invoice.get('Warranty Duration (Months)', 36)
                        warranty_amount = invoice.get('Warranty Amount', 0)
                        
                        if warranty_amount > 0:
                            warranty_milestones = generate_warranty_milestones(
                                warranty_period, warranty_duration, 
                                invoice.get('Warranty (%)', 0), warranty_amount
                            )
                            for milestone, amount in warranty_milestones:
                                upcoming_payments.append({
                                    'Invoice': invoice.get('Invoice Number', ''),
                                    'Contract': invoice.get('Contract Number', ''),
                                    'Milestone': milestone,
                                    'Amount': amount,
                                    'Due Date': 'TBD',  # You can calculate based on contract dates
                                    'Category': category,
                                    'Status': 'Pending'
                                })
                    
                    elif category in ['AMC', 'Hardware (+ AMC)']:
                        # AMC milestones
                        amc_period = invoice.get('AMC Claiming Period', 'Quarterly')
                        amc_duration = invoice.get('AMC Duration (Months)', 48)
                        amc_amount = invoice.get('AMC Amount', 0)
                        
                        if amc_amount > 0:
                            amc_milestones = generate_amc_milestones(
                                amc_period, amc_duration, 
                                invoice.get('AMC (%)', 0), amc_amount
                            )
                            for milestone, amount in amc_milestones:
                                upcoming_payments.append({
                                    'Invoice': invoice.get('Invoice Number', ''),
                                    'Contract': invoice.get('Contract Number', ''),
                                    'Milestone': milestone,
                                    'Amount': amount,
                                    'Due Date': 'TBD',
                                    'Category': category,
                                    'Status': 'Pending'
                                })
            
            if upcoming_payments:
                upcoming_df = pd.DataFrame(upcoming_payments)
                upcoming_df['Amount'] = upcoming_df['Amount'].apply(lambda x: f"₹{x:,.2f}")
                st.dataframe(style_alternate_rows(upcoming_df), use_container_width=True, hide_index=True)
                
                # Summary metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Upcoming Payments", len(upcoming_payments))
                with col2:
                    try:
                        total_upcoming = 0.0
                        for p in upcoming_payments:
                            amount_str = ""
                            if 'Amount' in p:
                                amount_str = str(p['Amount'])
                            elif 'Payable Amount' in p:
                                amount_str = str(p['Payable Amount'])
                            elif 'Invoice Value' in p:
                                amount_str = str(p['Invoice Value'])
                            elif 'Release Order Amount' in p:
                                amount_str = str(p['Release Order Amount'])
                            else:
                                continue
                            if amount_str:
                                clean_amount = amount_str.replace('₹', '').replace(',', '').strip()
                                if clean_amount:
                                    try:
                                        total_upcoming += float(clean_amount)
                                    except ValueError:
                                        continue

                    except Exception as e:
                        st.error(f"Error calculating upcoming payments: {str(e)}")
                        total_upcoming = 0.0
                        
                    st.metric("Total Amount", f"₹{total_upcoming:,.2f}")
                    with col3:
                        unique_contracts = len(set([p['Contract'] for p in upcoming_payments]))
                        st.metric("Contracts", unique_contracts)
            else:
                st.info("No upcoming payments found.")
        
        elif schedule_type == "⏰ Overdue Payments":
            st.markdown("### Overdue Payments")
            
            overdue_payments = []
            for invoice in invoices:
                ro_date = invoice.get('Date of RELEASE ORDER', '')
                if ro_date and invoice.get('Payment_Status', 'Pending') == 'Pending':
                    try:
                        ro_date_obj = datetime.strptime(ro_date, "%d/%m/%Y").date()
                        days_overdue = (current_date - ro_date_obj).days
                        
                        if days_overdue > 30:  # Consider overdue after 30 days
                            overdue_payments.append({
                                'Invoice': invoice.get('Invoice Number', ''),
                                'Contract': invoice.get('Contract Number', ''),
                                'RO Date': ro_date,
                                'Days Overdue': days_overdue,
                                'RO Amount': f"₹{invoice.get('Release Order Amount', 0):,.2f}",
                                'Category': invoice.get('Category', ''),
                                'Vendor': invoice.get('Vendor', '')
                            })
                    except:
                        pass
            
            if overdue_payments:
                overdue_df = pd.DataFrame(overdue_payments)
                st.dataframe(style_alternate_rows(overdue_df), use_container_width=True, hide_index=True)
                
                # Alert for critical overdue
                critical_overdue = [p for p in overdue_payments if p['Days Overdue'] > 90]
                if critical_overdue:
                    st.error(f"🚨 {len(critical_overdue)} payments are critically overdue (>90 days)")
            else:
                st.success("✅ No overdue payments found.")
        
        elif schedule_type == "✅ Completed Payments":
            st.markdown("### Completed Payments")
            
            completed_payments = []
            for invoice in invoices:
                if invoice.get('Payment_Status', 'Pending') == 'Paid':
                    completed_payments.append({
                        'Invoice': invoice.get('Invoice Number', ''),
                        'Contract': invoice.get('Contract Number', ''),
                        'RO Number': invoice.get('Release Order Number', ''),
                        'RO Date': invoice.get('Date of RELEASE ORDER', ''),
                        'Amount Paid': f"₹{invoice.get('Release Order Amount', 0):,.2f}",
                        'Category': invoice.get('Category', ''),
                        'Vendor': invoice.get('Vendor', '')
                    })
            
            if completed_payments:
                completed_df = pd.DataFrame(completed_payments)
                completed_df_fy = add_financial_year_columns(completed_df)
                st.dataframe(style_alternate_rows(completed_df_fy), use_container_width=True, hide_index=True)
                
                total_paid = sum([invoice.get('Release Order Amount', 0) for invoice in invoices if invoice.get('Payment_Status') == 'Paid'])
                st.success(f"💰 Total Payments Completed: ₹{total_paid:,.2f}")
            else:
                st.info("No completed payments found.")
        
        else:  # Payment Calendar
            st.markdown("### Payment Calendar View")
            
            # Monthly payment summary
            monthly_payments = {}
            for invoice in invoices:
                ro_date = invoice.get('Date of RELEASE ORDER', '')
                if ro_date:
                    try:
                        ro_date_obj = datetime.strptime(ro_date, "%d/%m/%Y").date()
                        month_key = ro_date_obj.strftime("%Y-%m")
                        
                        if month_key not in monthly_payments:
                            monthly_payments[month_key] = {'count': 0, 'amount': 0}
                        
                        monthly_payments[month_key]['count'] += 1
                        monthly_payments[month_key]['amount'] += invoice.get('Release Order Amount', 0)
                    except:
                        pass
            
            if monthly_payments:
                calendar_data = []
                for month, data in sorted(monthly_payments.items()):
                    calendar_data.append({
                        'Month': datetime.strptime(month, "%Y-%m").strftime("%B %Y"),
                        'Payments Count': data['count'],
                        'Total Amount': f"₹{data['amount']:,.2f}"
                    })
                
                calendar_df = pd.DataFrame(calendar_data)
                st.dataframe(style_alternate_rows(calendar_df), use_container_width=True, hide_index=True)
            else:
                st.info("No payment calendar data available.")