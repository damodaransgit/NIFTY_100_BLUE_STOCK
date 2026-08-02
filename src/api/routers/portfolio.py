from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
@router.get("/portfolio/stats")
def get_portfolio_stats():
    import pandas as pd
    try:
        df = pd.read_csv("output/portfolio_stats.csv")
        return df.to_dict(orient="records")
    except:
        return []
