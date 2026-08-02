from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
@router.get("/companies/{ticker}/documents")
def get_documents(ticker: str):
    return query_db("SELECT * FROM documents WHERE company_id = ?", (ticker,))
