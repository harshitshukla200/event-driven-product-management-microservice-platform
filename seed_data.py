import requests
import random
import time
import jwt
import datetime

API_URL = "http://localhost:8000/api/v1/products"
JWT_SECRET = "changeme"

def generate_token():
    payload = {
        "sub": "seed-script",
        "exp": datetime.datetime.utcnow() + datetime.timedelta(minutes=10)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm="HS256")

def generate_dummy_product(index):
    return {
        "name": f"Product {index}",
        "description": f"Description for product {index}",
        "price": round(random.uniform(10.0, 500.0), 2),
        "stock": random.randint(1, 100)
    }

def seed_data(count=5):
    print(f"Starting seeding of {count} products...")
    token = generate_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    for i in range(1, count + 1):
        product = generate_dummy_product(i)
        try:
            response = requests.post(API_URL, json=product, headers=headers)
            if response.status_code == 201:
                print(f"[SUCCESS] Created: {product['name']} (ID: {response.json().get('id')})")
            else:
                print(f"[FAILED] Product {i}: Status {response.status_code} - {response.text}")
        except requests.exceptions.ConnectionError:
            print(f"[ERROR] Could not connect to {API_URL}. Is the service running?")
            break
        except Exception as e:
            print(f"[ERROR] Unexpected error: {e}")
            break
        
        # Brief pause to allow gentle processing
        time.sleep(0.5)

if __name__ == "__main__":
    seed_data(10)
