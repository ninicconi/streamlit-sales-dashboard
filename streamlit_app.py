import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from io import BytesIO

st.set_page_config(
    page_title="Sales Dashboard",
    page_icon=":material/bar_chart:",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .metric-value {
        font-size: 28px;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 14px;
        color: #666;
        margin-top: 5px;
    }
    </style>
    """, unsafe_allow_html=True)


@st.cache_data
def load_data(file_path):
    df = pd.read_csv(file_path)
    return df


try:
    df = load_data('sales_data.csv')
except FileNotFoundError:
    st.error("File 'sales_data.csv' not found. Please upload the file.", icon=":material/error:")
    st.stop()


st.sidebar.title(":material/tune: Filters")
st.sidebar.markdown("---")


selected_regions = st.sidebar.multiselect(
    "Select Region(s):",
    options=df['Region'].unique(),
    default=df['Region'].unique()
)


selected_reps = st.sidebar.multiselect(
    "Select Sales Rep(s):",
    options=df['Sales_Rep'].unique(),
    default=df['Sales_Rep'].unique()
)


selected_categories = st.sidebar.multiselect(
    "Select Product Category(ies):",
    options=df['Product_Category'].unique(),
    default=df['Product_Category'].unique()
)


selected_customer_types = st.sidebar.multiselect(
    "Select Customer Type(s):",
    options=df['Customer_Type'].unique(),
    default=df['Customer_Type'].unique()
)


selected_channels = st.sidebar.multiselect(
    "Select Sales Channel(s):",
    options=df['Sales_Channel'].unique(),
    default=df['Sales_Channel'].unique()
)


selected_payment_methods = st.sidebar.multiselect(
    "Select Payment Method(s):",
    options=df['Payment_Method'].unique(),
    default=df['Payment_Method'].unique()
)


sales_range = st.sidebar.slider(
    "Select Sales Amount Range:",
    min_value=float(df['Sales_Amount'].min()),
    max_value=float(df['Sales_Amount'].max()),
    value=(float(df['Sales_Amount'].min()), float(df['Sales_Amount'].max())),
    step=100.0
)

st.sidebar.markdown("---")


filtered_df = df[
    (df['Region'].isin(selected_regions)) &
    (df['Sales_Rep'].isin(selected_reps)) &
    (df['Product_Category'].isin(selected_categories)) &
    (df['Customer_Type'].isin(selected_customer_types)) &
    (df['Sales_Channel'].isin(selected_channels)) &
    (df['Payment_Method'].isin(selected_payment_methods)) &
    (df['Sales_Amount'] >= sales_range[0]) &
    (df['Sales_Amount'] <= sales_range[1])
]


if st.sidebar.button("Reset All Filters", icon=":material/refresh:"):
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info(f"Showing {len(filtered_df):,} out of {len(df):,} records", icon=":material/insights:")


st.title(":material/bar_chart: Sales Dashboard")
st.markdown("Comprehensive analysis of sales data")
st.markdown("### :material/insights: Key Performance Indicators (KPIs)")

col1, col2, col3, col4 = st.columns(4)


total_revenue = filtered_df['Sales_Amount'].sum()
total_units = filtered_df['Quantity_Sold'].sum()
avg_order_value = filtered_df['Sales_Amount'].mean()
avg_discount = filtered_df['Discount'].mean()

with col1:
    st.metric(
        label="Total Revenue",
        value=f"${total_revenue:,.0f}",
        delta=f"{(total_revenue/df['Sales_Amount'].sum())*100:.1f}% of total"
    )

with col2:
    st.metric(
        label="Total Units Sold",
        value=f"{total_units:,}",
        delta=f"{(total_units/df['Quantity_Sold'].sum())*100:.1f}% of total"
    )

with col3:
    st.metric(
        label="Average Order Value",
        value=f"${avg_order_value:,.0f}",
        delta=f"vs ${df['Sales_Amount'].mean():,.0f} overall"
    )

with col4:
    st.metric(
        label="Average Discount",
        value=f"{avg_discount:.2%}",
        delta=f"vs {df['Discount'].mean():.2%} overall"
    )

st.markdown("---")
st.markdown("### :material/bar_chart: Sales Analysis by Dimensions")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Performance", "Channels", "Detailed Analysis"])

with tab1:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sales by Region")
        region_sales = filtered_df.groupby('Region')['Sales_Amount'].sum().sort_values(ascending=False)
        fig_region = px.bar(
            x=region_sales.index,
            y=region_sales.values,
            labels={'x': 'Region', 'y': 'Sales Amount ($)'},
            color=region_sales.values,
            color_continuous_scale=['#fff0f5', '#ff69b4', '#ff1493']
        )
        fig_region.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_region, use_container_width=True)
        
        st.dataframe(
            pd.DataFrame({
                'Region': region_sales.index,
                'Sales Amount': region_sales.values,
                '% of Total': (region_sales.values / region_sales.sum() * 100).round(2)
            }).reset_index(drop=True),
            use_container_width=True,
            hide_index=True
        )
    
    
    with col2:
        st.subheader("Sales by Product Category")
        category_sales = filtered_df.groupby('Product_Category')['Sales_Amount'].sum().sort_values(ascending=False)
        fig_category = px.pie(
            values=category_sales.values,
            names=category_sales.index,
            hole=0.4,
            color_discrete_sequence=['#ffe4ef', '#ffb6d5', '#ff8fc0', '#ff69b4', '#ff1493', '#c71585']
        )
        fig_category.update_layout(height=400)
        st.plotly_chart(fig_category, use_container_width=True)
        
        st.dataframe(
            pd.DataFrame({
                'Category': category_sales.index,
                'Sales Amount': category_sales.values,
                '% of Total': (category_sales.values / category_sales.sum() * 100).round(2)
            }).reset_index(drop=True),
            use_container_width=True,
            hide_index=True
        )

with tab2:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sales Performance by Sales Rep")
        rep_sales = filtered_df.groupby('Sales_Rep').agg({
            'Sales_Amount': 'sum',
            'Quantity_Sold': 'sum',
            'Product_ID': 'count'
        }).sort_values('Sales_Amount', ascending=True)
        
        fig_rep = px.bar(
            x=rep_sales['Sales_Amount'],
            y=rep_sales.index,
            orientation='h',
            labels={'x': 'Sales Amount ($)', 'y': 'Sales Rep'},
            color=rep_sales['Sales_Amount'],
            color_continuous_scale=['#fff0f5', '#ff69b4', '#ff1493']
        )
        fig_rep.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_rep, use_container_width=True)
        
        st.dataframe(
            rep_sales.reset_index().rename(columns={
                'Sales_Rep': 'Sales Rep',
                'Sales_Amount': 'Total Revenue',
                'Quantity_Sold': 'Units Sold',
                'Product_ID': 'Number of Sales'
            }),
            use_container_width=True,
            hide_index=True
        )
    
    
    with col2:
        st.subheader("Sales by Customer Type")
        customer_sales = filtered_df.groupby('Customer_Type').agg({
            'Sales_Amount': ['sum', 'mean', 'count']
        }).round(2)
        
        customer_sales_flat = filtered_df.groupby('Customer_Type')['Sales_Amount'].sum().sort_values(ascending=False)
        fig_customer = px.pie(
            values=customer_sales_flat.values,
            names=customer_sales_flat.index,
            hole=0.4,
            color_discrete_sequence=['#ffe4ef', '#ffb6d5', '#ff8fc0', '#ff69b4', '#ff1493', '#c71585']
        )
        fig_customer.update_layout(height=400)
        st.plotly_chart(fig_customer, use_container_width=True)
        
        customer_metrics = filtered_df.groupby('Customer_Type').agg({
            'Sales_Amount': ['sum', 'mean', 'count']
        }).round(2)
        
        st.dataframe(
            pd.DataFrame({
                'Customer Type': customer_metrics.index,
                'Total Revenue': customer_metrics[('Sales_Amount', 'sum')].values,
                'Avg Order Value': customer_metrics[('Sales_Amount', 'mean')].values,
                'Number of Orders': customer_metrics[('Sales_Amount', 'count')].values
            }),
            use_container_width=True,
            hide_index=True
        )

with tab3:
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Sales by Sales Channel (Online vs Retail)")
        channel_sales = filtered_df.groupby('Sales_Channel').agg({
            'Sales_Amount': 'sum',
            'Quantity_Sold': 'sum',
            'Product_ID': 'count'
        }).sort_values('Sales_Amount', ascending=False)
        
        fig_channel = px.pie(
            values=channel_sales['Sales_Amount'],
            names=channel_sales.index,
            hole=0.4,
            color_discrete_sequence=['#ffe4ef', '#ffb6d5', '#ff8fc0', '#ff69b4', '#ff1493', '#c71585']
        )
        fig_channel.update_layout(height=400)
        st.plotly_chart(fig_channel, use_container_width=True)
        
        st.dataframe(
            channel_sales.reset_index().rename(columns={
                'Sales_Channel': 'Sales Channel',
                'Sales_Amount': 'Total Revenue',
                'Quantity_Sold': 'Units Sold',
                'Product_ID': 'Number of Sales'
            }),
            use_container_width=True,
            hide_index=True
        )
    
    with col2:
        st.subheader("Sales by Payment Method")
        payment_sales = filtered_df.groupby('Payment_Method').agg({
            'Sales_Amount': 'sum',
            'Quantity_Sold': 'sum',
            'Product_ID': 'count'
        }).sort_values('Sales_Amount', ascending=False)
        
        fig_payment = px.bar(
            x=payment_sales.index,
            y=payment_sales['Sales_Amount'],
            labels={'x': 'Payment Method', 'y': 'Sales Amount ($)'},
            color=payment_sales['Sales_Amount'],
            color_continuous_scale=['#fff5f7', '#ffc2d8', '#ff8fc0', '#ff1493', '#c71585']
        )
        fig_payment.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_payment, use_container_width=True)
        
        st.dataframe(
            payment_sales.reset_index().rename(columns={
                'Payment_Method': 'Payment Method',
                'Sales_Amount': 'Total Revenue',
                'Quantity_Sold': 'Units Sold',
                'Product_ID': 'Number of Sales'
            }),
            use_container_width=True,
            hide_index=True
        )

with tab4:
    st.subheader("Advanced Analysis")
    
    st.markdown("#### Sales Heatmap: Region × Product Category")
    heatmap_data = filtered_df.pivot_table(
        values='Sales_Amount',
        index='Region',
        columns='Product_Category',
        aggfunc='sum'
    ).fillna(0)
    
    fig_heatmap = px.imshow(
        heatmap_data,
        labels=dict(x='Product Category', y='Region', color='Sales Amount ($)'),
        color_continuous_scale=['#fff0f5', '#ff69b4', '#ff1493'],
        text_auto='.0f'
    )
    fig_heatmap.update_layout(height=400)
    st.plotly_chart(fig_heatmap, use_container_width=True)
    
    st.markdown("#### Discount Analysis by Dimension")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.write("**Average Discount by Region**")
        discount_region = filtered_df.groupby('Region')['Discount'].mean().sort_values(ascending=False)
        fig_disc_region = px.bar(
            x=discount_region.index,
            y=discount_region.values * 100,
            labels={'x': 'Region', 'y': 'Avg Discount (%)'},
            color=discount_region.values * 100,
            color_continuous_scale=['#fff0f5', '#ff69b4', '#ff1493']
        )
        fig_disc_region.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_disc_region, use_container_width=True)
    
    with col2:
        st.write("**Average Discount by Category**")
        discount_category = filtered_df.groupby('Product_Category')['Discount'].mean().sort_values(ascending=False)
        fig_disc_cat = px.bar(
            x=discount_category.index,
            y=discount_category.values * 100,
            labels={'x': 'Category', 'y': 'Avg Discount (%)'},
            color=discount_category.values * 100,
            color_continuous_scale=['#fff0f5', '#ff69b4', '#ff1493']
        )
        fig_disc_cat.update_layout(showlegend=False, height=300, xaxis_tickangle=-45)
        st.plotly_chart(fig_disc_cat, use_container_width=True)
    
    with col3:
        st.write("**Average Discount by Sales Rep**")
        discount_rep = filtered_df.groupby('Sales_Rep')['Discount'].mean().sort_values(ascending=False)
        fig_disc_rep = px.bar(
            x=discount_rep.index,
            y=discount_rep.values * 100,
            labels={'x': 'Sales Rep', 'y': 'Avg Discount (%)'},
            color=discount_rep.values * 100,
            color_continuous_scale=['#fff0f5', '#ff69b4', '#ff1493']
        )
        fig_disc_rep.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig_disc_rep, use_container_width=True)

st.markdown("---")

st.markdown("### :material/table_view: Detailed Sales Data")

col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    sort_by = st.selectbox(
        "Sort by:",
        options=['Sales_Amount', 'Quantity_Sold', 'Discount', 'Region', 'Sales_Rep'],
        index=0
    )

with col2:
    sort_order = st.radio("Order:", options=['Descending', 'Ascending'], index=0, horizontal=True)

with col3:
    rows_display = st.number_input("Show top N rows:", min_value=5, max_value=len(filtered_df), value=20)

ascending = sort_order == 'Ascending'
display_df = filtered_df.sort_values(by=sort_by, ascending=ascending).head(rows_display)

st.dataframe(
    display_df,
    use_container_width=True,
    height=400
)

st.markdown("---")
st.markdown("### :material/download: Export Data")

col1, col2 = st.columns(2)

with col1:
    csv_data = filtered_df.to_csv(index=False)
    st.download_button(
        label="Download Filtered Data (CSV)",
        icon=":material/download:",
        data=csv_data,
        file_name="sales_data_filtered.csv",
        mime="text/csv"
    )

with col2:
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        filtered_df.to_excel(writer, sheet_name='Filtered Data', index=False)
    buffer.seek(0)
    
    st.download_button(
        label="Download Filtered Data (Excel)",
        icon=":material/download:",
        data=buffer.getvalue(),
        file_name="sales_data_filtered.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
