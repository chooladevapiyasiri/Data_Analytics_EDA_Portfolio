from pathlib import Path
import pandas as pd

FILES = {
    "orders": "olist_orders_dataset.csv",
    "items": "olist_order_items_dataset.csv",
    "payments": "olist_order_payments_dataset.csv",
    "reviews": "olist_order_reviews_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "geolocation": "olist_geolocation_dataset.csv",
    "translation": "product_category_name_translation.csv",
}

ZIP_AS_TEXT = {
    "customers": {"customer_zip_code_prefix": str},
    "sellers": {"seller_zip_code_prefix": str},
    "geolocation": {"geolocation_zip_code_prefix": str},
}

def load_all_olist(data_dir: Path = Path("../data/raw")) -> dict[str, pd.DataFrame]:
    """Load all 9 Olist CSVs with ZIP codes preserved as strings."""
    data_dir = Path(data_dir)
    missing_files = [f for f in FILES.values() if not (data_dir / f).exists()]
    if missing_files:
        raise FileNotFoundError(
            f"Missing files in {data_dir.resolve()}: {missing_files}. "
            "Download the dataset from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce"
        )

    tables = {}
    for name, filename in FILES.items():
        frame = pd.read_csv(
            data_dir / filename,
            dtype=ZIP_AS_TEXT.get(name),
            encoding="utf-8-sig",
        )
        frame.columns = frame.columns.str.strip()
        tables[name] = frame
    return tables