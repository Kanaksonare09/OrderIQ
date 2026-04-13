# OrderIQ — Intelligence behind every order 📦🧠

![Python Version](https://img.shields.io/badge/python-3.8%2B-blue.svg)
![Data Science](https://img.shields.io/badge/Data_Science-Machine_Learning-orange.svg)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red.svg)
![MySQL](https://img.shields.io/badge/Database-MySQL-lightgrey.svg)

**OrderIQ** is an end-to-end Machine Learning and Predictive Analytics platform built on top of the [Olist Brazilian E-Commerce Dataset](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). This project aims to transform raw historical shipping and review data into actionable, real-time business intelligence using predictive modeling.

---

## ✨ Core Features & Machine Learning Modules

* **😡 Fake Review Detector (Anomaly Detection)**: An `Isolation Forest` model parses through textual and temporal metadata to flag suspicious, bot-driven, or paid 5-star reviews almost instantly.
* **💸 AI Price Recommender (Linear Regression)**: Recommends optimal product pricing brackets based on historical category data, interstate logistics, and shipping costs using `LabelEncoding` and `Linear Regression`.
* **🚚 Delivery Risk Scorer (Random Forest)**: Evaluates incoming orders based on weight, distance, and purchase time to predict the probability of a delivery delay before the package ships, assigning a Low/Medium/High risk score.
* **👥 Customer Segmentation (K-Means Clustering)**: Identifies high-value customers and one-time buyers via an RFM (Recency, Frequency, Monetary) matrix.
* **📊 Live Streamlit Dashboard**: A beautiful, interactive web interface seamlessly querying the active MySQL backend.

---

## 🛠️ Technology Stack

* **Language**: Python
* **Database**: MySQL (`mysql-connector-python`)
* **Machine Learning**: Scikit-Learn (Isolation Forest, Random Forest, K-Means, Linear Regression)
* **Data Engineering**: Pandas, NumPy
* **Visualization**: Plotly, Seaborn, Matplotlib
* **Web UI / Deployment**: Streamlit

---

## 📂 Repository Structure

```text
olist-ecommerce-ds/
│
├── data/                          # Place raw Kaggle CSVs here
│
├── module1_sql/
│   ├── schema.sql                 # MySQL CREATE TABLE statements
│   ├── load_data.py               # ETL script: CSVs → MySQL
│   └── queries.sql                # Exploratory Business SQL queries
│
├── module2_eda/
│   ├── eda.ipynb                  # Jupyter Notebook for deep-dive analysis
│   └── visualizations.py          # Plotly/Seaborn charting scripts
│
├── module3_ml/
│   ├── fake_review_detector.py    # Anomaly Detection (Isolation Forest)
│   ├── price_recommender.py       # Linear Regression Pricing Engine
│   ├── customer_segmentation.py   # K-Means RFM clustering
│   ├── churn_prediction.py        # Forecasting customer retention
│   └── review_score_predictor.py  
│
├── module4_dashboard/
│   └── app.py                     # The main Streamlit web application
│
└── requirements.txt               # Library dependencies
```

---

## 🚀 How to Run Locally

### 1. Database Setup
1. Download the raw CSVs from [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) and place them into the `data/` directory.
2. Ensure you have a local MySQL server running.
3. Execute `module1_sql/schema.sql` inside your MySQL environment to build the database schema.
4. Open `module1_sql/load_data.py` and update the `password='...'` variable to your local MySQL root password.
5. Run the ETL script to populate your database:
   ```bash
   python module1_sql/load_data.py
   ```

### 2. Environment Setup
Create a virtual environment and install the required machine learning packages:
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Launch the AI Dashboard
Before running the app, ensure you update your MySQL password inside `module4_dashboard/app.py` (around line 15). Then, boot up Streamlit:
```bash
streamlit run module4_dashboard/app.py
```
*The app will automatically open in your default browser at `http://localhost:8501`*

---

## 🌟 What makes this project unique?

Unlike a standard data science assignment, this project mimics a real-world tech product:
* **Live Database:** Connects to MySQL using Python instead of just reading flat CSV files.
* **Fake Review Catcher:** Uses an advanced AI model (`Isolation Forest`) to hunt down fake, robotic 5-star reviews.
* **Business-First AI:** Predicts shipping route delays and optimal pricing to actually solve real e-commerce problems.
* **Fully Working App:** Wraps all the complex math into a beautiful, clickable Streamlit web product that anyone can use.
