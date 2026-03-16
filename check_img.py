import requests

urls = [
    "https://m.media-amazon.com/images/I/71XmC61iVML._AC_SL1500_.jpg",
    "https://m.media-amazon.com/images/I/71XmC61iVML.jpg"
]

for url in urls:
    try:
        r = requests.head(url, timeout=10)
        print(f"URL: {url} -> Status: {r.status_code}")
    except Exception as e:
        print(f"URL: {url} -> Error: {e}")
