import streamlit as st
import pandas as pd
import mysql.connector
import plotly.express as px

# --- Configuration & Setup ---
st.set_page_config(page_title="OrderIQ — Intelligence behind every order", layout="wide")

# MySQL Connection function with caching for performance
@st.cache_resource
def init_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="password", # Change this to your password
        database="olist_db"
    )

@st.cache_data(ttl=600)
def run_query(query):
    conn = init_connection()
    df = pd.read_sql(query, conn)
    return df

# --- UI & Layout ---
st.title("🛍️ Olist E-Commerce Analytics Dashboard")
st.markdown("Welcome to the Interactive Dashboard for Brazilian E-Commerce Insights.")

# Sidebar for navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Overview", "Sales Trends", "Customer Segmentation", "Delivery Analysis", "Fake Review Detector", "Price Recommender"])

if page == "Overview":
    st.header("Project Overview")
    st.write("This dashboard connects directly to our MySQL database to serve live insights.")
    
    # KPIs
    st.subheader("Key Performance Indicators (KPIs)")
    col1, col2, col3 = st.columns(3)
    
    # We would normally run queries here, but using dummy fast queries for example
    try:
        total_customers = run_query("SELECT COUNT(customer_id) as count FROM customers").iloc[0]['count']
        total_orders = run_query("SELECT COUNT(order_id) as count FROM orders").iloc[0]['count']
        total_revenue = run_query("SELECT SUM(payment_value) as sum FROM order_payments").iloc[0]['sum']

        col1.metric("Total Customers", f"{total_customers:,}")
        col2.metric("Total Orders", f"{total_orders:,}")
        col3.metric("Total Revenue", f"R$ {total_revenue:,.2f}")
    except Exception as e:
        st.error(f"Database connection error: {e}")

elif page == "Sales Trends":
    st.header("📈 Sales Trends over Time")
    query = """
    SELECT 
        DATE_FORMAT(o.order_purchase_timestamp, '%%Y-%%m') AS order_month,
        SUM(op.payment_value) AS revenue
    FROM orders o
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY order_month
    ORDER BY order_month;
    """
    try:
        df = run_query(query)
        fig = px.line(df, x='order_month', y='revenue', title='Monthly Sales Revenue')
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error("Error loading data.")

elif page == "Customer Segmentation":
    st.header("👥 Customer Segmentation")
    st.write("Displays outputs from our Machine Learning RFM Models.")
    
elif page == "Delivery Analysis":
    st.header("🚚 Delivery Delay Analysis")
    st.write("Map and charts explaining where delivery delays are happening.")

elif page == "Fake Review Detector":
    st.header("😡 Fake Review Detector (Isolation Forest)")
    st.write("Using Anomaly Detection to catch fake, robotic, or paid reviews.")
    import sys
    import os
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'module3_ml')))
    try:
        from fake_review_detector import run_fake_review_detection
        with st.spinner("Analyzing thousands of reviews for anomalies..."):
            suspicious_df = run_fake_review_detection()
        st.warning(f"Found {len(suspicious_df)} highly suspicious reviews!")
        seller_input = st.text_input("Filter by Seller ID (optional)")
        if seller_input:
            suspicious_df = suspicious_df[suspicious_df['seller_id'] == seller_input]
        st.dataframe(suspicious_df[['review_score', 'review_comment_message', 'review_status']].head(20))
    except Exception as e:
        st.error(f"Error loading model: {e}")

elif page == "Price Recommender":
    st.header("💸 AI Price Recommender (Linear Regression)")
    st.write("Find the optimal selling price based on shipping routes and product types.")
    import sys
    import os
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'module3_ml')))
    try:
        from price_recommender import train_price_recommender
        @st.cache_resource
        def load_price_engine():
            return train_price_recommender()
            
        with st.spinner("Training Linear Regression Pricing Engine..."):
            model, le_cat, le_sel, le_cust, full_df = load_price_engine()
            
        col1, col2, col3 = st.columns(3)
        with col1:
            selected_cat = st.selectbox("Product Category", le_cat.classes_)
        with col2:
            selected_seller = st.selectbox("Seller Location", le_sel.classes_)
        with col3:
            selected_customer = st.selectbox("Customer Location", le_cust.classes_)
            
        freight = st.number_input("Estimated Freight Shipping Cost (R$)", value=20)
        
        if st.button("Predict Optimal Price 🚀"):
            encoded_cat = le_cat.transform([selected_cat])[0]
            encoded_sel = le_sel.transform([selected_seller])[0]
            encoded_cust = le_cust.transform([selected_customer])[0]
            predicted_avg_price = model.predict([[encoded_cat, encoded_sel, encoded_cust, freight]])[0]
            min_price = predicted_avg_price * 0.90
            max_price = predicted_avg_price * 1.10
            st.success(f"**Recommended Average Price:** R$ {predicted_avg_price:.2f}")
            st.write(f"🟢 **Safe Selling Range:** R$ {min_price:.2f} (Min) - R$ {max_price:.2f} (Max)")

        st.subheader("Market Averages by Top Categories")
        avg_prices = full_df.groupby('product_category')['price'].mean().reset_index().head(10)
        st.bar_chart(avg_prices.set_index('product_category'))
    except Exception as e:
        st.error(f"Error loading model: {e}")

