import os
from contextlib import asynccontextmanager
from typing import Optional, Dict, Any, List
import pandas as pd
import numpy as np
import joblib
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

# Global state for models and precomputed dataset statistics
ml_artifacts: Dict[str, Any] = {}
df_global: Optional[pd.DataFrame] = None
stats_cache: Dict[str, Any] = {}

DATASET_PATH = "Smart_Textile_Business.csv"
SALES_MODEL_PATH = "sales_model.pkl"
DEMAND_MODEL_PATH = "demand_model.pkl"
KMEANS_MODEL_PATH = "kmeans_model.pkl"

def load_resources():
    global ml_artifacts, df_global, stats_cache
    print("Loading ML models and dataset...")
    
    # Load dataset
    if os.path.exists(DATASET_PATH):
        df_global = pd.read_csv(DATASET_PATH)
        print(f"Dataset loaded successfully ({len(df_global)} rows).")
    else:
        print(f"Warning: {DATASET_PATH} not found.")
        df_global = pd.DataFrame()

    # Load ML models
    if os.path.exists(SALES_MODEL_PATH):
        ml_artifacts["sales_model"] = joblib.load(SALES_MODEL_PATH)
        print("Sales model loaded.")
    if os.path.exists(DEMAND_MODEL_PATH):
        ml_artifacts["demand_model"] = joblib.load(DEMAND_MODEL_PATH)
        print("Demand model loaded.")
    if os.path.exists(KMEANS_MODEL_PATH):
        ml_artifacts["kmeans_artifact"] = joblib.load(KMEANS_MODEL_PATH)
        print("KMeans model loaded.")

    # Precalculate summary stats from actual dataset
    if df_global is not None and not df_global.empty:
        total_revenue = float(df_global['Total_Sales'].sum())
        gross_profit = float(df_global['Profit'].sum())
        total_quantity = int(df_global['Quantity'].sum())
        avg_rating = round(float(df_global['Customer_Rating'].mean()), 2)
        total_orders = int(len(df_global))
        avg_order_value = round(total_revenue / max(total_orders, 1), 2)
        profit_margin = round((gross_profit / max(total_revenue, 1)) * 100, 2)

        # Monthly Revenue Trend
        df_temp = df_global.copy()
        df_temp['Invoice_Date'] = pd.to_datetime(df_temp['Invoice_Date'], errors='coerce')
        df_temp['YearMonth'] = df_temp['Invoice_Date'].dt.to_period('M').astype(str)
        monthly_sales = df_temp.groupby('YearMonth')['Total_Sales'].sum().sort_index()
        
        # Category Sales
        cat_sales = df_global.groupby('Product_Category')['Total_Sales'].sum().sort_values(ascending=False)
        
        # Demand distribution
        demand_dist = df_global['Demand_Level'].value_counts()
        
        # City Sales
        city_sales = df_global.groupby('City')['Total_Sales'].sum().sort_values(ascending=False)
        
        # Fabric Sales
        fabric_sales = df_global.groupby('Fabric')['Total_Sales'].sum().sort_values(ascending=False)

        # Customer segmentation stats
        repeat_counts = df_global['Repeat_Customer'].value_counts().to_dict()
        type_counts = df_global['Customer_Type'].value_counts().to_dict()
        payment_counts = df_global['Payment_Mode'].value_counts().to_dict()

        # Inventory analytics
        inv_by_cat = df_global.groupby('Product_Category')[['Inventory_Before', 'Inventory_After', 'Quantity']].sum()
        
        # Reports / Insights summary
        top_cats = [{"category": k, "sales": round(float(v), 2)} for k, v in cat_sales.items()]
        low_stock_threshold = 100
        low_stock_items = df_global[df_global['Inventory_After'] < low_stock_threshold][
            ['Product_Category', 'Fabric', 'Brand', 'Inventory_After', 'Demand_Level']
        ].drop_duplicates().head(10).to_dict(orient='records')

        stats_cache = {
            "summary": {
                "total_revenue": total_revenue,
                "gross_profit": gross_profit,
                "quantity_sold": total_quantity,
                "avg_rating": avg_rating,
                "total_orders": total_orders,
                "avg_order_value": avg_order_value,
                "profit_margin": profit_margin
            },
            "monthly_sales": {
                "labels": list(monthly_sales.index),
                "values": [round(float(v), 2) for v in monthly_sales.values]
            },
            "category_sales": {
                "labels": list(cat_sales.index),
                "values": [round(float(v), 2) for v in cat_sales.values]
            },
            "demand_distribution": {
                "labels": list(demand_dist.index),
                "values": [int(v) for v in demand_dist.values]
            },
            "city_sales": {
                "labels": list(city_sales.index),
                "values": [round(float(v), 2) for v in city_sales.values]
            },
            "fabric_sales": {
                "labels": list(fabric_sales.index),
                "values": [round(float(v), 2) for v in fabric_sales.values]
            },
            "customer_analytics": {
                "repeat_vs_new": repeat_counts,
                "customer_types": type_counts,
                "payment_modes": payment_counts,
                "avg_rating_by_type": df_global.groupby('Customer_Type')['Customer_Rating'].mean().round(2).to_dict()
            },
            "inventory_analytics": {
                "categories": list(inv_by_cat.index),
                "inventory_before": [int(v) for v in inv_by_cat['Inventory_Before']],
                "inventory_after": [int(v) for v in inv_by_cat['Inventory_After']],
                "quantity_sold": [int(v) for v in inv_by_cat['Quantity']],
                "low_stock_items": low_stock_items
            },
            "top_categories": top_cats,
            "dropdown_options": {
                "customer_types": sorted(df_global['Customer_Type'].unique().tolist()),
                "cities": sorted(df_global['City'].unique().tolist()),
                "product_categories": sorted(df_global['Product_Category'].unique().tolist()),
                "fabrics": sorted(df_global['Fabric'].unique().tolist()),
                "brands": sorted(df_global['Brand'].unique().tolist()),
                "payment_modes": sorted(df_global['Payment_Mode'].unique().tolist()),
                "festival_season": ["No", "Yes"],
                "marketing_campaign": ["No", "Yes"],
                "repeat_customer": ["No", "Yes"]
            }
        }
        print("Dataset statistics calculated and cached.")

