import requests

hasil = requests.get("https://httpbin.org/get")

print(hasil.status_code)
print(hasil.text)