import json
import requests

url = "https://fakestoreapi.com/products"

response = requests.get(url)

response.raise_for_status()

data = response.json()

with open("data/products.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4)

print("Products saved successfully.")