@asynccontextmanager
async def lifespan(app: FastAPI):
    load_resources()
    yield

app = FastAPI(
    title="Textile Insights Pro API",
    description="Smart Textile Business Analytics Dashboard API with Machine Learning",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local development and frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------------------
# PYDANTIC SCHEMAS
# -------------------------------------------------------------

class SalesPredictionInput(BaseModel):
    customer_type: str = Field(..., alias="Customer_Type", example="Retail")
    city: str = Field(..., alias="City", example="Coimbatore")
    product_category: str = Field(..., alias="Product_Category", example="Kids Wear")
    fabric: str = Field(..., alias="Fabric", example="Cotton")
    brand: str = Field(..., alias="Brand", example="Classic")
    quantity: int = Field(..., alias="Quantity", ge=1, example=5)
    unit_price: float = Field(..., alias="Unit_Price", ge=1, example=2300)
    discount_percent: float = Field(..., alias="Discount_Percent", ge=0, le=100, example=5)
    cost_price: float = Field(..., alias="Cost_Price", ge=0, example=1350)
    payment_mode: str = Field(..., alias="Payment_Mode", example="UPI")
    festival_season: str = Field(..., alias="Festival_Season", example="No")
    marketing_campaign: str = Field(..., alias="Marketing_Campaign", example="Yes")
    inventory_before: int = Field(..., alias="Inventory_Before", ge=0, example=120)
    customer_rating: float = Field(..., alias="Customer_Rating", ge=1.0, le=5.0, example=4.2)
    repeat_customer: str = Field(..., alias="Repeat_Customer", example="No")

    class Config:
        populate_by_name = True

class DemandPredictionInput(BaseModel):
    customer_type: str = Field(..., alias="Customer_Type", example="Retail")
    city: str = Field(..., alias="City", example="Bengaluru")
    product_category: str = Field(..., alias="Product_Category", example="Dress")
    fabric: str = Field(..., alias="Fabric", example="Cotton")
    brand: str = Field(..., alias="Brand", example="Classic")
    quantity: int = Field(..., alias="Quantity", ge=1, example=7)
    unit_price: float = Field(..., alias="Unit_Price", ge=1, example=950)
    discount_percent: float = Field(..., alias="Discount_Percent", ge=0, le=100, example=20)
    cost_price: float = Field(..., alias="Cost_Price", ge=0, example=590)
    payment_mode: str = Field(..., alias="Payment_Mode", example="UPI")
    festival_season: str = Field(..., alias="Festival_Season", example="Yes")
    marketing_campaign: str = Field(..., alias="Marketing_Campaign", example="Yes")
    inventory_before: int = Field(..., alias="Inventory_Before", ge=0, example=670)
    customer_rating: float = Field(..., alias="Customer_Rating", ge=1.0, le=5.0, example=4.7)
    repeat_customer: str = Field(..., alias="Repeat_Customer", example="Yes")

    class Config:
        populate_by_name = True

class CustomerSegmentationInput(BaseModel):
    quantity: float = Field(..., alias="quantity", ge=1, example=20)
    total_sales: float = Field(..., alias="total_sales", ge=0, example=50000)

    class Config:
        populate_by_name = True

# -------------------------------------------------------------
# API ENDPOINTS
# -------------------------------------------------------------

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "dataset_loaded": df_global is not None and not df_global.empty,
        "models_loaded": {
            "sales_model": "sales_model" in ml_artifacts,
            "demand_model": "demand_model" in ml_artifacts,
            "kmeans_model": "kmeans_artifact" in ml_artifacts
        }
    }

