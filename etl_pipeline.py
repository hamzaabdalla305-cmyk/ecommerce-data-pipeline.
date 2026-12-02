import os
import pandas as pd
from sqlalchemy import create_engine, text

# ========================================
# 1. Database connection settings
# ========================================
DB_CONFIG = {
    'user': 'postgres',
    'password': 'YOUR_PASSWORD_HERE',   # put your real password locally; never commit it
    'host': 'localhost',
    'port': '5432',
    'database': 'olist_db'
}

engine = create_engine(
    f"postgresql+psycopg2://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
    f"@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
)

# ========================================
# 2. Data folder (next to this script)
# ========================================
base_dir = os.path.dirname(os.path.abspath(__file__))
data_dir = os.path.join(base_dir, 'data')


def truncate_table(table_name):
    """Empty a table before reloading it, so the script can be re-run safely."""
    with engine.connect() as conn:
        conn.execute(text(f"TRUNCATE TABLE {table_name} CASCADE;"))
        conn.commit()


# ========================================
# 3. dim_date
# ========================================
def load_dim_date():
    truncate_table('dim_date')

    df_orders = pd.read_csv(os.path.join(data_dir, 'olist_orders_dataset.csv'))
    df_orders['order_purchase_timestamp'] = pd.to_datetime(df_orders['order_purchase_timestamp'])
    df_orders['order_estimated_delivery_date'] = pd.to_datetime(df_orders['order_estimated_delivery_date'])

    start_date = df_orders['order_purchase_timestamp'].min()
    end_date = df_orders['order_estimated_delivery_date'].max()
    print(f"Date range: from {start_date.date()} to {end_date.date()}")

    dim_date = pd.DataFrame({'full_date': pd.date_range(start=start_date, end=end_date, freq='D')})
    dim_date['date_sk'] = dim_date['full_date'].dt.strftime('%Y%m%d').astype(int)
    dim_date['year'] = dim_date['full_date'].dt.year
    dim_date['month'] = dim_date['full_date'].dt.month
    dim_date['day'] = dim_date['full_date'].dt.day
    dim_date['month_name'] = dim_date['full_date'].dt.month_name()
    dim_date['day_of_week'] = dim_date['full_date'].dt.day_name()
    dim_date['quarter'] = dim_date['full_date'].dt.quarter
    dim_date['is_weekend'] = dim_date['day_of_week'].isin(['Saturday', 'Sunday'])

    dim_date = dim_date[['date_sk', 'full_date', 'year', 'month', 'day',
                         'month_name', 'day_of_week', 'quarter', 'is_weekend']]

    dim_date.to_sql('dim_date', engine, if_exists='append', index=False)
    print(f"✅ Loaded {len(dim_date)} rows into dim_date.")
    return dim_date


# ========================================
# 4. dim_customer (keyed on customer_unique_id)
# ========================================
def load_dim_customer():
    truncate_table('dim_customer')

    df_customers = pd.read_csv(os.path.join(data_dir, 'olist_customers_dataset.csv'))
    dim_customer = df_customers[['customer_unique_id', 'customer_city',
                                 'customer_state', 'customer_zip_code_prefix']]
    dim_customer = dim_customer.drop_duplicates(subset=['customer_unique_id'])

    dim_customer.to_sql('dim_customer', engine, if_exists='append', index=False)
    print(f"✅ Loaded {len(dim_customer)} rows into dim_customer.")
    return dim_customer


# ========================================
# 5. dim_product (missing category becomes 'Unknown')
# ========================================
def load_dim_product():
    truncate_table('dim_product')

    df_products = pd.read_csv(os.path.join(data_dir, 'olist_products_dataset.csv'))
    df_translation = pd.read_csv(os.path.join(data_dir, 'product_category_name_translation.csv'))

    df_merged = df_products.merge(df_translation, on='product_category_name', how='left')
    df_merged['product_category_name_english'] = df_merged['product_category_name_english'].fillna('Unknown')

    dim_product = df_merged[['product_id', 'product_category_name_english',
                             'product_weight_g', 'product_length_cm',
                             'product_height_cm', 'product_width_cm']]

    dim_product.to_sql('dim_product', engine, if_exists='append', index=False)
    print(f"✅ Loaded {len(dim_product)} rows into dim_product.")
    return dim_product


# ========================================
# 6. dim_seller
# ========================================
def load_dim_seller():
    truncate_table('dim_seller')

    df_sellers = pd.read_csv(os.path.join(data_dir, 'olist_sellers_dataset.csv'))
    dim_seller = df_sellers[['seller_id', 'seller_city', 'seller_state']]

    dim_seller.to_sql('dim_seller', engine, if_exists='append', index=False)
    print(f"✅ Loaded {len(dim_seller)} rows into dim_seller.")
    return dim_seller


