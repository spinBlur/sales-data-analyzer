import email_normalize
import pandas as pd
import numpy as np

### add a new column to the dataframe to store the email status
def customer_normalize_email(df):
    def normalize_email(email):
        try:
            # treat NA, empty or the literal "unknown" as missing
            if pd.isna(email) or str(email).strip() == "" or email == "unknown":
                return "unknown"
            normalized_email = email_normalize.normalize(email).normalized_address
            if pd.isna(normalized_email) or str(normalized_email).strip() == "":
                return "unknown"
            return normalized_email
        except:
            return "unknown"

    def define_email_status(email):
        # consider NA or the literal "unknown" as missing
        if pd.isna(email) or email == "unknown":
            return "missing"
        try:
            if email_normalize.normalize(email).mx_records:
                return "valid"
            else:
                return "invalid"
        except:
            return "invalid"
        
    df["customer_email"] = df["customer_email"].apply(normalize_email)
    df['email_status'] = df['customer_email'].apply(define_email_status) 

    return df

def normalize_country(df):
    # Step 1: Normalize country names
    df['country'] = df['country'].str.strip().str.title()

    # Step 2: Create a mapping of common misspellings or variations to standard country names
    country_mapping = {
        'Usa': 'United States',
        'U.S.A.': 'United States',
        'United States Of America': 'United States',
        'Uk': 'United Kingdom',
        'U.K.': 'United Kingdom',
        'England': 'United Kingdom',
        'Deutschland': 'Germany',
        'Brasil': 'Brazil',
        # Add more mappings as needed
    }

    # Step 3: Apply the mapping to the country column
    df['country'] = df['country'].replace(country_mapping)

    return df

### fix unit price
def fix_unit_price(df):

    # Step 1: Convert to numeric
    df['unit_price'] = pd.to_numeric(df['unit_price'], errors='coerce')

    # Step 2: حذف قیمت‌های منفی (غیرممکن)
    df = df[df['unit_price'] > 0]

    # Step 3: اگه قیمت خالی است، بر اساس product پر کن
    price_by_product = df.groupby('product')['unit_price'].agg(lambda x: x.mode()[0] if len(x.mode()) > 0 else np.nan)

    def fill_with_product_mode(row):
        if pd.isna(row['unit_price']) and row['product'] in price_by_product.index:
            return price_by_product[row['product']]
        return row['unit_price']

    df['unit_price'] = df.apply(fill_with_product_mode, axis=1)

    # Step 4: اگه هنوزم خالی است (محصول نامعلوم)، حذفش کن
    df = df[df['unit_price'].notna()]
    return df