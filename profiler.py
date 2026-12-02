
import os
import pandas as pd


class DataProfiler:
    """
    Class for performing Data Profiling on Olist CSV files.
    Covers: general structure, missing values, duplicates,
    cardinality, numerical statistics, and date column validity.
    """

    def __init__(self, file_name):
        self.file_name = file_name
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.file_path = os.path.join(base_dir, 'data', file_name)
        self.df = self._load_data()

    def _load_data(self):
        """Load the CSV file into a Pandas DataFrame."""
        try:
            return pd.read_csv(self.file_path)
        except Exception as e:
            print(f"Error reading file {self.file_name}: {e}")
            return None

    def check_structure_and_completeness(self):
        """Check the basic structure, missing values, and duplicates."""
        if self.df is None:
            return

        print(f"\n{'='*50}")
        print(f"Data Quality Report: {self.file_name}")
        print(f"{'='*50}")

        print("\n[1] Completeness & Duplicates:")
        print(f"- Total rows: {self.df.shape[0]}")
        print(f"- Total columns: {self.df.shape[1]}")
        print(f"- Duplicate rows: {self.df.duplicated().sum()}")

        missing_data = self.df.isnull().sum()
        missing_data = missing_data[missing_data > 0]

        if not missing_data.empty:
            print("\nMissing Values:")
            missing_pct = (missing_data / len(self.df)) * 100
            print(pd.concat([
                missing_data.rename('Count'),
                missing_pct.round(2).rename('% Missing')
            ], axis=1))
        else:
            print("\nNo missing values (Nulls).")

    def check_cardinality(self):
        """Check unique values per column and suggest Primary Key candidates."""
        if self.df is None:
            return

        print("\n[2] Cardinality (Unique Values per Column):")
        print(self.df.nunique())

        pk_candidates = [
            col for col in self.df.columns
            if self.df[col].nunique() == len(self.df)
        ]

        print(f"\nPossible Primary Key candidates: {pk_candidates}")

    def check_descriptive_statistics(self):
        """Generate descriptive statistics for numerical columns."""
        if self.df is None:
            return

        print("\n[3] Descriptive Statistics for Numeric Columns:")
        numeric_cols = self.df.select_dtypes(include=['number'])

        if not numeric_cols.empty:
            print(numeric_cols.describe().round(2))
        else:
            print("- No numeric columns found for descriptive statistics.")

    def check_data_validity(self):
        """Check the data types and validity of date-related columns."""
        if self.df is None:
            return

        print("\n[4] Data Validity and Data Types:")

        date_suspects = [
            col for col in self.df.columns
            if any(kw in col.lower() for kw in ['date', 'time', '_at'])
        ]

        for col in date_suspects:
            col_type = self.df[col].dtype

            if col_type == 'object':
                print(
                    f"Warning: Column '{col}' contains date-related "
                    "values but is stored as text and may need "
                    "conversion to Datetime."
                )
            else:
                print(
                    f"Column '{col}' has a recognized data type "
                    f"({col_type})."
                )

    def run_full_profile(self):
        """Run all profiling checks sequentially."""
        if self.df is not None:
            self.check_structure_and_completeness()
            self.check_cardinality()
            self.check_descriptive_statistics()
            self.check_data_validity()

            print(f"\n{'='*50}\n")
            return self.df

        return None


# ========================================
# Main Execution: Profile All Nine Tables
# ========================================

if __name__ == "__main__":

    customers_profiler = DataProfiler('olist_customers_dataset.csv')
    df_customers = customers_profiler.run_full_profile()

    geolocation_profiler = DataProfiler('olist_geolocation_dataset.csv')
    df_geolocation = geolocation_profiler.run_full_profile()

    order_items_profiler = DataProfiler('olist_order_items_dataset.csv')
    df_order_items = order_items_profiler.run_full_profile()

    order_payments_profiler = DataProfiler('olist_order_payments_dataset.csv')
    df_order_payments = order_payments_profiler.run_full_profile()

    order_reviews_profiler = DataProfiler('olist_order_reviews_dataset.csv')
    df_order_reviews = order_reviews_profiler.run_full_profile()

    orders_profiler = DataProfiler('olist_orders_dataset.csv')
    df_orders = orders_profiler.run_full_profile()

    products_profiler = DataProfiler('olist_products_dataset.csv')
    df_products = products_profiler.run_full_profile()

    sellers_profiler = DataProfiler('olist_sellers_dataset.csv')
    df_sellers = sellers_profiler.run_full_profile()

    category_translation_profiler = DataProfiler(
        'product_category_name_translation.csv'
    )
    df_category_translation = category_translation_profiler.run_full_profile()

