import pandas as pd
import numpy as np
import mysql.connector
from sklearn.ensemble import IsolationForest

def run_fake_review_detection():
    # 1. Connect to our MySQL database using the credentials
    connection = mysql.connector.connect(
        host='localhost',
        user='root',
        password='password', # Change to your real password
        database='olist_db'
    )
    
    # 2. Write the SQL Query to pull all review and order information
    query = """
    SELECT 
        r.review_id,
        r.review_score,
        r.review_comment_message,
        r.review_creation_date,
        o.order_delivered_customer_date,
        c.customer_unique_id,
        s.seller_id
    FROM order_reviews r
    JOIN orders o ON r.order_id = o.order_id
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN order_items oi ON o.order_id = oi.order_id
    JOIN sellers s ON oi.seller_id = s.seller_id
    WHERE o.order_status = 'delivered';
    """
    
    # 3. Ask Pandas to execute the query and bring back our table
    df = pd.read_sql(query, connection)
    
    # 4. Close the database door behind us
    connection.close()

    # --- FEATURE ENGINEERING (Creating clues/signals) ---

    # We must ensure our dates are actually treated as Date objects by pandas
    df['review_creation_date'] = pd.to_datetime(df['review_creation_date'])
    df['order_delivered_customer_date'] = pd.to_datetime(df['order_delivered_customer_date'])

    # SIGNAL 1: 5 stars but empty/very short text
    # Fill empty reviews with an empty string "" instead of "NaN" (blank void)
    df['review_comment_message'] = df['review_comment_message'].fillna("")
    # Count the length of the review text
    df['review_length'] = df['review_comment_message'].str.len()
    # If the score is 5 AND the review is shorter than 5 characters, flag it as 1 (True), else 0
    df['is_empty_5_star'] = ((df['review_score'] == 5) & (df['review_length'] < 5)).astype(int)

    # SIGNAL 2: Review left suspiciously fast
    # Calculate how many days passed between delivery and leaving the review
    df['days_to_review'] = (df['review_creation_date'] - df['order_delivered_customer_date']).dt.days
    # If they left a review on the exact same day (0 days) or before they even got it (< 0), flag it as 1
    df['fast_review'] = (df['days_to_review'] <= 0).astype(int)

    # SIGNAL 3: Same customer reviewing multiple sellers in a single day
    # Count how many reviews each customer left on each specific day
    customer_daily_reviews = df.groupby(['customer_unique_id', 'review_creation_date'])['review_id'].transform('count')
    # If they left more than 1 review in a day, flag it as suspicious (1)
    df['multiple_daily_reviews'] = (customer_daily_reviews > 1).astype(int)


    # --- MACHINE LEARNING (Isolation Forest) ---
    
    # Give the model only our 3 numeric suspicion signals to learn from
    X = df[['is_empty_5_star', 'fast_review', 'multiple_daily_reviews']]
    
    # Create the Isolation Forest model. 
    # 'contamination=0.05' tells the model: "Assume only about 5% of the reviews are fake!"
    model = IsolationForest(contamination=0.05, random_state=42)
    
    # Train the model AND make predictions at the same time
    # It returns -1 for FAKE (Anomaly) and 1 for GENUINE (Normal)
    predictions = model.fit_predict(X)
    
    # Convert predictions so it's easier to read: 'Suspicious' instead of -1, and 'Genuine' instead of 1
    df['review_status'] = np.where(predictions == -1, 'Suspicious', 'Genuine')
    
    # Filter the dataframe to only show us the Suspicious ones
    suspicious_reviews = df[df['review_status'] == 'Suspicious']
    
    # Return the clean results
    return suspicious_reviews

if __name__ == "__main__":
    # If we run this script directly, we test it by printing the first 10 suspicious reviews!
    print("Detecting fake reviews...")
    fake_df = run_fake_review_detection()
    print("Found Suspicious Reviews:")
    print(fake_df.head(10))
