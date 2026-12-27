import pandas as pd
import joblib

df = pd.read_csv('Smart_Textile_Business.csv')
with open('data_info.txt', 'w') as f:
    f.write(f"Shape: {df.shape}\n")
    f.write("Columns:\n")
    for col in df.columns:
        f.write(f"  {col} ({df[col].dtype}) - Unique: {df[col].nunique()}\n")
    f.write(f"\nUnique Demand_Level: {df['Demand_Level'].unique()}\n")
    f.write(f"Unique Customer_Type: {df['Customer_Type'].unique()}\n")
    f.write(f"Unique Fabric: {df['Fabric'].unique()}\n")
    f.write(f"Unique Brand: {df['Brand'].unique()}\n")
    f.write(f"Unique City: {df['City'].unique()}\n")
    f.write(f"Unique Product_Category: {df['Product_Category'].unique()}\n")
    f.write(f"Unique Festival_Season: {df['Festival_Season'].unique()}\n")
    f.write(f"Unique Marketing_Campaign: {df['Marketing_Campaign'].unique()}\n")
    f.write(f"Unique Repeat_Customer: {df['Repeat_Customer'].unique()}\n")
    f.write(f"Unique Payment_Mode: {df['Payment_Mode'].unique()}\n")
    
    # Check models
    try:
        m1 = joblib.load('sales_model.pkl')
        f.write(f"\nSales model: {type(m1)}\n")
        if hasattr(m1, 'feature_names_in_'):
            f.write(f"Sales features: {list(m1.feature_names_in_)}\n")
    except Exception as e:
        f.write(f"Sales load error: {e}\n")
        
    try:
        m2 = joblib.load('demand_model.pkl')
        f.write(f"\nDemand model: {type(m2)}\n")
        if hasattr(m2, 'feature_names_in_'):
            f.write(f"Demand features: {list(m2.feature_names_in_)}\n")
        if hasattr(m2, 'classes_'):
            f.write(f"Demand classes: {list(m2.classes_)}\n")
    except Exception as e:
        f.write(f"Demand load error: {e}\n")
        
    try:
        m3 = joblib.load('kmeans_model.pkl')
        f.write(f"\nKmeans model: {type(m3)}\n")
        if hasattr(m3, 'cluster_centers_'):
            f.write(f"Kmeans centers:\n{m3.cluster_centers_}\n")
        if hasattr(m3, 'feature_names_in_'):
            f.write(f"Kmeans features: {list(m3.feature_names_in_)}\n")
    except Exception as e:
        f.write(f"Kmeans load error: {e}\n")

print("Inspection script completed successfully.")
