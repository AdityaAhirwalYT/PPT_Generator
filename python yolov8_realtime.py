import requests

url = "nav*****"  # replace with your API endpoint

try:
    response = requests.get(url, timeout=5)
    if response.status_code == 200:
        print("✅ API is running!")
    else:
        print(f"⚠️ API returned status: {response.status_code}")
except requests.exceptions.RequestException as e:
    print(f"❌ API is not reachable: {e}")
