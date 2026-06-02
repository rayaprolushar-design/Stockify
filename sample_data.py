import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_data():
    """Generate realistic Indian retail sample data for demo mode."""
    np.random.seed(42)
    random.seed(42)

    products = {
        "Parle-G Biscuits":      {"base": 45, "seasonal": [1.2, 1.1, 1.0, 1.0, 0.9, 0.8, 0.9, 1.0, 1.1, 1.3, 1.4, 1.5]},
        "Amul Butter 100g":      {"base": 20, "seasonal": [1.0, 1.0, 0.9, 0.9, 0.8, 0.7, 0.8, 0.9, 1.0, 1.1, 1.3, 1.2]},
        "Maggi Noodles":         {"base": 35, "seasonal": [1.1, 1.0, 1.0, 1.0, 0.9, 1.2, 1.3, 1.2, 1.0, 1.0, 1.1, 1.2]},
        "Colgate Toothpaste":    {"base": 15, "seasonal": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]},
        "Tata Tea Premium":      {"base": 25, "seasonal": [1.3, 1.2, 1.1, 1.0, 0.9, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3, 1.4]},
        "Surf Excel 500g":       {"base": 12, "seasonal": [1.0, 1.0, 1.1, 1.2, 1.1, 0.9, 0.9, 1.0, 1.1, 1.1, 1.0, 1.0]},
        "Lays Chips Classic":    {"base": 30, "seasonal": [1.1, 1.1, 1.0, 0.9, 0.9, 1.3, 1.4, 1.3, 1.0, 1.1, 1.2, 1.2]},
        "Dettol Soap":           {"base": 18, "seasonal": [1.0, 1.0, 1.0, 1.1, 1.2, 1.2, 1.1, 1.0, 1.0, 1.0, 1.0, 1.0]},
        "Haldiram Mixture":      {"base": 22, "seasonal": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.5, 1.8, 1.3]},
        "Fortune Sunflower Oil": {"base": 8,  "seasonal": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.2, 1.3, 1.1]},
        "Frooti Mango 200ml":    {"base": 10, "seasonal": [0.7, 0.7, 0.8, 1.1, 1.5, 1.8, 2.0, 1.9, 1.4, 1.0, 0.7, 0.6]},
        "Clinic Plus Shampoo":   {"base": 14, "seasonal": [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]},
    }

    prices = {
        "Parle-G Biscuits": 10,
        "Amul Butter 100g": 55,
        "Maggi Noodles": 14,
        "Colgate Toothpaste": 95,
        "Tata Tea Premium": 220,
        "Surf Excel 500g": 130,
        "Lays Chips Classic": 20,
        "Dettol Soap": 40,
        "Haldiram Mixture": 50,
        "Fortune Sunflower Oil": 175,
        "Frooti Mango 200ml": 15,
        "Clinic Plus Shampoo": 120,
    }

    records = []
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 5, 31)
    delta = timedelta(days=1)

    current = start_date
    while current <= end_date:
        month_idx = current.month - 1
        day_of_week = current.weekday()
        weekend_boost = 1.3 if day_of_week >= 5 else 1.0

        for product, meta in products.items():
            seasonal_mult = meta["seasonal"][month_idx]
            noise = np.random.normal(1.0, 0.15)
            qty = max(0, int(meta["base"] * seasonal_mult * weekend_boost * noise))

            if qty > 0:
                records.append({
                    "Date": current.strftime("%Y-%m-%d"),
                    "Product": product,
                    "Category": get_category(product),
                    "Quantity Sold": qty,
                    "Unit Price (₹)": prices[product],
                    "Revenue (₹)": qty * prices[product],
                })

        current += delta

    df = pd.DataFrame(records)
    return df


def get_category(product):
    cats = {
        "Parle-G Biscuits": "Snacks & Biscuits",
        "Amul Butter 100g": "Dairy",
        "Maggi Noodles": "Instant Food",
        "Colgate Toothpaste": "Personal Care",
        "Tata Tea Premium": "Beverages",
        "Surf Excel 500g": "Household",
        "Lays Chips Classic": "Snacks & Biscuits",
        "Dettol Soap": "Personal Care",
        "Haldiram Mixture": "Snacks & Biscuits",
        "Fortune Sunflower Oil": "Cooking Essentials",
        "Frooti Mango 200ml": "Beverages",
        "Clinic Plus Shampoo": "Personal Care",
    }
    return cats.get(product, "General")
