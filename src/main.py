import sys
import pandas as pd
import utils

def data_report(df):
    print("\nSales Data Analysis")
    print("=" * 20 + "\n")
    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}\n")

    print("Missing value:")
    for x, y in df.count().items():
        if y < df.shape[0]:
            print(f"{x}: {df.shape[0] - y}")

    print()
    duplicate_order_id = df.duplicated(subset=["order_id"])
    print(f"Duplicate orders: {duplicate_order_id.sum()}")

# Start
# print('Fetching users...')
# try:
#     path = sys.argv[1:]
#     url = path[0]
# except IndexError:
#     print("no argument recived as file address.\nexample: 'python main.py [file_path_address]'")
#     sys.exit()

df = pd.read_csv("data/sample_data.csv")
data_report(df)

# Remove invalid product
df = df[df['product'].notna() & (df['product'] != '')]

# Remove invalid quantity
df = df[df['quantity'] > 0]
df = df[df['quantity'] <= 100]

# remove duplicate order_id
df.drop_duplicates(subset=["order_id"] , inplace=True)
df.dropna(subset=["order_id"], inplace=True)
df.sort_values(by=["order_id"], inplace=True)

# Check missing emails
df = utils.customer_normalize_email(df)

# Check customer name
df.fillna(value={"customer_name": "unknown"}, inplace=True)

# handle missing order_date
df['order_date'] = pd.to_datetime(df['order_date'], format='mixed')
df.fillna(value={"order_date": "unknown"}, inplace=True)

# fix unit price
df = utils.fix_unit_price(df)

# normalize country
df.fillna(value={"country": "unknown"}, inplace=True)
df = utils.normalize_country(df)

# add a new columns to calculate total price
df["revenue"] = df["quantity"] * df["unit_price"]


