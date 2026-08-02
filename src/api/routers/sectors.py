from fastapi import APIRouter, HTTPException, Query
from src.api.db_utils import query_db, query_df
from fastapi.responses import FileResponse
import os

router = APIRouter()
@router.get("/sectors")
def get_sectors():
    return query_db("SELECT broad_sector, COUNT(*) as company_count FROM sectors GROUP BY broad_sector")

@router.get("/sectors/{sector}/companies")
def get_sector_companies(sector: str):
    res = query_db("SELECT c.id, c.company_name FROM companies c JOIN sectors s ON c.id = s.company_id WHERE s.broad_sector = ?", (sector,))
    if not res: raise HTTPException(status_code=404, detail="Sector not found")
    return res
