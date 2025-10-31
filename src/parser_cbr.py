# app/parser_cbr.py
import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import os

URL = "https://cbr.ru/currency_base/daily/"
DATA_FILE = "app/data/currency_rates.json"

def fetch_html(url=URL):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Ошибка при загрузке страницы: {e}")
        return None

def parse_currency_table(html):
    soup = BeautifulSoup(html, "html.parser")
    table = soup.find("table", {"class": "data"})
    if not table:
        print("Не удалось найти таблицу с курсами валют.")
        return []

    data = []
    rows = table.find_all("tr")[1:]
    for row in rows:
        cols = [col.text.strip() for col in row.find_all("td")]
        if len(cols) == 5:
            _, char_code, units, currency, rate = cols
            data.append({
                "code": char_code,
                "name": currency,
                "units": int(units),
                "rate": float(rate.replace(",", ".")),
            })
    return data

def update_currency_data():
    html = fetch_html()
    if not html:
        return False

    data = parse_currency_table(html)
    if not data:
        return False

    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump({
            "updated": datetime.now().isoformat(),
            "data": data
        }, f, ensure_ascii=False, indent=4)

    print(f"[{datetime.now()}] Курсы валют обновлены.")
    return True

def get_currency_data():
    if not os.path.exists(DATA_FILE):
        update_currency_data()

    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
