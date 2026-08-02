from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
@router.get("/companies")
def get_companies(sector: str = None, search: str = None):
    q = "SELECT c.id, c.company_name, s.broad_sector FROM companies c LEFT JOIN sectors s ON c.id = s.company_id WHERE 1=1"
    params = []
    if sector:
        q += " AND s.broad_sector = ?"
        params.append(sector)
    if search:
        q += " AND (c.id LIKE ? OR c.company_name LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])
    return query_db(q, tuple(params))

@router.get("/companies/{ticker}")
def get_company(ticker: str):
    res = query_db("SELECT * FROM companies WHERE id = ?", (ticker,))
    if not res: raise HTTPException(status_code=404, detail="Company not found")
    return res[0]

@router.get("/companies/{ticker}/pl")
def get_company_pl(ticker: str):
    return query_db("SELECT * FROM profitandloss WHERE company_id = ? ORDER BY year", (ticker,))
    
@router.get("/companies/{ticker}/bs")
def get_company_bs(ticker: str):
    return query_db("SELECT * FROM balancesheet WHERE company_id = ? ORDER BY year", (ticker,))
    
@router.get("/companies/{ticker}/cashflow")
def get_company_cf(ticker: str):
    return query_db("SELECT * FROM cashflow WHERE company_id = ? ORDER BY year", (ticker,))

@router.get("/companies/{ticker}/ratios")
def get_company_ratios(ticker: str):
    return query_db("SELECT * FROM financial_ratios WHERE company_id = ? ORDER BY year", (ticker,))

@router.get("/companies/{ticker}/tearsheet")
def get_tearsheet(ticker: str):
    path = f"reports/tearsheets/{ticker}_tearsheet.pdf"
    if not os.path.exists(path): raise HTTPException(status_code=404, detail="Tearsheet not found")
    return FileResponse(path, media_type="application/pdf", filename=f"{ticker}_tearsheet.pdf")
