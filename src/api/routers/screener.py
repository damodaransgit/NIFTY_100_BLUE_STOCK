from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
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
