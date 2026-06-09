import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

def generate_ecommerce_data(num_rows=5000):
    print(f"Generating {num_rows} records of raw e-commerce data...")
    
    # 1. Base entities
    segments = ['Consumer', 'Corporate', 'Home Office']
    payment_methods = ['Credit Card', 'PayPal', 'Debit Card', 'Cash on Delivery']
    
    regions_states_cities = {
        'East': {
            'New York': ['New York City', 'Buffalo', 'Rochester'],
            'Pennsylvania': ['Philadelphia', 'Pittsburgh'],
            'Massachusetts': ['Boston', 'Worcester']
        },
        'West': {
            'California': ['Los Angeles', 'San Francisco', 'San Diego', 'San Jose'],
            'Washington': ['Seattle', 'Spokane'],
            'Oregon': ['Portland', 'Eugene']
        },
        'Central': {
            'Illinois': ['Chicago', 'Naperville'],
            'Texas': ['Houston', 'Dallas', 'Austin', 'San Antonio'],
            'Michigan': ['Detroit', 'Grand Rapids']
        },
        'South': {
            'Florida': ['Miami', 'Orlando', 'Tampa'],
            'Georgia': ['Atlanta', 'Savannah'],
            'North Carolina': ['Charlotte', 'Raleigh']
        }
    }
    
    products_db = {
        'Technology': {
            'Phones': [('iPhone 15', 999.00), ('Samsung Galaxy S24', 899.00), ('Google Pixel 8', 699.00), ('OnePlus 12', 799.00)],
            'Accessories': [('Wireless Mouse', 29.99), ('Mechanical Keyboard', 89.99), ('USB-C Hub', 39.99), ('Noise Cancelling Headphones', 199.99)],
            'Copiers': [('Canon ImageRunner', 1499.99), ('HP LaserJet Pro', 599.99), ('Brother Mono Laser', 299.99)],
            'Machines': [('3D Printer Pro', 799.99), ('Office Shredder Heavy Duty', 249.99)]
        },
        'Furniture': {
            'Chairs': [('Ergonomic Office Chair', 249.99), ('Executive Leather Chair', 349.99), ('Mesh Task Chair', 129.99)],
            'Tables': [('Standing Desk Birch', 499.99), ('Conference Table Oval', 799.99), ('Wooden Coffee Table', 189.99)],
            'Bookcases': [('5-Shelf Wooden Bookcase', 149.99), ('Metal Frame Bookshelf', 119.99)],
            'Furnishings': [('LED Desk Lamp', 34.99), ('Anti-Fatigue Floor Mat', 45.00), ('Desk Organizer Set', 25.00)]
        },
        'Office Supplies': {
            'Paper': [('Premium Printer Paper Ream', 7.99), ('Cardstock Paper Pack', 12.50)],
            'Binders': [('3-Ring View Binder 2-inch', 5.50), ('Heavy Duty Binder 3-inch', 8.99)],
            'Art': [('Colored Pencil Set 48ct', 19.99), ('Dry Erase Markers 12ct', 14.50), ('Sketchbook A4', 9.99)],
            'Envelopes': [('Self-Seal Mailing Envelopes 100ct', 11.99), ('Bubble Mailers Pack of 25', 15.99)],
            'Fasteners': [('Paperclips Jumbo 1000ct', 4.99), ('Binder Clips Assorted 100ct', 6.50)]
        }
    }
    
    # Generate customer bank
    customer_bank = []
    first_names = ['James', 'Mary', 'John', 'Patricia', 'Robert', 'Jennifer', 'Michael', 'Linda', 'William', 'Elizabeth',
                   'David', 'Barbara', 'Richard', 'Susan', 'Joseph', 'Jessica', 'Thomas', 'Sarah', 'Charles', 'Karen']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
                  'Hernandez', 'Lopez', 'Gonzalez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin']
    
    for i in range(500):
        c_id = f"CS-{10000 + i}"
        c_name = f"{random.choice(first_names)} {random.choice(last_names)}"
        c_segment = random.choice(segments)
        customer_bank.append((c_id, c_name, c_segment))
        
    # Generate transactions
    data = []
    start_date = datetime(2023, 1, 1)
    
    for i in range(num_rows):
        order_id = f"EC-{2023 + random.randint(0,2)}-{100000 + i}"
        
        # Date generation with seasonal patterns (higher volume in Nov-Dec, Q4)
        day_offset = random.randint(0, 1094) # Spans 3 years (2023, 2024, 2025)
        order_date = start_date + timedelta(days=day_offset)
        
        # Boost order frequency in November and December (holiday shopping)
        month = order_date.month
        if month in [11, 12] and random.random() < 0.35:
            # Add another order on the same day or close by to simulate holiday rush
            order_date = order_date + timedelta(hours=random.randint(0, 23))
        
        cust = random.choice(customer_bank)
        cust_id, cust_name, cust_segment = cust
        
        region = random.choice(list(regions_states_cities.keys()))
        state = random.choice(list(regions_states_cities[region].keys()))
        city = random.choice(regions_states_cities[region][state])
        
        category = random.choice(list(products_db.keys()))
        subcat = random.choice(list(products_db[category].keys()))
        prod_tuple = random.choice(products_db[category][subcat])
        prod_name, base_price = prod_tuple
        prod_id = f"{category[:3].upper()}-{subcat[:3].upper()}-{random.randint(1000, 9999)}"
        
        quantity = random.choices(
            population=[1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            weights=[30, 25, 15, 10, 8, 5, 3, 2, 1, 1],
            k=1
        )[0]
        
        # Discount policy: more discounts during holidays (Nov-Dec) and on specific categories
        if month in [11, 12]:
            discount = random.choices([0.0, 0.1, 0.2, 0.3, 0.5], weights=[20, 20, 30, 20, 10], k=1)[0]
        else:
            discount = random.choices([0.0, 0.1, 0.15, 0.2, 0.3], weights=[50, 20, 15, 10, 5], k=1)[0]
            
        sales = round(base_price * quantity * (1 - discount), 2)
        
        # Calculate profit with some noise: profit margin varies by category
        # Cost is roughly 50% to 75% of base price
        cost_multiplier = {
            'Technology': 0.60,
            'Furniture': 0.75,
            'Office Supplies': 0.45
        }[category]
        
        cost = base_price * quantity * cost_multiplier
        profit = round(sales - cost, 2)
        
        payment = random.choice(payment_methods)
        
        data.append({
            'Order_ID': order_id,
            'Order_Date': order_date.strftime('%Y-%m-%d'),
            'Customer_ID': cust_id,
            'Customer_Name': cust_name,
            'Segment': cust_segment,
            'Region': region,
            'State': state,
            'City': city,
            'Product_ID': prod_id,
            'Category': category,
            'Sub_Category': subcat,
            'Product_Name': prod_name,
            'Sales': sales,
            'Quantity': quantity,
            'Discount': discount,
            'Profit': profit,
            'Payment_Method': payment
        })
        
    df = pd.DataFrame(data)
    
    # 2. Injecting Anomalies (For cleaning exercise)
    print("Injecting duplicate rows, missing values, and outliers...")
    
    # A. Inject duplicate records (about 1.5% of rows)
    dup_indices = random.sample(range(num_rows), int(num_rows * 0.015))
    duplicates = df.iloc[dup_indices].copy()
    # Randomly change Order_ID slightly or keep exactly identical (we keep identical to teach df.duplicated())
    df = pd.concat([df, duplicates], ignore_index=True)
    
    # B. Inject missing values (NaNs)
    # Segment: 1% missing
    seg_nan_idx = random.sample(range(len(df)), int(len(df) * 0.01))
    df.loc[seg_nan_idx, 'Segment'] = np.nan
    
    # Customer_Name: 0.5% missing
    name_nan_idx = random.sample(range(len(df)), int(len(df) * 0.005))
    df.loc[name_nan_idx, 'Customer_Name'] = np.nan
    
    # Profit: 0.8% missing (can be calculated or imputed)
    profit_nan_idx = random.sample(range(len(df)), int(len(df) * 0.008))
    df.loc[profit_nan_idx, 'Profit'] = np.nan
    
    # C. Inject outliers / noise
    # Add a few negative sales values (impossible, representing return/refund errors or entry errors)
    neg_sales_idx = random.sample(range(len(df)), 5)
    df.loc[neg_sales_idx, 'Sales'] = df.loc[neg_sales_idx, 'Sales'] * -1
    
    # Add a few astronomical quantities (typo errors like typing 500 instead of 5)
    qty_outlier_idx = random.sample(range(len(df)), 4)
    df.loc[qty_outlier_idx, 'Quantity'] = df.loc[qty_outlier_idx, 'Quantity'] * 100
    # Update sales and profit accordingly for these outliers
    for idx in qty_outlier_idx:
        q = df.loc[idx, 'Quantity']
        bp = 20.0 # arbitrary average base price
        disc = df.loc[idx, 'Discount']
        df.loc[idx, 'Sales'] = round(bp * q * (1 - disc), 2)
        df.loc[idx, 'Profit'] = round(df.loc[idx, 'Sales'] - (bp * q * 0.5), 2)
        
    # Shuffle dataframe to mix duplicates and missing values
    df = df.sample(frac=1).reset_index(drop=True)
    
    return df

if __name__ == "__main__":
    df = generate_ecommerce_data(5000)
    output_file = 'ecommerce_sales_data.csv'
    df.to_csv(output_file, index=False)
    print(f"Dataset successfully created and saved as '{output_file}'!")
    print(f"Dataset shape: {df.shape}")
    print(f"Number of duplicate rows: {df.duplicated().sum()}")
    print("\nMissing values per column:")
    print(df.isnull().sum())
    print("\nSample records:")
    print(df.head())
