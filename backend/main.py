from fastapi import FastAPI, UploadFile, File
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import sqlite3
import pandas as pd
import os

app = FastAPI()

# --- DATABASE ---
DB_FILE = os.path.join(os.path.dirname(__file__), "database.db")
conn = sqlite3.connect(DB_FILE, check_same_thread=False)
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS purchases (
    EmployeeName TEXT,
    Product TEXT,
    Quantity INTEGER,
    Price REAL,
    Date TEXT
)
""")
conn.commit()

# --- STATIC FILES ---
STATIC_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# --- REDIRECT ROOT TO DASHBOARD ---
@app.get("/")
def root():
    return RedirectResponse(url="/static/dashboard.html")

# --- UPLOAD EXCEL ---
@app.post("/upload-excel")
async def upload_excel(file: UploadFile = File(...)):
    try:
        if not file.filename.endswith((".xlsx", ".xls")):
            return JSONResponse(content={"error": "File must be Excel (.xlsx or .xls)"})
        
        df = pd.read_excel(file.file)

        # Validate columns
        required_columns = ["EmployeeName", "Product", "Quantity", "Price", "Date"]
        if not all(col in df.columns for col in required_columns):
            return JSONResponse(content={"error": f"Excel must contain columns: {', '.join(required_columns)}"})

        # Save to SQLite
        df.to_sql("purchases", conn, if_exists="replace", index=False)

        return JSONResponse(content={"message": f"Excel '{file.filename}' uploaded successfully"})
    except Exception as e:
        return JSONResponse(content={"error": str(e)})

# --- GET EMPLOYEES ---
@app.get("/employees")
def get_employees():
    try:
        c = conn.cursor()
        c.execute("SELECT DISTINCT EmployeeName FROM purchases")
        rows = [row[0] for row in c.fetchall()]
        return {"employees": rows}
    except Exception as e:
        return {"error": str(e)}

# --- GET PURCHASES BY EMPLOYEE ---
@app.get("/purchases/{employee_name}")
def get_purchases(employee_name: str):
    try:
        c = conn.cursor()
        c.execute("SELECT * FROM purchases WHERE EmployeeName=?", (employee_name,))
        rows = c.fetchall()
        data = []
        for r in rows:
            data.append({
                "EmployeeName": r[0],
                "Product": r[1],
                "Quantity": r[2],
                "Price": r[3],
                "Date": r[4]
            })
        return {"purchases": data}
    except Exception as e:
        return {"error": str(e)}
