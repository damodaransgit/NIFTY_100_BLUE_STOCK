"""
=============================================================================
CACHED DATA LOADER (Sprint 4)
=============================================================================
Shared database queries for the Streamlit dashboard using @st.cache_data.
=============================================================================
"""

import streamlit as st
import sqlite3
import pandas as pd
import os

DB_PATH = "data/nifty100.db"
# Ensure path works when run from root
if not os.path.exists(DB_PATH):
    DB_PATH = "../../../data/nifty100.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

@st.cache_data(ttl=600)
def get_companies():
    conn = get_connection()
    df = pd.read_sql("SELECT c.*, s.broad_sector, s.sub_sector FROM companies c LEFT JOIN sectors s ON c.id = s.company_id", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_ratios(ticker=None, year=None):
    conn = get_connection()
    query = "SELECT f.*, c.company_name, c.nse_ticker, s.broad_sector FROM financial_ratios f JOIN companies c ON f.company_id = c.id LEFT JOIN sectors s ON c.id = s.company_id WHERE 1=1"
    params = []
    
    if ticker:
        query += " AND c.nse_ticker = ?"
        params.append(ticker)
        
    if year:
        query += " AND f.year = ?"
        params.append(year)
        
    df = pd.read_sql(query, conn, params=params)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_pl(ticker=None):
    conn = get_connection()
    query = "SELECT p.*, c.nse_ticker FROM profitandloss p JOIN companies c ON p.company_id = c.id"
    if ticker:
        query += " WHERE c.nse_ticker = ?"
        df = pd.read_sql(query, conn, params=[ticker])
    else:
        df = pd.read_sql(query, conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_bs(ticker=None):
    conn = get_connection()
    query = "SELECT b.*, c.nse_ticker FROM balancesheet b JOIN companies c ON b.company_id = c.id"
    if ticker:
        query += " WHERE c.nse_ticker = ?"
        df = pd.read_sql(query, conn, params=[ticker])
    else:
        df = pd.read_sql(query, conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_cf(ticker=None):
    conn = get_connection()
    query = "SELECT c.*, com.nse_ticker FROM cashflow c JOIN companies com ON c.company_id = com.id"
    if ticker:
        query += " WHERE com.nse_ticker = ?"
        df = pd.read_sql(query, conn, params=[ticker])
    else:
        df = pd.read_sql(query, conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_sectors():
    conn = get_connection()
    df = pd.read_sql("SELECT * FROM sectors", conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_peers(group_name=None):
    conn = get_connection()
    query = "SELECT p.*, c.company_name, c.nse_ticker FROM peer_percentiles p JOIN companies c ON p.company_id = c.id"
    if group_name:
        query += " WHERE p.peer_group_name = ?"
        df = pd.read_sql(query, conn, params=[group_name])
    else:
        df = pd.read_sql(query, conn)
    conn.close()
    return df

@st.cache_data(ttl=600)
def get_capital_allocation():
    path = "output/capital_allocation.csv"
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)

@st.cache_data(ttl=600)
def get_annual_reports():
    conn = get_connection()
    query = "SELECT ar.*, c.nse_ticker, c.company_name FROM annualreports ar JOIN companies c ON ar.company_id = c.id"
    df = pd.read_sql(query, conn)
    conn.close()
    return df
