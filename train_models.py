import pandas as pd
import numpy as np
import joblib
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.cluster import KMeans
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import r2_score, mean_absolute_error, classification_report, accuracy_score

print("Loading dataset...")
df = pd.read_csv("Smart_Textile_Business.csv")
print(f"Dataset loaded: {df.shape[0]} rows, {df.shape[1]} columns")

# Drop any duplicate rows if any
df = df.drop_duplicates()

# Features for Sales and Demand prediction
categorical_features = [
    'Customer_Type', 'City', 'Product_Category', 'Fabric', 'Brand',
    'Payment_Mode', 'Festival_Season', 'Marketing_Campaign', 'Repeat_Customer'
]

numerical_features = [
    'Quantity', 'Unit_Price', 'Discount_Percent', 'Cost_Price',
    'Inventory_Before', 'Customer_Rating'
]

feature_columns = [
    'Customer_Type', 'City', 'Product_Category', 'Fabric', 'Brand',
    'Quantity', 'Unit_Price', 'Discount_Percent', 'Cost_Price',
    'Payment_Mode', 'Festival_Season', 'Marketing_Campaign',
    'Inventory_Before', 'Customer_Rating', 'Repeat_Customer'
]

# Ensure correct types
for col in numerical_features:
    df[col] = pd.to_numeric(df[col], errors='coerce')
df['Total_Sales'] = pd.to_numeric(df['Total_Sales'], errors='coerce')

# Preprocessor for categorical and numerical features
preprocessor = ColumnTransformer(
    transformers=[
        ('cat', OneHotEncoder(handle_unknown='ignore', sparse_output=False), categorical_features),
        ('num', 'passthrough', numerical_features)
    ]
)

# -------------------------------------------------------------
# MODEL 1: Sales Prediction (Linear Regression Pipeline)
# -------------------------------------------------------------
print("\n" + "="*50)
print("TRAINING MODEL 1: Sales Prediction (Linear Regression)")
print("="*50)

X_sales = df[feature_columns]
y_sales = df['Total_Sales']

X_train_s, X_test_s, y_train_s, y_test_s = train_test_split(
    X_sales, y_sales, test_size=0.2, random_state=42
)

sales_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('regressor', LinearRegression())
])

sales_pipeline.fit(X_train_s, y_train_s)
y_pred_s = sales_pipeline.predict(X_test_s)

r2 = r2_score(y_test_s, y_pred_s)
mae = mean_absolute_error(y_test_s, y_pred_s)

print(f"Sales Model Evaluation:")
print(f"  R² Score : {r2:.4f}")
print(f"  MAE      : {mae:.2f}")

joblib.dump(sales_pipeline, "sales_model.pkl")
print("Saved sales_model.pkl successfully.")

# -------------------------------------------------------------
# MODEL 2: Demand Prediction (Random Forest Classifier Pipeline)
# -------------------------------------------------------------
print("\n" + "="*50)
print("TRAINING MODEL 2: Demand Prediction (Random Forest)")
print("="*50)

X_demand = df[feature_columns]
y_demand = df['Demand_Level']

X_train_d, X_test_d, y_train_d, y_test_d = train_test_split(
    X_demand, y_demand, test_size=0.2, random_state=42, stratify=y_demand
)

demand_pipeline = Pipeline(steps=[
    ('preprocessor', preprocessor),
    ('classifier', RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1))
])

demand_pipeline.fit(X_train_d, y_train_d)
y_pred_d = demand_pipeline.predict(X_test_d)

acc = accuracy_score(y_test_d, y_pred_d)
print(f"Demand Model Evaluation:")
print(f"  Accuracy: {acc:.4f}")
print("\nClassification Report:\n", classification_report(y_test_d, y_pred_d))

joblib.dump(demand_pipeline, "demand_model.pkl")
print("Saved demand_model.pkl successfully.")

# -------------------------------------------------------------
# MODEL 3: Customer Segmentation (K-Means Clustering)
# -------------------------------------------------------------
print("\n" + "="*50)
print("TRAINING MODEL 3: Customer Segmentation (K-Means)")
print("="*50)

cluster_features = ['Quantity', 'Total_Sales']
X_cluster = df[cluster_features]

kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
kmeans.fit(X_cluster)

centers = kmeans.cluster_centers_
print("Cluster Centers (Quantity, Total_Sales):")
for idx, center in enumerate(centers):
    print(f"  Cluster {idx}: Quantity={center[0]:.2f}, Total_Sales={center[1]:.2f}")

# Sort clusters by Total_Sales to assign meaningful names: Budget, Regular, Premium
sorted_cluster_indices = np.argsort(centers[:, 1])
cluster_mapping = {
    int(sorted_cluster_indices[0]): "Budget",
    int(sorted_cluster_indices[1]): "Regular",
    int(sorted_cluster_indices[2]): "Premium"
}

print("\nCluster to Segment Mapping based on Total_Sales rank:")
for c_idx, seg_name in cluster_mapping.items():
    print(f"  Cluster {c_idx} -> {seg_name} (Sales: {centers[c_idx][1]:.2f})")

kmeans_artifact = {
    "model": kmeans,
    "feature_names": cluster_features,
    "cluster_mapping": cluster_mapping,
    "cluster_centers": centers.tolist()
}

joblib.dump(kmeans_artifact, "kmeans_model.pkl")
print("Saved kmeans_model.pkl successfully.")

print("\nAll 3 models trained and saved successfully with scikit-learn 1.9.1!")
