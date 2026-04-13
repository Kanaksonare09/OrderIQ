import os
import pandas as pd
import mysql.connector
from mysql.connector import Error
import numpy as np

# Database Configuration
# Update with your MySQL credentials
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'password',  # Change this
    'database': 'olist_db'
}

DATA_DIR = '../../data/'

# Table mapping
# (CSV Filename, Table Name)
FILES_TO_LOAD = [
    ('olist_customers_dataset.csv', 'customers'),
    ('olist_geolocation_dataset.csv', 'geolocation'),
    ('olist_sellers_dataset.csv', 'sellers'),
    ('olist_products_dataset.csv', 'products'),
    ('product_category_name_translation.csv', 'product_category_name_translation'),
    ('olist_orders_dataset.csv', 'orders'),
    ('olist_order_items_dataset.csv', 'order_items'),
    ('olist_order_payments_dataset.csv', 'order_payments'),
    ('olist_order_reviews_dataset.csv', 'order_reviews')
]

def create_db_connection():
    try:
        connection = mysql.connector.connect(
            host=DB_CONFIG['host'],
            user=DB_CONFIG['user'],
            password=DB_CONFIG['password'],
            database=DB_CONFIG['database']
        )
        return connection
    except Error as e:
        print(f"Error connecting to MySQL Database: {e}")
        return None

def clean_data(df, table_name):
    # Handle NaN values for MySQL
    df = df.replace({np.nan: None})
    
    # Specific date conversions if needed
    date_columns = [
        'order_purchase_timestamp', 'order_approved_at', 
        'order_delivered_carrier_date', 'order_delivered_customer_date', 
        'order_estimated_delivery_date', 'shipping_limit_date',
        'review_creation_date', 'review_answer_timestamp'
    ]
    
    for col in date_columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col]).dt.strftime('%Y-%m-%d %H:%M:%S')
            df[col] = df[col].replace({'NaT': None})
            
    return df

def insert_data(connection, df, table_name):
    cursor = connection.cursor()
    columns = ", ".join(df.columns)
    placeholders = ", ".join(["%s"] * len(df.columns))
    sql = f"INSERT INTO {table_name} ({columns}) VALUES ({placeholders})"
    
    data = [tuple(row) for row in df.to_numpy()]
    
    try:
        # Use executemany for bulk insert
        # Chunking can be applied here if the dataset is too huge for memory
        chunk_size = 10000
        for i in range(0, len(data), chunk_size):
            chunk = data[i:i + chunk_size]
            cursor.executemany(sql, chunk)
            connection.commit()
            print(f"Inserted {len(chunk)} rows into {table_name}...")
        print(f"Finished inserting into {table_name}.")
    except Error as e:
        print(f"Error inserting data into {table_name}: {e}")
    finally:
        cursor.close()

def main():
    print("Starting data loading process...")
    conn = create_db_connection()
    if not conn:
        return

    for csv_file, table_name in FILES_TO_LOAD:
        file_path = os.path.join(DATA_DIR, csv_file)
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}. Please download the Kaggle dataset into the 'data' directory.")
            continue
            
        print(f"Reading {csv_file}...")
        try:
            df = pd.read_csv(file_path)
            df = clean_data(df, table_name)
            
            # For data integrity during insert, might need to disable foreign key checks temporarily if batch loading has issues
            insert_data(conn, df, table_name)
            
        except Exception as e:
             print(f"Failed to process {csv_file}: {e}")
             
    conn.close()
    print("Data loading complete.")

if __name__ == '__main__':
    main()