@app.get("/api/dashboard-stats")
def get_dashboard_stats():
    if not stats_cache:
        raise HTTPException(status_code=500, detail="Dashboard stats not initialized")
    return stats_cache

@app.get("/api/options")
def get_dropdown_options():
    if "dropdown_options" in stats_cache:
        return stats_cache["dropdown_options"]
    raise HTTPException(status_code=500, detail="Options not initialized")

@app.post("/api/predict/sales")
def predict_sales(data: SalesPredictionInput):
    model = ml_artifacts.get("sales_model")
    if model is None:
        raise HTTPException(status_code=500, detail="Sales prediction model not loaded")
    
    input_dict = {
        'Customer_Type': [data.customer_type],
        'City': [data.city],
        'Product_Category': [data.product_category],
        'Fabric': [data.fabric],
        'Brand': [data.brand],
        'Quantity': [data.quantity],
        'Unit_Price': [data.unit_price],
        'Discount_Percent': [data.discount_percent],
        'Cost_Price': [data.cost_price],
        'Payment_Mode': [data.payment_mode],
        'Festival_Season': [data.festival_season],
        'Marketing_Campaign': [data.marketing_campaign],
        'Inventory_Before': [data.inventory_before],
        'Customer_Rating': [data.customer_rating],
        'Repeat_Customer': [data.repeat_customer]
    }
    input_df = pd.DataFrame(input_dict)
    try:
        prediction = model.predict(input_df)[0]
        predicted_sales = max(0.0, round(float(prediction), 2))
        
        # Calculate theoretical baseline sales
        gross_value = data.quantity * data.unit_price
        discount_amount = gross_value * (data.discount_percent / 100.0)
        expected_base = gross_value - discount_amount
        
        return {
            "predicted_sales": predicted_sales,
            "gross_value": round(gross_value, 2),
            "discount_amount": round(discount_amount, 2),
            "expected_base": round(expected_base, 2),
            "insight": f"Estimated sales volume: ₹{predicted_sales:,.2f} based on {data.quantity} units of {data.fabric} {data.product_category}."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@app.post("/api/predict/demand")
def predict_demand(data: DemandPredictionInput):
    model = ml_artifacts.get("demand_model")
    if model is None:
        raise HTTPException(status_code=500, detail="Demand prediction model not loaded")
    
    input_dict = {
        'Customer_Type': [data.customer_type],
        'City': [data.city],
        'Product_Category': [data.product_category],
        'Fabric': [data.fabric],
        'Brand': [data.brand],
        'Quantity': [data.quantity],
        'Unit_Price': [data.unit_price],
        'Discount_Percent': [data.discount_percent],
        'Cost_Price': [data.cost_price],
        'Payment_Mode': [data.payment_mode],
        'Festival_Season': [data.festival_season],
        'Marketing_Campaign': [data.marketing_campaign],
        'Inventory_Before': [data.inventory_before],
        'Customer_Rating': [data.customer_rating],
        'Repeat_Customer': [data.repeat_customer]
    }
    input_df = pd.DataFrame(input_dict)
    try:
        predicted_level = model.predict(input_df)[0]
        
        # Recommendations according to spec
        recommendations = {
            "High": "Increase inventory and prepare sufficient stock.",
            "Medium": "Maintain balanced inventory.",
            "Low": "Avoid overstocking and monitor demand."
        }
        
        return {
            "demand_level": str(predicted_level),
            "recommendation": recommendations.get(str(predicted_level), "Maintain optimal inventory levels."),
            "festival_boost": data.festival_season == "Yes",
            "campaign_active": data.marketing_campaign == "Yes"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction error: {str(e)}")

@app.post("/api/predict/segmentation")
def predict_segmentation(data: CustomerSegmentationInput):
    artifact = ml_artifacts.get("kmeans_artifact")
    if artifact is None:
        raise HTTPException(status_code=500, detail="Customer segmentation model not loaded")
    
    kmeans_model = artifact["model"]
    cluster_mapping = artifact["cluster_mapping"]
    
    input_features = np.array([[data.quantity, data.total_sales]])
    try:
        cluster_idx = int(kmeans_model.predict(input_features)[0])
        segment_name = cluster_mapping.get(cluster_idx, "Regular")
        
        recs = {
            "Budget": "Promote discount deals, bundled offers, and entry-level textile selections.",
            "Regular": "Engage with seasonal collections, repeat purchase perks, and standard rewards.",
            "Premium": "Offer premium products and loyalty benefits."
        }
        
        return {
            "cluster": cluster_idx,
            "segment": segment_name,
            "recommendation": recs.get(segment_name, "Engage customer with personalized promotions."),
            "quantity": data.quantity,
            "total_sales": data.total_sales
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Segmentation error: {str(e)}")

@app.get("/api/inventory")
def get_inventory_analytics():
    if "inventory_analytics" in stats_cache:
        return stats_cache["inventory_analytics"]
    raise HTTPException(status_code=500, detail="Inventory analytics not ready")

@app.get("/api/customer-analytics")
def get_customer_analytics():
    if "customer_analytics" in stats_cache:
        return stats_cache["customer_analytics"]
    raise HTTPException(status_code=500, detail="Customer analytics not ready")

@app.get("/api/reports")
def get_reports():
    if "top_categories" in stats_cache and "summary" in stats_cache:
        return {
            "summary": stats_cache["summary"],
            "top_categories": stats_cache["top_categories"],
            "city_sales": stats_cache["city_sales"],
            "fabric_sales": stats_cache["fabric_sales"],
            "demand_distribution": stats_cache["demand_distribution"]
        }
    raise HTTPException(status_code=500, detail="Reports data not ready")

# Mount frontend static files directory
if os.path.exists("frontend"):
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
