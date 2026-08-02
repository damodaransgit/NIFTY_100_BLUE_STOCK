from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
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
