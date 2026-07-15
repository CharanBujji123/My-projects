import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="Data Analysis Dashboard", layout="wide", page_icon="📊")

@st.cache_data
def load_data(filepath_or_buffer):
    try:
        df = pd.read_csv(filepath_or_buffer)
        return df
    except Exception as e:
        return None

def main():
    st.title("📈 Data Analysis Dashboard")
    st.markdown("This dashboard provides insights from the dataset. Upload your own CSV or use the default dataset.")

    # Sidebar Data Source
    st.sidebar.header("📁 Data Source")
    uploaded_file = st.sidebar.file_uploader("Upload your CSV dataset", type=["csv"])
    
    if uploaded_file is not None:
        df = load_data(uploaded_file)
    else:
        data_path = 'data/processed/clean_sales_data.csv'
        if os.path.exists(data_path):
            df = load_data(data_path)
        else:
            st.error("No default dataset found. Please upload a CSV file.")
            return

    if df is None or df.empty:
        st.error("Failed to load dataset.")
        return

    # Data Quality Check
    st.sidebar.header("📊 Data Quality")
    missing_data = df.isnull().sum()
    total_missing = missing_data.sum()
    if total_missing > 0:
        st.sidebar.warning(f"⚠️ Found {total_missing} missing values.")
        with st.sidebar.expander("Missing Values Details"):
            st.dataframe(missing_data[missing_data > 0].reset_index().rename(columns={'index': 'Column', 0: 'Missing Count'}), hide_index=True)
    else:
        st.sidebar.success("✅ Dataset is clean (No missing values).")

    # Configuration section for column mapping if columns don't match exactly
    st.sidebar.header("⚙️ Column Mapping")
    columns = df.columns.tolist()
    
    # Try to guess default columns or fallback to the first available
    def get_default(possible_names, col_list, default_idx=0):
        for name in possible_names:
            if name in col_list:
                return col_list.index(name)
        return default_idx if len(col_list) > default_idx else 0

    date_col = st.sidebar.selectbox("Date Column", columns, index=get_default(['Date', 'date', 'Timestamp'], columns))
    cat_col = st.sidebar.selectbox("Primary Category", columns, index=get_default(['Category', 'category', 'Type'], columns, 1))
    reg_col = st.sidebar.selectbox("Secondary Category", columns, index=get_default(['Region', 'region', 'Location'], columns, 2))
    
    num_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    if not num_cols:
         st.error("The dataset must contain at least one numeric column for analysis.")
         return

    sales_col = st.sidebar.selectbox("Revenue/Target Column", num_cols, index=get_default(['Total_Sales', 'Revenue', 'Sales', 'Price'], num_cols))
    qty_col = st.sidebar.selectbox("Quantity/Secondary Metric", num_cols, index=get_default(['Quantity', 'quantity', 'Qty'], num_cols, 1 if len(num_cols)>1 else 0))
    price_col = st.sidebar.selectbox("Price/Tertiary Metric", num_cols, index=get_default(['Price', 'price', 'Cost'], num_cols, 2 if len(num_cols)>2 else 0))

    # Round price and sales columns to 2 decimal places for clean display
    df[price_col] = df[price_col].round(2)
    if sales_col != price_col:
        df[sales_col] = df[sales_col].round(2)

    # Convert Date Column to datetime
    try:
        df[date_col] = pd.to_datetime(df[date_col])
    except Exception as e:
        st.error(f"Could not convert column '{date_col}' to dates. Please select a valid date column.")
        return

    # Sidebar Filters
    st.sidebar.header("🔍 Filters")
    
    # Date Filter
    min_date = df[date_col].min().date()
    max_date = df[date_col].max().date()
    
    if min_date == max_date:
        st.sidebar.info(f"Dataset only contains data for one day: {min_date}")
        start_date, end_date = min_date, max_date
    else:
        start_date, end_date = st.sidebar.date_input(
            "Select Date Range",
            [min_date, max_date],
            min_value=min_date,
            max_value=max_date
        )
    
    # Category Filter
    categories = df[cat_col].dropna().unique().tolist()
    selected_categories = st.sidebar.multiselect(f"Select {cat_col}", categories, default=categories)
    
    # Region Filter
    regions = df[reg_col].dropna().unique().tolist()
    selected_regions = st.sidebar.multiselect(f"Select {reg_col}", regions, default=regions)

    # Filter Data
    mask = (
        (df[date_col].dt.date >= start_date) & 
        (df[date_col].dt.date <= end_date) & 
        (df[cat_col].isin(selected_categories)) &
        (df[reg_col].isin(selected_regions))
    )
    filtered_df = df[mask]

    if filtered_df.empty:
        st.warning("No data available for the selected filters.")
        return

    # Metrics Row
    st.subheader("Key Performance Indicators")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Records", len(filtered_df))
    col2.metric(f"Total {sales_col}", f"{filtered_df[sales_col].sum():,.2f}")
    col3.metric(f"Avg {sales_col}", f"{filtered_df[sales_col].mean():,.2f}")
    col4.metric(f"Total {qty_col}", f"{filtered_df[qty_col].sum():,.0f}")

    st.markdown("---")

    # Visualizations
    col_chart1, col_chart2 = st.columns(2)

    with col_chart1:
        st.subheader(f"{sales_col} Trend Over Time")
        daily_sales = filtered_df.groupby(date_col)[sales_col].sum().reset_index()
        fig_line = px.line(daily_sales, x=date_col, y=sales_col, title=f"Daily {sales_col}", template="plotly_white")
        fig_line.update_traces(line_color='#1f77b4')
        st.plotly_chart(fig_line, use_container_width=True)

    with col_chart2:
        st.subheader(f"{sales_col} by {cat_col}")
        cat_sales = filtered_df.groupby(cat_col)[sales_col].sum().reset_index()
        fig_bar = px.bar(cat_sales, x=cat_col, y=sales_col, title=f"{sales_col} per {cat_col}", color=cat_col, template="plotly_white")
        st.plotly_chart(fig_bar, use_container_width=True)

    st.markdown("---")
    
    col_chart3, col_chart4 = st.columns(2)
    
    with col_chart3:
        st.subheader(f"{sales_col} Distribution by {reg_col}")
        fig_pie = px.pie(filtered_df, names=reg_col, values=sales_col, title=f"{sales_col} Share by {reg_col}", hole=0.4, template="plotly_white")
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with col_chart4:
        st.subheader(f"{price_col} vs {qty_col} Heatmap")
        fig_density = px.density_heatmap(filtered_df, x=qty_col, y=price_col, title=f"Density Heatmap", template="plotly_white", color_continuous_scale="Viridis")
        st.plotly_chart(fig_density, use_container_width=True)

    # Data Table Export
    st.subheader("Preview Data")
    st.dataframe(filtered_df.head(100), use_container_width=True)
    
    csv = filtered_df.to_csv(index=False).encode('utf-8')
    
    col_dl, col_pbi = st.columns(2)
    with col_dl:
        st.download_button(
            label="Download Filtered Dataset as CSV",
            data=csv,
            file_name='filtered_data.csv',
            mime='text/csv',
        )
    with col_pbi:
        if st.button("Open in Power BI"):
            try:
                import tempfile
                import subprocess
                temp_dir = tempfile.gettempdir()
                csv_path = os.path.join(temp_dir, 'powerbi_data.csv')
                filtered_df.to_csv(csv_path, index=False)
                subprocess.Popen(["powershell", "-Command", "Start-Process 'powerbi:'"], shell=True)
                st.success(f"Power BI launched! You can load the exported data from: {csv_path}")
            except Exception as e:
                st.error(f"Failed to open Power BI: {e}")

if __name__ == "__main__":
    main()
