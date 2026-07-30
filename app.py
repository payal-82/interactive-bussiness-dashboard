import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

# Streamlit Page Config
st.set_page_config(
    page_title="Interactive Business Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Number Formatting Helper ---
def format_number(num):
    if pd.isna(num):
        return "N/A"
    if num >= 1_000_000:
        return f"{num / 1_000_000:.1f}M"
    elif num >= 1_000:
        return f"{num / 1_000:.1f}K"
    else:
        return f"{num:.1f}"

# --- Data Loading and Cleaning ---
@st.cache_data
def load_data():
    file_path = os.path.join("DATASET", "Train.csv")
    if not os.path.exists(file_path):
        st.error(f"Dataset not found at {file_path}")
        return pd.DataFrame()
    
    df = pd.read_csv(file_path)
    
    # Clean data (drop nulls for critical columns used in KPIs/charts)
    df = df.dropna(subset=['Date', 'Demand', 'Low_Cap_Price', 'High_Cap_Price', 'Grade'])
    
    # Convert date
    df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
    df = df.dropna(subset=['Date']) # drop if date conversion failed
    
    # Calculate estimated Revenue
    df['Revenue'] = df['Demand'] * ((df['Low_Cap_Price'] + df['High_Cap_Price']) / 2)
    
    # Sorting by date
    df = df.sort_values('Date')
    
    return df

df_raw = load_data()

if df_raw.empty:
    st.warning("No data available to display.")
    st.stop()

# --- Sidebar Filters ---
st.sidebar.header("Dashboard Filters")

# Date range
min_date = df_raw['Date'].min().date()
max_date = df_raw['Date'].max().date()

start_date, end_date = st.sidebar.date_input(
    "Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Other filters
categories = st.sidebar.multiselect("Category (Product_Category)", options=df_raw['Product_Category'].unique())
regions = st.sidebar.multiselect("Region (State_of_Country)", options=df_raw['State_of_Country'].unique())
ratings = st.sidebar.multiselect("Rating (Grade)", options=df_raw['Grade'].unique())

# Filter data
df_filtered = df_raw[
    (df_raw['Date'].dt.date >= start_date) & 
    (df_raw['Date'].dt.date <= end_date)
]

if categories:
    df_filtered = df_filtered[df_filtered['Product_Category'].isin(categories)]
if regions:
    df_filtered = df_filtered[df_filtered['State_of_Country'].isin(regions)]
if ratings:
    df_filtered = df_filtered[df_filtered['Grade'].isin(ratings)]


# --- Main Dashboard ---
st.title("📊 Interactive Business Dashboard")

# Empty State Guard
if df_filtered.empty:
    st.warning("⚠️ No data available for the selected filters. Please adjust your filter criteria.")
    st.stop()

# --- KPIs ---
total_records = len(df_filtered)
total_revenue = df_filtered['Revenue'].sum()
avg_rating = df_filtered['Grade'].mean()
total_categories = df_filtered['Product_Category'].nunique()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(label="Total Records", value=format_number(total_records))
with col2:
    st.metric(label="Total Revenue", value=f"₹{format_number(total_revenue)}")
with col3:
    st.metric(label="Average Rating", value=format_number(avg_rating))
with col4:
    st.metric(label="Total Categories", value=total_categories)
    
st.markdown("---")

# --- Export Button ---
st.sidebar.markdown("---")
csv = df_filtered.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="⬇️ Download Filtered Data",
    data=csv,
    file_name='filtered_dashboard_data.csv',
    mime='text/csv',
)


# --- Charts (Tabs) ---
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Trends & Comparisons", "🌍 Distributions", "🧩 Correlation Heatmap", "🥧 Proportions", "🗂️ Data Info"])

with tab1:
    col_trend, col_bar = st.columns(2)
    
    with col_trend:
        # Line Chart (Trend)
        df_trend = df_filtered.groupby('Date', as_index=False)['Revenue'].sum()
        fig_trend = px.line(
            df_trend, x='Date', y='Revenue', 
            title='Revenue Trend Over Time',
            markers=True
        )
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with col_bar:
        # Bar Chart (Category Comparison)
        df_cat = df_filtered.groupby('Product_Category', as_index=False)['Demand'].sum().sort_values(by='Demand', ascending=False)
        # Limit to top 10 categories to avoid clutter
        if len(df_cat) > 10:
            df_cat = df_cat.head(10)
            title = 'Top 10 Categories by Demand'
        else:
            title = 'Categories by Demand'
            
        # Convert category to string to prevent numerical continuous axis treating
        df_cat['Product_Category'] = df_cat['Product_Category'].astype(str)
            
        fig_bar = px.bar(
            df_cat, x='Product_Category', y='Demand',
            title=title, color='Demand',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_bar, use_container_width=True)

with tab2:
    col_dist, col_hist = st.columns(2)
    
    with col_dist:
        # Horizontal Bar Chart (Region)
        df_region = df_filtered.groupby('State_of_Country', as_index=False)['Demand'].sum().sort_values(by='Demand', ascending=True)
        # Convert to string to avoid continuous axis
        df_region['State_of_Country'] = df_region['State_of_Country'].astype(str)
        
        # Limit to top 15 regions to avoid clutter
        if len(df_region) > 15:
            df_region = df_region.tail(15)
            r_title = 'Top 15 Regions by Demand'
        else:
            r_title = 'Regions by Demand'
            
        fig_rbar = px.bar(
            df_region, y='State_of_Country', x='Demand',
            title=r_title, orientation='h',
            color='Demand', color_continuous_scale='Teal'
        )
        st.plotly_chart(fig_rbar, use_container_width=True)
        
    with col_hist:
        # Histogram (Frequency of Demand)
        fig_hist = px.histogram(
            df_filtered, x='Demand', nbins=30,
            title='Frequency Distribution of Demand'
        )
        st.plotly_chart(fig_hist, use_container_width=True)

with tab3:
    # Heatmap
    numeric_cols = ['Demand', 'Low_Cap_Price', 'High_Cap_Price', 'Grade', 'Revenue']
    corr_matrix = df_filtered[numeric_cols].corr()
    
    fig_heat = px.imshow(
        corr_matrix, text_auto=".2f", aspect="auto",
        title='Correlation Between Numerical Metrics',
        color_continuous_scale='RdBu_r',
        zmin=-1, zmax=1
    )
    st.plotly_chart(fig_heat, use_container_width=True)

with tab4:
    st.subheader("Revenue Proportions by Category")
    df_pie = df_filtered.groupby('Product_Category', as_index=False)['Revenue'].sum()
    
    if len(df_pie) > 10:
        top10 = df_pie.nlargest(10, 'Revenue')
        others_revenue = df_pie[~df_pie['Product_Category'].isin(top10['Product_Category'])]['Revenue'].sum()
        others = pd.DataFrame({'Product_Category': ['Other'], 'Revenue': [others_revenue]})
        df_pie = pd.concat([top10, others], ignore_index=True)
        
    df_pie['Product_Category'] = df_pie['Product_Category'].astype(str)
    fig_pie = px.pie(
        df_pie, values='Revenue', names='Product_Category', 
        title='Revenue Share by Top Categories',
        hole=0.4
    )
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig_pie, use_container_width=True)

with tab5:
    st.subheader("Dataset Column Information")
    
    dtypes_df = df_raw.dtypes.astype(str).reset_index()
    dtypes_df.columns = ['Column Name', 'Data Type']
    
    # Add a sample value column for better context
    if not df_raw.empty:
        dtypes_df['Sample Value'] = dtypes_df['Column Name'].apply(lambda col: str(df_raw[col].iloc[0]))
    
    st.dataframe(dtypes_df, use_container_width=True)


