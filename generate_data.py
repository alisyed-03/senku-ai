from pathlib import Path
import numpy as np
import pandas as pd

# Use a fixed seed so both computers generate identical data
rng = np.random.default_rng(42)

NUM_TRANSACTIONS = 10000

products = {
    "Laptop": 950,
    "Monitor": 250,
    "Keyboard": 75,
    "Mouse": 35,
    "Headset": 120
}

regions = ["West", "East", "North", "South"]

# Generate random transaction dates
dates = rng.choice(
    pd.date_range("2025-01-01", "2026-10-31"),
    size=NUM_TRANSACTIONS
)

product_names = rng.choice(
    list(products.keys()),
    size=NUM_TRANSACTIONS
)

region_names = rng.choice(
    regions,
    size=NUM_TRANSACTIONS
)

quantities = rng.integers(
    1, 6, size=NUM_TRANSACTIONS
)

# Calculate revenue
revenues = []

for product, quantity in zip(product_names, quantities):
    price = products[product]
    revenues.append(round(price * quantity, 2))

# Create the dataset
df = pd.DataFrame({
    "order_id": range(1, NUM_TRANSACTIONS + 1),
    "order_date": pd.to_datetime(dates).strftime("%Y-%m-%d"),
    "product": product_names,
    "region": region_names,
    "quantity": quantities,
    "revenue": revenues
})

# Save the CSV file
Path("data").mkdir(exist_ok=True)
df.to_csv("data/sales.csv", index=False)

print(f"Successfully generated {len(df)} transactions!")
print(df.head())