import pandas as pd
import mysql.connector
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LinearRegression

def train_price_recommender():
    # 1. Connect to MySQL database
    connection = mysql.connector.connect(
        host='localhost', user='root', password='password', database='olist_db'
    )
    
    # 2. Query to pull price, freight, category, and states
    query = """
    SELECT 
        t.product_category_name_english AS product_category,
        s.seller_state,
        c.customer_state,
        oi.price,
        oi.freight_value
    FROM order_items oi
    JOIN products p ON oi.product_id = p.product_id
    JOIN product_category_name_translation t ON p.product_category_name = t.product_category_name
    JOIN orders o ON oi.order_id = o.order_id
    JOIN sellers s ON oi.seller_id = s.seller_id
    JOIN customers c ON o.customer_id = c.customer_id
    WHERE o.order_status = 'delivered';
    """
    
    # 3. Read into Pandas
    df = pd.read_sql(query, connection)
    connection.close()

    # --- FEATURE ENGINEERING (Label Encoding) ---
    
    # We create three separate Label Encoders
    le_category = LabelEncoder()
    le_seller = LabelEncoder()
    le_customer = LabelEncoder()
    
    # Machine Learning needs NUMBERS, not TEXT (strings).
    # Label encoding turns "Furniture" into 1, "Toys" into 2, "SP" into 3... etc.
    df['category_encoded'] = le_category.fit_transform(df['product_category'])
    df['seller_encoded'] = le_seller.fit_transform(df['seller_state'])
    df['customer_encoded'] = le_customer.fit_transform(df['customer_state'])
    
    # --- MACHINE LEARNING (Linear Regression) ---
    
    # The 'X' is the hints we will give the model. 
    # We include freight_value because high shipping cost might restrict how much people will pay for the item itself
    X = df[['category_encoded', 'seller_encoded', 'customer_encoded', 'freight_value']]
    
    # The 'y' is the answer we want it to learn how to predict: The product price!
    y = df['price']
    
    # Create the Linear Regression math model
    model = LinearRegression()
    
    # Fit (Train) the model on our data
    model.fit(X, y)
    
    # Return everything we need so our Streamlit Dashboard can use it easily later
    return model, le_category, le_seller, le_customer, df

if __name__ == "__main__":
    print("Training Price Recommender Model...")
    model, le_cat, le_sel, le_cust, df = train_price_recommender()
    print("Model successfully trained! Ready for Streamlit.")
