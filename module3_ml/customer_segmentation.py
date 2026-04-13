import pandas as pd
import mysql.connector
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, mean_squared_error
import joblib

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'password',
    'database': 'olist_db'
}

def get_data_from_mysql(query):
    connection = mysql.connector.connect(**DB_CONFIG)
    df = pd.read_sql(query, connection)
    connection.close()
    return df

def perform_rfm_segmentation():
    """Customer Segmentation using RFM & KMeans."""
    print("Performing RFM Segmentation...")
    query = """
    SELECT 
        c.customer_unique_id,
        MAX(o.order_purchase_timestamp) as last_order_date,
        COUNT(DISTINCT o.order_id) as frequency,
        SUM(op.payment_value) as monetary
    FROM customers c
    JOIN orders o ON c.customer_id = o.customer_id
    JOIN order_payments op ON o.order_id = op.order_id
    WHERE o.order_status = 'delivered'
    GROUP BY c.customer_unique_id
    """
    df = get_data_from_mysql(query)
    
    # Calculate Recency (using max date in dataset as 'today')
    max_date = pd.to_datetime(df['last_order_date']).max()
    df['recency'] = (max_date - pd.to_datetime(df['last_order_date'])).dt.days
    
    # Filter valid RFM
    rfm = df[['recency', 'frequency', 'monetary']].dropna()
    
    # Scale Data
    scaler = StandardScaler()
    rfm_scaled = scaler.fit_transform(rfm)
    
    # KMeans
    kmeans = KMeans(n_clusters=4, random_state=42)
    df['cluster'] = kmeans.fit_predict(rfm_scaled)
    
    print("Segmentation done. Cluster counts:")
    print(df['cluster'].value_counts())
    
    # Save the model
    joblib.dump(kmeans, 'kmeans_model.pkl')
    joblib.dump(scaler, 'rfm_scaler.pkl')

def build_churn_model():
    """Predict if a customer will churn (classification)."""
    # Note: Defining churn in e-commerce can be tricky. 
    # For this dataset, we can define churn as not returning after 6 months.
    print("Building Churn Prediction Model...")
    pass # To be implemented

def build_review_predictor():
    """Predict review scores from order features (regression/classification)."""
    print("Building Review Score Predictor...")
    pass # To be implemented

if __name__ == "__main__":
    perform_rfm_segmentation()
    # build_churn_model()
    # build_review_predictor()
