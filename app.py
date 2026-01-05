import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="ConnectUAE Dashboard",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        padding: 0rem 1rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .insight-box {
        background-color: #f0f4ff;
        border-left: 4px solid #667eea;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# Data loading and cleaning functions
@st.cache_data
def load_and_clean_data():
    """Load and clean all datasets"""
    try:
        # Load data
        subscribers = pd.read_csv('subscribers.csv')
        usage = pd.read_csv('usage_records.csv')
        billing = pd.read_csv('billing.csv')
        tickets = pd.read_csv('tickets.csv')
        outages = pd.read_csv('network_outages.csv')
        
        # Clean Subscribers
        subscribers = subscribers.drop_duplicates(subset=['subscriber_id'], keep='first')
        subscribers['plan_type'] = subscribers['plan_type'].str.lower().str.replace('-', '').str.strip()
        subscribers['plan_type'] = subscribers['plan_type'].replace({'prepaid': 'prepaid', 'postpaid': 'postpaid'})
        subscribers['city'] = subscribers['city'].str.replace('-', ' ').str.replace('AD', 'Abu Dhabi')
        subscribers['city'] = subscribers['city'].str.replace('AbuDhabi', 'Abu Dhabi')
        subscribers['activation_date'] = pd.to_datetime(subscribers['activation_date'])
        
        # Calculate tenure
        subscribers['tenure_days'] = (datetime.today() - subscribers['activation_date']).dt.days
        subscribers['tenure_years'] = subscribers['tenure_days'] / 365.25
        
        # Service Tier Classification
        def classify_tier(row):
            if (row['plan_type'] == 'postpaid' and row['plan_name'] == 'Unlimited') or row['tenure_years'] > 3:
                return 'Priority 1 (Critical)'
            elif (row['plan_type'] == 'postpaid' and row['plan_name'] == 'Premium') or row['tenure_years'] > 1:
                return 'Priority 2 (High)'
            elif row['plan_type'] == 'postpaid':
                return 'Priority 3 (Standard)'
            else:
                return 'Priority 4 (Basic)'
        
        subscribers['service_tier'] = subscribers.apply(classify_tier, axis=1)
        
        # Clean Usage
        usage['usage_date'] = pd.to_datetime(usage['usage_date'])
        usage['data_usage_gb'] = usage['data_usage_gb'].fillna(usage.groupby('subscriber_id')['data_usage_gb'].transform('mean'))
        usage['data_usage_gb'] = usage['data_usage_gb'].fillna(0)
        usage.loc[usage['data_usage_gb'] > 100, 'data_usage_gb'] = 100
        
        # Clean Billing
        billing = billing.drop_duplicates(subset=['bill_id'], keep='first')
        billing['billing_month'] = pd.to_datetime(billing['billing_month'])
        billing['payment_date'] = pd.to_datetime(billing['payment_date'], errors='coerce')
        billing = billing[billing['bill_amount'] > 0]
        billing.loc[billing['bill_amount'] > 2000, 'bill_amount'] = 2000
        
        # Clean Tickets
        tickets = tickets.drop_duplicates(subset=['ticket_id'], keep='first')
        tickets['ticket_date'] = pd.to_datetime(tickets['ticket_date'])
        tickets['resolution_date'] = pd.to_datetime(tickets['resolution_date'], errors='coerce')
        tickets['status'] = tickets['status'].str.lower().str.strip()
        tickets['status'] = tickets['status'].replace({'resolved': 'resolved', 'closed': 'resolved'})
        
        # Fix impossible resolution dates
        tickets.loc[tickets['resolution_date'] < tickets['ticket_date'], 'resolution_date'] = pd.NaT
        
        # Calculate resolution time in hours
        tickets['resolution_time_hours'] = (tickets['resolution_date'] - tickets['ticket_date']).dt.total_seconds() / 3600
        
        # SLA compliance
        tickets['sla_compliant'] = tickets['resolution_time_hours'] <= tickets['sla_target_hours']
        
        # Clean Outages
        outages['outage_date'] = pd.to_datetime(outages['outage_date'])
        outages['outage_start_time'] = pd.to_datetime(outages['outage_start_time'])
        outages['outage_end_time'] = pd.to_datetime(outages['outage_end_time'])
        
        # Calculate duration where missing
        mask = outages['outage_duration_mins'].isna()
        outages.loc[mask, 'outage_duration_mins'] = (
            outages.loc[mask, 'outage_end_time'] - outages.loc[mask, 'outage_start_time']
        ).dt.total_seconds() / 60
        
        return subscribers, usage, billing, tickets, outages
    
    except FileNotFoundError as e:
        st.error(f"⚠️ Data files not found. Please ensure all CSV files are in the same directory as app.py")
        st.stop()

# Load data
subscribers, usage, billing, tickets, outages = load_and_clean_data()

# Sidebar filters
st.sidebar.title("🎛️ Filters")

# Date range filter
min_date = tickets['ticket_date'].min().date()
max_date = tickets['ticket_date'].max().date()
date_range = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# City filter
cities = ['All'] + sorted(subscribers['city'].unique().tolist())
selected_cities = st.sidebar.multiselect("City", cities, default=['All'])

# Plan Type filter
plan_types = ['All'] + sorted(subscribers['plan_type'].unique().tolist())
selected_plan_types = st.sidebar.multiselect("Plan Type", plan_types, default=['All'])

# Plan Name filter
plan_names = ['All'] + sorted(subscribers['plan_name'].unique().tolist())
selected_plan_names = st.sidebar.multiselect("Plan Name", plan_names, default=['All'])

# Ticket Category filter
ticket_categories = ['All'] + sorted(tickets['ticket_category'].unique().tolist())
selected_categories = st.sidebar.multiselect("Ticket Category", ticket_categories, default=['All'])

# Subscriber Status filter
statuses = ['All'] + sorted(subscribers['status'].unique().tolist())
selected_statuses = st.sidebar.multiselect("Subscriber Status", statuses, default=['All'])

# Apply filters
if 'All' not in selected_cities:
    subscribers = subscribers[subscribers['city'].isin(selected_cities)]
if 'All' not in selected_plan_types:
    subscribers = subscribers[subscribers['plan_type'].isin(selected_plan_types)]
if 'All' not in selected_plan_names:
    subscribers = subscribers[subscribers['plan_name'].isin(selected_plan_names)]
if 'All' not in selected_statuses:
    subscribers = subscribers[subscribers['status'].isin(selected_statuses)]

# Filter related data
filtered_sub_ids = subscribers['subscriber_id'].unique()
usage = usage[usage['subscriber_id'].isin(filtered_sub_ids)]
billing = billing[billing['subscriber_id'].isin(filtered_sub_ids)]
tickets_filtered = tickets[tickets['subscriber_id'].isin(filtered_sub_ids)]

# Date filter for tickets and billing
if len(date_range) == 2:
    start_date, end_date = date_range
    tickets_filtered = tickets_filtered[
        (tickets_filtered['ticket_date'].dt.date >= start_date) &
        (tickets_filtered['ticket_date'].dt.date <= end_date)
    ]
    billing = billing[
        (billing['billing_month'].dt.date >= start_date) &
        (billing['billing_month'].dt.date <= end_date)
    ]

# Category filter
if 'All' not in selected_categories:
    tickets_filtered = tickets_filtered[tickets_filtered['ticket_category'].isin(selected_categories)]

# Main title
st.title("📱 ConnectUAE - Revenue & Service Operations Dashboard")

# View toggle
view_mode = st.radio(
    "Select View",
    options=["Executive View", "Manager View"],
    horizontal=True,
    label_visibility="collapsed"
)

st.markdown("---")

# ==================== EXECUTIVE VIEW ====================
if view_mode == "Executive View":
    st.header("👔 Executive View")
    
    # Calculate KPIs
    total_revenue = billing['bill_amount'].sum()
    active_subscribers = len(subscribers[subscribers['status'] == 'Active'])
    arpu = total_revenue / active_subscribers if active_subscribers > 0 else 0
    
    # Retention ratio (simplified: active / total)
    total_subs = len(subscribers)
    retention_ratio = (active_subscribers / total_subs * 100) if total_subs > 0 else 0
    
    overdue_revenue = billing[billing['payment_status'] == 'Overdue']['bill_amount'].sum()
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("💰 Total Revenue", f"AED {total_revenue:,.0f}")
    
    with col2:
        st.metric("📊 ARPU", f"AED {arpu:,.0f}")
    
    with col3:
        st.metric("🔄 Retention Ratio", f"{retention_ratio:.1f}%")
    
    with col4:
        st.metric("⚠️ Overdue Revenue", f"AED {overdue_revenue:,.0f}")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Monthly ARPU Trend
        st.subheader("📈 Monthly ARPU Trend")
        billing['month'] = billing['billing_month'].dt.to_period('M').astype(str)
        monthly_revenue = billing.groupby('month')['bill_amount'].sum().reset_index()
        
        # Get active subscribers per month (approximation)
        monthly_arpu = monthly_revenue.copy()
        monthly_arpu['arpu'] = monthly_arpu['bill_amount'] / active_subscribers
        
        fig = px.line(monthly_arpu, x='month', y='arpu', markers=True)
        fig.update_layout(xaxis_title="Month", yaxis_title="ARPU (AED)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Revenue by Plan Type by Month
        st.subheader("📊 Revenue by Plan Type")
        billing_with_plan = billing.merge(
            subscribers[['subscriber_id', 'plan_type']], 
            on='subscriber_id', 
            how='left'
        )
        revenue_by_plan = billing_with_plan.groupby(['month', 'plan_type'])['bill_amount'].sum().reset_index()
        
        fig = px.bar(revenue_by_plan, x='month', y='bill_amount', color='plan_type', barmode='stack')
        fig.update_layout(xaxis_title="Month", yaxis_title="Revenue (AED)", legend_title="Plan Type")
        st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        # Revenue by City
        st.subheader("🌆 Revenue by City")
        billing_with_city = billing.merge(
            subscribers[['subscriber_id', 'city']], 
            on='subscriber_id', 
            how='left'
        )
        revenue_by_city = billing_with_city.groupby('city')['bill_amount'].sum().sort_values(ascending=True).reset_index()
        
        fig = px.bar(revenue_by_city, x='bill_amount', y='city', orientation='h')
        fig.update_layout(xaxis_title="Revenue (AED)", yaxis_title="City", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        # Payment Status Distribution
        st.subheader("💳 Payment Status Distribution")
        payment_dist = billing['payment_status'].value_counts().reset_index()
        payment_dist.columns = ['status', 'count']
        
        fig = px.pie(payment_dist, values='count', names='status', hole=0.4)
        st.plotly_chart(fig, use_container_width=True)
    
    # Insights Box
    st.markdown("### 💡 Key Insights")
    
    # Calculate insights
    prepaid_revenue = billing_with_plan[billing_with_plan['plan_type'] == 'prepaid']['bill_amount'].sum()
    postpaid_revenue = billing_with_plan[billing_with_plan['plan_type'] == 'postpaid']['bill_amount'].sum()
    postpaid_pct = (postpaid_revenue / total_revenue * 100) if total_revenue > 0 else 0
    
    top_city = revenue_by_city.iloc[-1]['city'] if len(revenue_by_city) > 0 else "N/A"
    top_city_revenue = revenue_by_city.iloc[-1]['bill_amount'] if len(revenue_by_city) > 0 else 0
    
    overdue_by_city = billing_with_city[billing_with_city['payment_status'] == 'Overdue'].groupby('city')['bill_amount'].sum().sort_values(ascending=False)
    worst_city = overdue_by_city.index[0] if len(overdue_by_city) > 0 else "N/A"
    
    total_credits = billing['credit_adjustment'].sum()
    
    insight_text = f"""
    <div class="insight-box">
    <strong>Revenue Analysis:</strong><br>
    • ARPU is AED {arpu:,.0f}, with {postpaid_pct:.1f}% from Postpaid plans<br>
    • Retention ratio is {retention_ratio:.1f}%<br>
    • AED {overdue_revenue:,.0f} is at risk from overdue accounts in {worst_city}<br>
    • {top_city} is the top revenue contributor with AED {top_city_revenue:,.0f}<br>
    • Total credit adjustments issued: AED {total_credits:,.0f}
    </div>
    """
    st.markdown(insight_text, unsafe_allow_html=True)
    
    # Service Tier Analysis
    st.markdown("### 🎯 Service Tier Classification")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Tier Distribution")
        tier_dist = subscribers['service_tier'].value_counts().reset_index()
        tier_dist.columns = ['tier', 'count']
        
        fig = px.bar(tier_dist, x='tier', y='count', color='tier')
        fig.update_layout(xaxis_title="Service Tier", yaxis_title="Subscriber Count", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Revenue by Tier")
        billing_with_tier = billing.merge(
            subscribers[['subscriber_id', 'service_tier']], 
            on='subscriber_id', 
            how='left'
        )
        revenue_by_tier = billing_with_tier.groupby('service_tier')['bill_amount'].sum().reset_index()
        
        fig = px.pie(revenue_by_tier, values='bill_amount', names='service_tier')
        st.plotly_chart(fig, use_container_width=True)

# ==================== MANAGER VIEW ====================
else:
    st.header("🔧 Manager View")
    
    # Calculate KPIs
    resolved_tickets = tickets_filtered[tickets_filtered['status'] == 'resolved']
    sla_compliance = (resolved_tickets['sla_compliant'].sum() / len(resolved_tickets) * 100) if len(resolved_tickets) > 0 else 0
    
    backlog = len(tickets_filtered[tickets_filtered['status'].isin(['open', 'in progress', 'escalated'])])
    
    avg_resolution_time = resolved_tickets['resolution_time_hours'].mean() if len(resolved_tickets) > 0 else 0
    
    total_outage_mins = outages['outage_duration_mins'].sum()
    
    # KPI Cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("✅ SLA Compliance", f"{sla_compliance:.1f}%")
    
    with col2:
        st.metric("📋 Ticket Backlog", f"{backlog:,}")
    
    with col3:
        st.metric("⏱️ Avg Resolution Time", f"{avg_resolution_time:.1f} hrs")
    
    with col4:
        st.metric("🔌 Total Outage Minutes", f"{total_outage_mins:,.0f}")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Daily Ticket Volume Trend
        st.subheader("📅 Daily Ticket Volume Trend")
        daily_tickets = tickets_filtered.groupby(tickets_filtered['ticket_date'].dt.date).size().reset_index()
        daily_tickets.columns = ['date', 'count']
        
        fig = px.line(daily_tickets, x='date', y='count', markers=True)
        fig.update_layout(xaxis_title="Date", yaxis_title="Ticket Count", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Ticket Backlog by Zone
        st.subheader("🗺️ Ticket Backlog by Zone")
        tickets_with_zone = tickets_filtered.merge(
            subscribers[['subscriber_id', 'zone']], 
            on='subscriber_id', 
            how='left'
        )
        backlog_tickets = tickets_with_zone[tickets_with_zone['status'].isin(['open', 'in progress', 'escalated'])]
        backlog_by_zone = backlog_tickets.groupby('zone').size().sort_values(ascending=False).head(10).reset_index()
        backlog_by_zone.columns = ['zone', 'count']
        
        fig = px.bar(backlog_by_zone, x='zone', y='count', color='count')
        fig.update_layout(xaxis_title="Zone", yaxis_title="Open Tickets", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        # SLA Compliance by Channel
        st.subheader("📞 SLA Compliance by Channel")
        resolved_with_channel = resolved_tickets.copy()
        sla_by_channel = resolved_with_channel.groupby('ticket_channel').agg({
            'sla_compliant': lambda x: (x.sum() / len(x) * 100)
        }).reset_index()
        sla_by_channel.columns = ['channel', 'sla_compliance']
        
        fig = px.bar(sla_by_channel, x='channel', y='sla_compliance', color='sla_compliance')
        fig.update_layout(xaxis_title="Channel", yaxis_title="SLA Compliance (%)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col4:
        # Outage Minutes vs Ticket Count by Zone
        st.subheader("🔌 Outages vs Tickets by Zone")
        network_tickets = tickets_with_zone[tickets_with_zone['ticket_category'] == 'Network Issue']
        tickets_by_zone = network_tickets.groupby('zone').size().reset_index()
        tickets_by_zone.columns = ['zone', 'ticket_count']
        
        outages_by_zone = outages.groupby('zone')['outage_duration_mins'].sum().reset_index()
        outages_by_zone.columns = ['zone', 'outage_mins']
        
        correlation_data = tickets_by_zone.merge(outages_by_zone, on='zone', how='outer').fillna(0)
        
        fig = px.scatter(correlation_data, x='outage_mins', y='ticket_count', 
                        size='ticket_count', hover_data=['zone'], text='zone')
        fig.update_layout(xaxis_title="Outage Minutes", yaxis_title="Network Issue Tickets")
        st.plotly_chart(fig, use_container_width=True)
    
    # Top 10 Problem Zones Table
    st.markdown("### 🔍 Top 10 Problem Zones")
    
    # Calculate zone metrics
    zone_metrics = tickets_with_zone.groupby('zone').agg({
        'ticket_id': 'count',
        'resolution_time_hours': 'mean',
        'sla_compliant': lambda x: len(x[x == False])
    }).reset_index()
    zone_metrics.columns = ['Zone', 'Open Tickets', 'Avg Resolution Hours', 'SLA Breach Count']
    
    # Add outage data
    zone_metrics = zone_metrics.merge(outages_by_zone, left_on='Zone', right_on='zone', how='left')
    zone_metrics['Outage Minutes'] = zone_metrics['outage_mins'].fillna(0)
    zone_metrics = zone_metrics[['Zone', 'Open Tickets', 'Avg Resolution Hours', 'Outage Minutes', 'SLA Breach Count']]
    zone_metrics = zone_metrics.sort_values('Open Tickets', ascending=False).head(10)
    
    st.dataframe(zone_metrics, use_container_width=True)
    
    # Drill-down interaction
    st.markdown("### 🔎 Zone Drill-Down Analysis")
    selected_zone = st.selectbox("Select a Zone to Analyze", sorted(subscribers['zone'].unique()))
    
    if selected_zone:
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.subheader(f"Zone {selected_zone} - Ticket Categories")
            zone_tickets = tickets_with_zone[tickets_with_zone['zone'] == selected_zone]
            category_dist = zone_tickets['ticket_category'].value_counts().reset_index()
            category_dist.columns = ['category', 'count']
            
            fig = px.pie(category_dist, values='count', names='category')
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.subheader(f"Resolution Time by Team")
            team_resolution = zone_tickets[zone_tickets['status'] == 'resolved'].groupby('assigned_team')['resolution_time_hours'].mean().reset_index()
            team_resolution.columns = ['team', 'avg_hours']
            
            fig = px.bar(team_resolution, x='team', y='avg_hours', color='avg_hours')
            fig.update_layout(xaxis_title="Team", yaxis_title="Avg Hours", showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col3:
            st.subheader(f"Recent Outages")
            zone_outages = outages[outages['zone'] == selected_zone].sort_values('outage_date', ascending=False).head(5)
            st.dataframe(zone_outages[['outage_date', 'outage_type', 'outage_duration_mins', 'affected_subscribers']], use_container_width=True)
    
    # Service Tier Analysis
    st.markdown("### 🎯 Service Tier Performance")
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Ticket Backlog by Tier")
        tickets_with_tier = tickets_filtered.merge(
            subscribers[['subscriber_id', 'service_tier']], 
            on='subscriber_id', 
            how='left'
        )
        backlog_by_tier = tickets_with_tier[tickets_with_tier['status'].isin(['open', 'in progress', 'escalated'])].groupby('service_tier').size().reset_index()
        backlog_by_tier.columns = ['tier', 'count']
        
        fig = px.bar(backlog_by_tier, x='tier', y='count', color='tier')
        fig.update_layout(xaxis_title="Service Tier", yaxis_title="Backlog Count", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("SLA Compliance by Tier")
        resolved_with_tier = resolved_tickets.merge(
            subscribers[['subscriber_id', 'service_tier']], 
            on='subscriber_id', 
            how='left'
        )
        sla_by_tier = resolved_with_tier.groupby('service_tier').agg({
            'sla_compliant': lambda x: (x.sum() / len(x) * 100)
        }).reset_index()
        sla_by_tier.columns = ['tier', 'sla_compliance']
        
        fig = px.bar(sla_by_tier, x='tier', y='sla_compliance', color='sla_compliance')
        fig.update_layout(xaxis_title="Service Tier", yaxis_title="SLA Compliance (%)", showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("*ConnectUAE - Telecom Revenue & Service Operations Dashboard | Data updated in real-time*")