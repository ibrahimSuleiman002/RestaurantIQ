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
        "Dashboard",
        "Orders",
        "Menu",
        "Tables",
        "Inventory",
        "Payments",
        "Staff",
        "Reports"
    ]
)

# =========================
# DASHBOARD
# =========================
if page == "Dashboard":

    st.title("Dashboard")
    st.write("Welcome back! Here's your restaurant overview.")

    # Summary metrics
    col1, col2, col3, col4 = st.columns(4)

    # Get live information from Supabase
    orders = supabase.table("orders").select("*").execute()
    tables = supabase.table("restaurant_tables").select("*").execute()

    # Only paid orders count as revenue
    paid_orders = [
        order for order in orders.data
        if order["status"] == "Paid"
    ]

    total_revenue = sum(
        float(order["total_amount"] or 0) for order in paid_orders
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

    col1.metric("Revenue (Paid)", f"₦{total_revenue:,.2f}")
    col2.metric("Total Orders", total_orders)
    col3.metric("Occupied Tables", active_tables)
    col4.metric("Pending Orders", pending_orders)

    st.divider()

    # Real revenue for the last 7 days (Nigeria time)
    st.subheader("Revenue: Last 7 Days")

    today = pd.Timestamp.now(tz="Africa/Lagos").normalize()
    last_7_days = pd.date_range(end=today, periods=7, freq="D")

    if paid_orders:
        paid_df = pd.DataFrame(paid_orders)
        paid_df["created_at"] = pd.to_datetime(
            paid_df["created_at"], utc=True, format="ISO8601"
        ).dt.tz_convert("Africa/Lagos")
        paid_df["day"] = paid_df["created_at"].dt.normalize()
        paid_df["total_amount"] = paid_df["total_amount"].astype(float)
        daily_revenue = paid_df.groupby("day")["total_amount"].sum()
    else:
        daily_revenue = pd.Series(dtype=float)

    # Fill days with no sales with 0
    daily_revenue = daily_revenue.reindex(last_7_days, fill_value=0)

    sales_data = pd.DataFrame({
        "Day": last_7_days.strftime("%a %d %b"),
        "Revenue": daily_revenue.values
    })

    fig = px.bar(
        sales_data,
        x="Day",
        y="Revenue",
        title="Paid revenue by day (₦)",
        color="Revenue",
        color_continuous_scale="Blues"
    )

    st.plotly_chart(fig, width="stretch")

    st.caption("RestaurantIQ | Restaurant Management System")

# =========================
# ORDERS
# =========================
elif page == "Orders":

    st.title("Orders Management")

    st.subheader("Create New Order")

    menu_items = supabase.table("menu_items").select("*").execute()

    if menu_items.data:

        with st.form("new_order_form", clear_on_submit=True):

            customer_name = st.text_input("Customer Name")

            order_type = st.selectbox(
                "Order Type",
                ["Dine-in", "Takeaway", "Delivery"]
            )

            selected_item = st.selectbox(
                "Select Menu Item",
                menu_items.data,
                format_func=lambda item: f"{item['name']} - ₦{float(item['price']):,.2f}"
            )

            quantity = st.number_input("Quantity", min_value=1, step=1)

            submit_order = st.form_submit_button("Create Order")

        if submit_order:

            if not customer_name.strip():
                st.error("Please enter the customer name.")

            else:
                total = float(selected_item["price"]) * quantity

                new_order = supabase.table("orders").insert({
                    "order_type": order_type,
                    "customer_name": customer_name.strip(),
                    "total_amount": total,
                    "status": "Pending"
                }).execute()

                if new_order.data:

                    order_id = new_order.data[0]["id"]

                    supabase.table("order_items").insert({
                        "order_id": order_id,
                        "menu_item_id": selected_item["id"],
                        "quantity": quantity,
                        "unit_price": float(selected_item["price"]),
                        "subtotal": total
                    }).execute()

                    st.success(f"Order created for {customer_name.strip()}: ₦{total:,.2f}")

    else:
        st.warning("No menu items found. Add menu items first.")

    st.divider()

    st.subheader("All Orders")

    orders = supabase.table("orders").select("*").execute()

    if orders.data:

        st.dataframe(pd.DataFrame(orders.data), width="stretch", hide_index=True)

        st.subheader("Update Order Status")

        col1, col2, col3 = st.columns(3)

        selected_order_id = col1.selectbox(
            "Order ID",
            [order["id"] for order in orders.data]
        )

        new_status = col2.selectbox(
            "New Status",
            ["Pending", "Preparing", "Served", "Paid", "Cancelled"]
        )

        if col3.button("Update Status"):
            supabase.table("orders").update(
                {"status": new_status}
            ).eq("id", selected_order_id).execute()

            st.rerun()

    else:
        st.info("No orders have been created yet.")

# =========================
# MENU
# =========================
elif page == "Menu":

    st.title("Menu Management")

    st.subheader("Add New Dish")

    with st.form("new_dish_form", clear_on_submit=True):

        dish_name = st.text_input("Dish Name")

        dish_price = st.number_input("Price (₦)", min_value=0.0, step=100.0)

        add_dish = st.form_submit_button("Add Dish")

    if add_dish:

        if not dish_name.strip():
            st.error("Please enter the dish name.")

        elif dish_price <= 0:
            st.error("Price must be more than ₦0.")

        else:
            supabase.table("menu_items").insert({
                "name": dish_name.strip(),
                "price": dish_price
            }).execute()

            st.success(f"{dish_name.strip()} added to the menu.")

    st.divider()

    st.subheader("Current Menu")

    menu = supabase.table("menu_items").select("*").order("name").execute()

    if menu.data:

        st.dataframe(pd.DataFrame(menu.data), width="stretch", hide_index=True)

        st.subheader("Change a Price")

        col1, col2, col3 = st.columns(3)

        selected_dish = col1.selectbox(
            "Dish",
            menu.data,
            format_func=lambda dish: dish["name"]
        )

        updated_price = col2.number_input(
            "New Price (₦)",
            min_value=0.0,
            step=100.0,
            value=float(selected_dish["price"])
        )

        if col3.button("Update Price"):
            supabase.table("menu_items").update(
                {"price": updated_price}
            ).eq("id", selected_dish["id"]).execute()

            st.rerun()

    else:
        st.info("No dishes yet. Add your first dish above.")

# =========================
# TABLES
# =========================
elif page == "Tables":

    st.title("Table Management")

    STATUS_ICONS = {
        "Available": "🟢",
        "Occupied": "🔴",
        "Reserved": "🟡"
    }

    # Add a new table
    st.subheader("Add a Table")

    with st.form("new_table_form", clear_on_submit=True):

        new_table_number = st.text_input("Table Number (e.g. 1, A2, VIP)")

        new_capacity = st.number_input("Seats", min_value=1, step=1, value=4)

        add_table = st.form_submit_button("Add Table")

    if add_table:

        if not new_table_number.strip():
            st.error("Please enter a table number.")

        else:
            supabase.table("restaurant_tables").insert({
                "table_number": new_table_number.strip(),
                "capacity": int(new_capacity),
                "status": "Available"
            }).execute()

            st.success(f"Table {new_table_number.strip()} added.")

    st.divider()

    tables = supabase.table("restaurant_tables").select("*").order("id").execute()

    if tables.data:

        # Summary counts
        col1, col2, col3 = st.columns(3)

        col1.metric("🟢 Available", sum(1 for t in tables.data if t["status"] == "Available"))
        col2.metric("🔴 Occupied", sum(1 for t in tables.data if t["status"] == "Occupied"))
        col3.metric("🟡 Reserved", sum(1 for t in tables.data if t["status"] == "Reserved"))

        # Floor view: one card per table, 4 per row
        st.subheader("Floor View")

        cards = st.columns(4)

        for index, table in enumerate(tables.data):

            with cards[index % 4]:

                with st.container(border=True):

                    icon = STATUS_ICONS.get(table["status"], "⚪")

                    st.markdown(f"### {icon} Table {table['table_number']}")
                    st.write(f"Seats: {table['capacity']}")
                    st.write(f"Status: **{table['status']}**")

        # Change a table's status
        st.subheader("Change Table Status")

        col1, col2, col3 = st.columns(3)

        selected_table = col1.selectbox(
            "Table",
            tables.data,
            format_func=lambda t: f"Table {t['table_number']}"
        )

        new_table_status = col2.selectbox(
            "New Status",
            list(STATUS_ICONS.keys())
        )

        if col3.button("Update Table"):
            supabase.table("restaurant_tables").update(
                {"status": new_table_status}
            ).eq("id", selected_table["id"]).execute()

            st.rerun()

    else:
        st.info("No tables yet. Add your first table above.")

# =========================
# OTHER SECTIONS (coming soon)
# =========================
else:
    st.title(page)
    st.info(f"The {page} module is coming soon.")