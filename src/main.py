# app/main.py
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from apscheduler.schedulers.background import BackgroundScheduler
from src.parser_cbr import get_currency_data, update_currency_data
from src.converter import convert
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(title="Конвертер валют ЦБ РФ")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


templates = Jinja2Templates(directory="src/templates")

# Планировщик обновления курсов в 9:00 каждый день
scheduler = BackgroundScheduler()
scheduler.add_job(update_currency_data, "cron", hour=9, minute=0)
scheduler.start()

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    data = get_currency_data()
    currencies = [item["code"] for item in data["data"]] + ["RUB"]
    return templates.TemplateResponse("index.html", {"request": request, "currencies": currencies})

@app.post("/convert", response_class=HTMLResponse)
async def convert_currency(
    request: Request,
    amount: float = Form(...),
    from_currency: str = Form(...),
    to_currency: str = Form(...)
):
    try:
        result = convert(amount, from_currency, to_currency)
    except ValueError as e:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "error": str(e),
            "currencies": [c["code"] for c in get_currency_data()["data"]] + ["RUB"]
        })

    return templates.TemplateResponse("index.html", {
        "request": request,
        "result": result,
        "from_currency": from_currency,
        "to_currency": to_currency,
        "amount": amount,
        "currencies": [c["code"] for c in get_currency_data()["data"]] + ["RUB"]
    })
