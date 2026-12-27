import urllib.request
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

base_url = "http://127.0.0.1:8000"

def test_endpoint(url, data=None):
    try:
        if data:
            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={'Content-Type': 'application/json'}
            )
        else:
            req = urllib.request.Request(url)
        with urllib.request.urlopen(req) as resp:
            status = resp.status
            body = json.loads(resp.read().decode('utf-8'))
            return status, body
    except Exception as e:
        return 500, str(e)

print("1. Testing /api/health...")
s, b = test_endpoint(f"{base_url}/api/health")
print(f"Status: {s}, Body: {b}\n")

print("2. Testing /api/dashboard-stats...")
s, b = test_endpoint(f"{base_url}/api/dashboard-stats")
print(f"Status: {s}, Summary: {b.get('summary')}\n")

print("3. Testing /api/predict/sales...")
sales_payload = {
    "Customer_Type": "Retail",
    "City": "Coimbatore",
    "Product_Category": "Kids Wear",
    "Fabric": "Cotton",
    "Brand": "Classic",
    "Quantity": 5,
    "Unit_Price": 2306,
    "Discount_Percent": 5,
    "Cost_Price": 1348.74,
    "Payment_Mode": "UPI",
    "Festival_Season": "No",
    "Marketing_Campaign": "Yes",
    "Inventory_Before": 129,
    "Customer_Rating": 4.1,
    "Repeat_Customer": "No"
}
s, b = test_endpoint(f"{base_url}/api/predict/sales", sales_payload)
print(f"Status: {s}, Result: {b}\n")

print("4. Testing /api/predict/demand...")
demand_payload = {
    "Customer_Type": "Retail",
    "City": "Bengaluru",
    "Product_Category": "Dress",
    "Fabric": "Cotton",
    "Brand": "Classic",
    "Quantity": 7,
    "Unit_Price": 945,
    "Discount_Percent": 20,
    "Cost_Price": 589.01,
    "Payment_Mode": "UPI",
    "Festival_Season": "Yes",
    "Marketing_Campaign": "Yes",
    "Inventory_Before": 670,
    "Customer_Rating": 4.7,
    "Repeat_Customer": "Yes"
}
s, b = test_endpoint(f"{base_url}/api/predict/demand", demand_payload)
print(f"Status: {s}, Result: {b}\n")

print("5. Testing /api/predict/segmentation...")
seg_payload = {
    "quantity": 20,
    "total_sales": 50000
}
s, b = test_endpoint(f"{base_url}/api/predict/segmentation", seg_payload)
print(f"Status: {s}, Result: {b}\n")

print("All API tests completed!")
