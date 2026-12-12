
import streamlit as st
import pandas as pd
import plotly.express as px
from database.supabase_client import supabase

# Page configuration
st.set_page_config(
    page_title="RestaurantIQ",
    page_icon="🍽️",
    layout="wide"
)

# Sidebar
st.sidebar.title("🍽️ RestaurantIQ")
st.sidebar.caption("Restaurant Management System")

page = st.sidebar.radio(
    "Navigation",
    [
        'Dashboard',
        "Orders",
        "Menu",
        "Tables",
        "Inventory",
        "Payments",
        "Staff",
        "Reports"
    ]
)

# Dashboard
if page == "Dashboard":

    st.title("Dashboard")
    st.write("Welcome back! Here's your restaurant overview.")

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    # Get live information from Supabase
    orders = supabase.table("orders").select("*").execute()
    tables = supabase.table("restaurant_tables").select("*").execute()

    total_revenue = sum(
        float(order["total_amount"]) for order in orders.data
    )

    total_orders = len(orders.data)

    active_tables = sum(
        1 for table in tables.data
        if table["status"] == "Occupied"
    )

    pending_orders = sum(
        1 for order in orders.data
        if order["status"] == "Pending"
    )

    col1.metric("Total Revenue", f"₦{total_revenue:,.2f}")
    col2.metric("Total Orders", total_orders)
    col3.metric("Occupied Tables", active_tables)
    col4.metric("Pending Orders", pending_orders)

    st.divider()

    # Sample sales data
    sales_data = pd.DataFrame({
        "Day": [
            "Mon", "Tue", "Wed", "Thu",
            "Fri", "Sat", "Sun"
        ],
        "Revenue": [
            45000, 52000, 48000, 65000,
            70000, 85000, 85000
        ]
    })

    # Revenue chart
    st.subheader("Weekly Revenue")

    fig = px.bar(
        sales_data,
        x="Day",
        y="Revenue",
        title="Revenue by Day",
        color="Revenue",
        color_continuous_scale="Blues"
    )

    st.plotly_chart(fig, width="stretch")

    st.caption(
        "RestaurantIQ | Restaurant Management System"
    )

else:
    st.title(page)
    st.info(f"The {page} module is coming soon.")
