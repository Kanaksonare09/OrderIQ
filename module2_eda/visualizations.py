import pandas as pd
import mysql.connector
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt

# Database Configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'password',  # Change this
    'database': 'olist_db'
}

def get_data_from_mysql(query):
    """Retrieve data from MySQL database using pandas read_sql."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        df = pd.read_sql(query, connection)
        return df
    except Exception as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame()
    finally:
        if 'connection' in locals() and connection.is_connected():
            connection.close()

def plot_sales_trend():
    """Line chart for monthly sales revenue."""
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
    df = get_data_from_mysql(query)
    
    if not df.empty:
        fig = px.line(df, x='order_month', y='revenue', title='Monthly Sales Revenue')
        fig.show()

def plot_delivery_delay_heatmap():
    """Heatmap showing average delivery delay by state."""
    query = """
    SELECT 
        c.customer_state,
        AVG(DATEDIFF(o.order_delivered_customer_date, o.order_estimated_delivery_date)) as avg_delay
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered' 
      AND o.order_delivered_customer_date > o.order_estimated_delivery_date
    GROUP BY c.customer_state;
    """
    df = get_data_from_mysql(query)
    
    if not df.empty:
        # Simple seaborn barplot or heatmap context
        plt.figure(figsize=(12, 6))
        sns.barplot(data=df.sort_values('avg_delay', ascending=False), x='customer_state', y='avg_delay', palette='Reds_r')
        plt.title('Average Arrival Delay (Days) by State for Late Orders')
        plt.ylabel('Days Late')
        plt.show()

def main():
    print("Running EDA visualizations...")
    plot_sales_trend()
    plot_delivery_delay_heatmap()
    # Add cohort analysis and funnel charts here

if __name__ == "__main__":
    main()
