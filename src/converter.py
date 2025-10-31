# app/converter.py
from src.parser_cbr import get_currency_data

def convert(amount: float, from_code: str, to_code: str):
    data = get_currency_data()["data"]

    rates = {item["code"]: item for item in data}
    rates["RUB"] = {"rate": 1.0, "units": 1}  # Добавляем рубль

    if from_code not in rates or to_code not in rates:
        raise ValueError("Неверный код валюты")

    from_rate = rates[from_code]["rate"] / rates[from_code]["units"]
    to_rate = rates[to_code]["rate"] / rates[to_code]["units"]

    return round(amount * from_rate / to_rate, 2)
