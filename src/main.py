import sys, math
import pandas as pd
import utils
import os
import matplotlib.pyplot as plt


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
print('Fetching users...')
try:
    path = sys.argv[1:]
    url = path[0]
except IndexError:
    print("no argument recived as file address.\nexample: 'python src/main.py [file_path_address]'")
    sys.exit()

df = pd.read_csv(url, encoding='utf-8')
data_report(df)

print("clean data ...")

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
# Convert to datetime, coercing errors to NaT, then drop rows with NaT
df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce', format='mixed')
df.dropna(subset=['order_date'], inplace=True)

# fix unit price
df = utils.fix_unit_price(df)

# normalize country
df.fillna(value={"country": "unknown"}, inplace=True)
df = utils.normalize_country(df)

# add a new columns to calculate total price
df["revenue"] = df["quantity"] * df["unit_price"]

# Generate sales report
print("\nGenerating sales report...")
total_orders = df['order_id'].nunique()
total_revenue = df['revenue'].sum()
avg_order_value = total_revenue / total_orders
top_products = df.groupby('product')['revenue'].sum()
top_countries = df.groupby('country')['revenue'].sum()
# monthly_revenue = df.sort_values(by=["order_date"]).groupby(df['order_date'].dt.month_name())['revenue'].sum()
month_name = df['order_date'].dt.month_name()
monthly_revenue = df.groupby(month_name)['revenue'].sum()
month_order = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
orderd_monthly_revenue = monthly_revenue.reindex(month_order)



def format_currency(x):
    return "${:,.2f}".format(x)

os.makedirs('output', exist_ok=True)

with open("output/report.txt", "w") as f:
    f.write("Sales Report\n")
    f.write("============\n\n")
    f.write(f"Total Orders: {total_orders}\n")
    f.write(f"Total Revenue: {format_currency(total_revenue)}\n")
    f.write(f"Average Order Value: {format_currency(avg_order_value)}\n\n")
    f.write("Top Products by Revenue:\n")
    f.write(top_products.nlargest(3).apply(format_currency).to_string() + "\n\n")
    f.write("Top Countries by Revenue:\n")
    f.write(top_countries.nlargest(3).apply(format_currency).to_string() + "\n\n")
    f.write("Monthly Revenue:\n")
    f.write(orderd_monthly_revenue.apply(format_currency).to_string() + "\n")
    f.write("\nBusiness Insights\n")
    f.write("=================\n\n")
    f.write(f"1. {top_countries.nlargest(1).index[0]} is the top country by revenue, approximately %{math.floor(top_countries.nlargest(1).iloc[0]*100/total_revenue)} of total revenue.\n")
    f.write(f"2. {top_products.nlargest(1).index[0]} is the best-selling product, approximately %{math.floor(top_products.nlargest(1).iloc[0]*100/total_revenue)} of total revenue.\n")
    f.write(f"3. The average order value of {format_currency(avg_order_value)} indicates the typical spending per order.\n")
    f.write(f"4. Monthly revenue trends show that {orderd_monthly_revenue.idxmax()} had the highest revenue, while {orderd_monthly_revenue.idxmin()} had the lowest.\n")

print("Report generated successfully in output/report.txt")

print("\nGenerating cleaned data CSV...")

# Save the cleaned data to a new CSV file
df.to_csv("output/cleaned_data.csv", index=False)

print("Cleaned data saved successfully in output/cleaned_data.csv")

top_countries.nlargest(5).plot.pie(y='country', legend=True, title='Top countries', figsize=(7, 5), ylabel='', xlabel='')
plt.savefig('output/top_countries.png')

plt.clf()
top_products.nlargest(10).plot.bar(x='product', y='revenue', figsize=(10, 10))
plt.savefig('output/top_products.png')

orderd_monthly_revenue.plot(kind='bar', title='Monthly Revenue', ylabel='Revenue', xlabel='Month')
plt.savefig('output/monthly_revenue.png')
