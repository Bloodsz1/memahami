import os
import requests
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("MARKETSTACK_API_KEY")
hasil = requests.get("https://api.marketstack.com/v2/eod/latest", params={"symbols": "BBCA.JK", "access_key": key})

print(hasil.status_code)
print(hasil.text)