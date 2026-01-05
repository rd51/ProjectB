📱 ConnectUAE - Telecom Revenue & Service Operations Dashboard
Business Context
ConnectUAE is a telecommunications provider serving over 500,000 subscribers across the UAE Emirates. This dashboard provides comprehensive visibility into revenue trends, subscriber health, service quality, and network stability.
Key Business Challenges

Declining ARPU (Average Revenue Per User) in certain segments
Rising complaint volumes and network outages impacting customer satisfaction
Need for integrated view of revenue health and operational service quality
Tracking overdue payments and credit adjustments

Dashboard Features
👔 Executive View
Answers key questions:

What is our ARPU trend and which plan type drives most revenue?
Which city has highest revenue contribution and overdue payments?
What is our retention ratio?
How much revenue is at risk from overdue accounts?
What are the total credit adjustments and top reasons?

KPI Cards:

Total Revenue (AED)
ARPU (Average Revenue Per User)
Retention Ratio (%)
Overdue Revenue (AED)

Visualizations:

Monthly ARPU Trend (Line Chart)
Revenue by Plan Type by Month (Stacked Bar Chart)
Revenue by City (Horizontal Bar Chart)
Payment Status Distribution (Pie Chart)
Service Tier Distribution and Revenue Analysis

🔧 Manager View
Answers operational questions:

What is the current ticket backlog by zone?
What is SLA compliance rate by support channel?
Is there correlation between network outages and ticket spikes?
What are top ticket categories and resolution times?
Which support team has longest resolution time?

KPI Cards:

SLA Compliance Rate (%)
Ticket Backlog (Count)
Average Resolution Time (Hours)
Total Outage Minutes

Visualizations:

Daily Ticket Volume Trend (Line Chart)
Ticket Backlog by Zone (Bar Chart)
SLA Compliance by Channel (Grouped Bar Chart)
Outage Minutes vs Ticket Count by Zone (Scatter Plot)
Top 10 Problem Zones Table (Sortable)
Zone Drill-Down Analysis

Interactive Features:

Zone-level drill-down showing ticket categories, resolution times by team, and recent outages
Service tier performance analysis

Data Model
Tables

SUBSCRIBERS (5,080 rows) - Subscriber demographics and plan information
USAGE_RECORDS (50,000 rows) - Data, voice, and SMS usage with charges
BILLING (15,040 rows) - Monthly bills, payment status, and adjustments
TICKETS (6,060 rows) - Customer support tickets and resolution tracking
NETWORK_OUTAGES (200 rows) - Network incidents and downtime

Key Relationships

Subscribers → Usage Records (1:M)
Subscribers → Billing (1:M)
Subscribers → Tickets (1:M)
Tickets ← Network Outages (linked by zone + date)

KPI Definitions
Executive KPIs

Total Revenue: Sum of all bill amounts in the period
ARPU: Total Revenue ÷ Active Subscribers
Retention Ratio: (Active Subscribers ÷ Total Subscribers) × 100
Overdue Revenue: Sum of bill amounts with 'Overdue' status

Manager KPIs

SLA Compliance Rate: (Tickets resolved within SLA ÷ Total Resolved) × 100
Ticket Backlog: Count of Open, In Progress, or Escalated tickets
Average Resolution Time: Mean hours to resolve tickets
Total Outage Minutes: Sum of all outage durations

Service Tier Classification
Priority 1 (Critical): Postpaid Unlimited OR tenure > 3 years
Priority 2 (High): Postpaid Premium OR tenure > 1 year
Priority 3 (Standard): All other Postpaid
Priority 4 (Basic): All Prepaid
Data Quality & Cleaning Steps
Issues Addressed

Duplicates: Removed duplicate subscriber_id, bill_id, and ticket_id entries
Inconsistent Labels: Standardized plan_type, city names, and ticket status
Missing Values: Imputed missing data_usage_gb with subscriber averages
Outliers: Capped data usage > 100 GB and bills > AED 2,000
Impossible Values: Removed negative bills and fixed resolution_date < ticket_date
Date Calculations: Computed missing outage_duration_mins from timestamps

Filters Available

Date Range Picker - Filter tickets and billing by date
City Multi-Select - Dubai, Abu Dhabi, Sharjah, Ajman, Fujairah
Plan Type - Prepaid, Postpaid
Plan Name - Basic, Standard, Premium, Unlimited
Ticket Category - Network Issue, Billing Query, Technical Support, Plan Change, Complaint
Subscriber Status - Active, Suspended, Churned

Installation & Setup
Prerequisites

Python 3.8 or higher
pip package manager

Local Setup

Clone the repository

bashgit clone https://github.com/yourusername/connectuae-dashboard.git
cd connectuae-dashboard

Install dependencies

bashpip install -r requirements.txt

Add your data files
Place the following CSV files in the project root:


subscribers.csv
usage_records.csv
billing.csv
tickets.csv
network_outages.csv


Run the dashboard

bashstreamlit run app.py
The dashboard will open in your browser at http://localhost:8501
Deployment to Streamlit Cloud
Step 1: Prepare GitHub Repository

Create a new repository on GitHub
Add all files:

app.py
requirements.txt
README.md
All 5 CSV data files



Step 2: Deploy on Streamlit Cloud

Go to share.streamlit.io
Click "New app"
Connect your GitHub account
Select your repository
Set main file path: app.py
Click "Deploy"

Your dashboard will be live in a few minutes!
Project Structure
connectuae-dashboard/
│
├── app.py                      # Main Streamlit application
├── requirements.txt            # Python dependencies
├── README.md                   # This file
├── subscribers.csv            # Subscriber data
├── usage_records.csv          # Usage data
├── billing.csv                # Billing data
├── tickets.csv                # Support tickets
└── network_outages.csv        # Network outages
Key Insights Generated
The dashboard automatically generates insights including:

ARPU breakdown by plan type
Retention ratio trends
Revenue at risk identification by city
Top revenue contributors
Total credit adjustments issued
Service tier distribution and performance
SLA compliance by channel
Correlation between outages and ticket volumes

Technologies Used

Streamlit - Interactive web application framework
Pandas - Data manipulation and analysis
NumPy - Numerical computing
Plotly - Interactive visualizations
Python - Core programming language

Business Value
This dashboard enables:

Strategic Planning: Identify revenue opportunities and risks
Operational Excellence: Reduce ticket backlogs and improve SLA compliance
Customer Satisfaction: Correlate service issues with network problems
Financial Management: Track overdue payments and credit adjustments
Resource Optimization: Allocate support resources to problem zones

Future Enhancements

Real-time data integration
Predictive churn modeling
Anomaly detection with IQR
Advanced subscriber segmentation
Mobile responsive design
Export functionality for reports

Support
For questions or issues, please open an issue on GitHub or contact the development team.

ConnectUAE Dashboard | Built with ❤️ using Streamlit