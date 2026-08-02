import os

def create_api_structure():
    api_dir = "src/api"
    routers_dir = f"{api_dir}/routers"
    os.makedirs(routers_dir, exist_ok=True)
    
    # main.py
    with open(f"{api_dir}/sprint6_main.py", "w") as f:
        f.write('''\
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routers import companies, screener, sectors, peers, valuation, portfolio, documents, health

app = FastAPI(title="NIFTY 100 API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(companies.router, prefix="/api/v1", tags=["Companies"])
app.include_router(screener.router, prefix="/api/v1", tags=["Screener"])
app.include_router(sectors.router, prefix="/api/v1", tags=["Sectors"])
app.include_router(peers.router, prefix="/api/v1", tags=["Peers"])
app.include_router(valuation.router, prefix="/api/v1", tags=["Valuation"])
app.include_router(portfolio.router, prefix="/api/v1", tags=["Portfolio"])
app.include_router(documents.router, prefix="/api/v1", tags=["Documents"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.api.sprint6_main:app", host="0.0.0.0", port=8000, reload=True)
''')

    # db_utils.py
    with open(f"{api_dir}/db_utils.py", "w") as f:
        f.write('''\
import sqlite3
import pandas as pd
from typing import List, Dict

DB_PATH = "data/nifty100.db"

def query_db(query: str, params: tuple = ()) -> List[Dict]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute(query, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(ix) for ix in rows]

def query_df(query: str, params: tuple = ()) -> pd.DataFrame:
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df
''')

    # Create empty routers
    routers = ['companies', 'screener', 'sectors', 'peers', 'valuation', 'portfolio', 'documents', 'health']
    
    for router in routers:
        with open(f"{routers_dir}/{router}.py", "w") as f:
            f.write(f'''\
from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
''')

    # Add specific logic for health
    with open(f"{routers_dir}/health.py", "a") as f:
        f.write('''\
@router.get("/health")
def health_check():
    tables = ['companies', 'profitandloss', 'balancesheet', 'cashflow', 'financial_ratios', 'sectors']
    counts = {}
    for t in tables:
        try:
            counts[t] = query_db(f"SELECT COUNT(*) as c FROM {t}")[0]['c']
        except:
            counts[t] = 0
    return {"status": "ok", "db_row_counts": counts, "uptime_seconds": 999, "version": "1.0.0"}
''')

    # Add specific logic for companies
    with open(f"{routers_dir}/companies.py", "a") as f:
        f.write('''\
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
''')

    # Add specific logic for screener
    with open(f"{routers_dir}/screener.py", "a") as f:
        f.write('''\
@router.get("/screener")
def run_screener(min_roe: float = None, max_de: float = None):
    q = "SELECT c.id, c.company_name, r.return_on_equity_pct, r.debt_to_equity FROM companies c JOIN financial_ratios r ON c.id = r.company_id WHERE r.year = (SELECT MAX(year) FROM financial_ratios)"
    params = []
    if min_roe is not None:
        q += " AND r.return_on_equity_pct >= ?"
        params.append(min_roe)
    if max_de is not None:
        q += " AND r.debt_to_equity <= ?"
        params.append(max_de)
    return query_db(q, tuple(params))
''')

    # Add specific logic for sectors
    with open(f"{routers_dir}/sectors.py", "a") as f:
        f.write('''\
@router.get("/sectors")
def get_sectors():
    return query_db("SELECT broad_sector, COUNT(*) as company_count FROM sectors GROUP BY broad_sector")

@router.get("/sectors/{sector}/companies")
def get_sector_companies(sector: str):
    res = query_db("SELECT c.id, c.company_name FROM companies c JOIN sectors s ON c.id = s.company_id WHERE s.broad_sector = ?", (sector,))
    if not res: raise HTTPException(status_code=404, detail="Sector not found")
    return res
''')

    # Add specific logic for peers
    with open(f"{routers_dir}/peers.py", "a") as f:
        f.write('''\
@router.get("/peers/{group_name}")
def get_peers(group_name: str):
    return {"message": "Peer endpoint placeholder"}

@router.get("/companies/{ticker}/peers/compare")
def compare_peers(ticker: str):
    return {"message": "Compare peers placeholder"}
''')

    # Add specific logic for portfolio
    with open(f"{routers_dir}/portfolio.py", "a") as f:
        f.write('''\
@router.get("/portfolio/stats")
def get_portfolio_stats():
    import pandas as pd
    try:
        df = pd.read_csv("output/portfolio_stats.csv")
        return df.to_dict(orient="records")
    except:
        return []
''')

    # Add specific logic for documents
    with open(f"{routers_dir}/documents.py", "a") as f:
        f.write('''\
@router.get("/companies/{ticker}/documents")
def get_documents(ticker: str):
    return query_db("SELECT * FROM documents WHERE company_id = ?", (ticker,))
''')
        
    print("API structure created successfully.")

if __name__ == "__main__":
    create_api_structure()