# ========================================
# 7. fact_order_items (depends on the four dimensions above)
# ========================================
def load_fact_order_items():
    truncate_table('fact_order_items')

    df_order_items = pd.read_csv(os.path.join(data_dir, 'olist_order_items_dataset.csv'))
    df_orders = pd.read_csv(os.path.join(data_dir, 'olist_orders_dataset.csv'))
    df_customers = pd.read_csv(os.path.join(data_dir, 'olist_customers_dataset.csv'))

    # Convert dates and build the date key (YYYYMMDD)
    df_orders['order_purchase_timestamp'] = pd.to_datetime(df_orders['order_purchase_timestamp'])
    df_orders['order_date_sk'] = df_orders['order_purchase_timestamp'].dt.strftime('%Y%m%d').astype(int)
    df_orders['order_delivered_customer_date'] = pd.to_datetime(df_orders['order_delivered_customer_date'])
    df_orders['order_estimated_delivery_date'] = pd.to_datetime(df_orders['order_estimated_delivery_date'])

    # Items + orders (status, date key, customer_id, delivery dates)
    df = df_order_items.merge(
        df_orders[['order_id', 'order_status', 'order_date_sk', 'customer_id',
                   'order_delivered_customer_date', 'order_estimated_delivery_date']],
        on='order_id', how='inner'
    )

    # + customers (customer_unique_id)
    df = df.merge(
        df_customers[['customer_id', 'customer_unique_id']],
        on='customer_id', how='inner'
    )

    # Surrogate keys of the dimensions, read from the database
    dim_customer_db = pd.read_sql('SELECT customer_sk, customer_unique_id FROM dim_customer', engine)
    dim_product_db = pd.read_sql('SELECT product_sk, product_id FROM dim_product', engine)
    dim_seller_db = pd.read_sql('SELECT seller_sk, seller_id FROM dim_seller', engine)

    df = df.merge(dim_customer_db, on='customer_unique_id', how='inner')
    df = df.merge(dim_product_db, on='product_id', how='inner')
    df = df.merge(dim_seller_db, on='seller_id', how='inner')

    fact_order_items = df[['order_id', 'order_item_id', 'order_status',
                           'customer_sk', 'product_sk', 'seller_sk',
                           'order_date_sk', 'price', 'freight_value',
                           'order_delivered_customer_date', 'order_estimated_delivery_date']]

    fact_order_items.to_sql('fact_order_items', engine, if_exists='append', index=False)
    print(f"✅ Loaded {len(fact_order_items)} rows into fact_order_items.")
    return fact_order_items


# ========================================
# 8. dim_reviews (order-level dimension: one row per order_id)
# ========================================
def load_dim_reviews():
    truncate_table('dim_reviews')

    # Extract: isolate the review columns
    dim_reviews = pd.read_csv(
        os.path.join(data_dir, 'olist_order_reviews_dataset.csv'),
        usecols=['review_id', 'order_id', 'review_score',
                 'review_creation_date', 'review_answer_timestamp']
    )

    # Transform: convert dates, then keep only the latest review of each order
    dim_reviews['review_creation_date'] = pd.to_datetime(dim_reviews['review_creation_date'])
    dim_reviews['review_answer_timestamp'] = pd.to_datetime(dim_reviews['review_answer_timestamp'])

    dim_reviews = dim_reviews.sort_values(
        ['review_answer_timestamp', 'review_creation_date', 'review_id'],
        ascending=False
    )
    dim_reviews = dim_reviews.drop_duplicates(subset=['order_id'], keep='first')

    # Safety check: stop the pipeline if order_id is not unique
    assert dim_reviews['order_id'].is_unique, "order_id must be unique in dim_reviews"

    dim_reviews = dim_reviews[['order_id', 'review_id', 'review_score',
                               'review_creation_date', 'review_answer_timestamp']]

    # Load (optional CSV copy: dim_reviews.to_csv('dim_reviews.csv', index=False))
    dim_reviews.to_sql('dim_reviews', engine, if_exists='append', index=False)
    print(f"✅ Loaded {len(dim_reviews)} rows into dim_reviews.")
    return dim_reviews


# ========================================
# Run: dimensions first, fact table after them
# ========================================
if __name__ == "__main__":
    print("Starting dim_date load...")
    load_dim_date()

    print("\nStarting dim_customer load...")
    load_dim_customer()

    print("\nStarting dim_product load...")
    load_dim_product()

    print("\nStarting dim_seller load...")
    load_dim_seller()

    print("\nStarting fact_order_items load...")
    load_fact_order_items()

    print("\nStarting dim_reviews load...")
    load_dim_reviews()

    print("\n[DONE] ETL pipeline completed successfully!")
