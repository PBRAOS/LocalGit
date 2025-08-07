from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse, StreamingResponse
from app.monitor import scan_and_store_changes
import sqlite3
from datetime import datetime
import csv
import io

app = FastAPI()
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
def dashboard(request: Request):
    try:
        conn = sqlite3.connect("source_monitor.db")
        c = conn.cursor()
        c.execute("SELECT DISTINCT DATE(timestamp) FROM change_log ORDER BY timestamp DESC")
        dates = [row[0] for row in c.fetchall()]
        conn.close()
        return templates.TemplateResponse("dashboard.html", {"request": request, "dates": dates, "selected_date": None, "changes": []})
    except Exception as e:
        print("ERROR IN DASHBOARD ROUTE:", e)
        raise e

@app.get("/changes/{date}")
def changes_by_date(request: Request, date: str):
    conn = sqlite3.connect("source_monitor.db")
    c = conn.cursor()
    c.execute("SELECT path, timestamp, diff FROM change_log WHERE DATE(timestamp) = ? ORDER BY path", (date,))
    changes = c.fetchall()
    conn.close()
    return templates.TemplateResponse("dashboard.html", {"request": request, "changes": changes, "selected_date": date, "dates": []})

@app.post("/run-scan")
def manual_scan():
    scan_and_store_changes()
    return RedirectResponse("/", status_code=302)

@app.get("/export/{date}")
def export_changes(date: str):
    conn = sqlite3.connect("source_monitor.db")
    c = conn.cursor()
    c.execute("SELECT path, timestamp, diff FROM change_log WHERE DATE(timestamp) = ?", (date,))
    changes = c.fetchall()
    conn.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Path', 'Timestamp', 'Diff'])
    for path, timestamp, diff in changes:
        writer.writerow([path, timestamp, diff])
    output.seek(0)
    return StreamingResponse(output, media_type="text/csv", headers={"Content-Disposition": f"attachment; filename=changes_{date}.csv"})
