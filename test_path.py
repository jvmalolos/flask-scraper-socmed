import requests
print(requests.get("https://api.twitter.com/2/openapi.json", timeout=20).status_code)