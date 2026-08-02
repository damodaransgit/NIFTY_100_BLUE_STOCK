"""
=============================================================================
SECTOR REPORT GENERATOR (Sprint 5)
=============================================================================
Generates 11 sector PDFs in reports/sector.
=============================================================================
"""

import sqlite3
import pandas as pd
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

DB_PATH = "data/nifty100.db"
OUTPUT_DIR = "reports/sector"

def generate_sector_report(sector, df):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    clean_name = "".join([c for c in sector if c.isalpha() or c.isspace()]).strip()
    pdf_path = f"{OUTPUT_DIR}/{clean_name}_report.pdf"
    
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=20, leftMargin=20, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=18, textColor=colors.whitesmoke, backColor=colors.darkblue, alignment=1, spaceAfter=20, padding=10)
    
    elements = []
    
    elements.append(Paragraph(f"<b>{sector}</b> - Sector Intelligence Report", header_style))
    
    # Median KPIs
    elements.append(Paragraph("<b>Sector Medians</b>", styles['Heading2']))
    
    medians = df[['return_on_equity_pct', 'debt_to_equity', 'net_profit_margin_pct', 'revenue_cagr_5yr']].median()
    
    med_data = [
        ["Median ROE", f"{medians['return_on_equity_pct']:.1f}%", "Median D/E", f"{medians['debt_to_equity']:.2f}"],
        ["Median NPM", f"{medians['net_profit_margin_pct']:.1f}%", "Median Rev CAGR", f"{medians['revenue_cagr_5yr']:.1f}%"]
    ]
    t_med = Table(med_data, colWidths=[120, 100, 120, 100])
    t_med.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.lightgrey),
        ('GRID', (0,0), (-1,-1), 1, colors.white),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('ALIGN', (0,0), (-1,-1), 'CENTER')
    ]))
    elements.append(t_med)
    elements.append(Spacer(1, 20))
    
    # Company List Table
    elements.append(Paragraph("<b>Company Comparison</b>", styles['Heading2']))
    
    table_data = [["Company", "ROE %", "D/E", "FCF (Cr)", "NPM %", "Rev CAGR"]]
    for _, row in df.iterrows():
        table_data.append([
            row['company_name'][:20],
            f"{row['return_on_equity_pct']:.1f}" if pd.notna(row['return_on_equity_pct']) else "-",
            f"{row['debt_to_equity']:.2f}" if pd.notna(row['debt_to_equity']) else "-",
            f"{row['free_cash_flow_cr']:,.0f}" if pd.notna(row['free_cash_flow_cr']) else "-",
            f"{row['net_profit_margin_pct']:.1f}" if pd.notna(row['net_profit_margin_pct']) else "-",
            f"{row['revenue_cagr_5yr']:.1f}" if pd.notna(row['revenue_cagr_5yr']) else "-"
        ])
        
    t_comp = Table(table_data, colWidths=[150, 60, 60, 80, 60, 80])
    t_comp.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.darkblue),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('BACKGROUND', (0,1), (-1,-1), colors.beige),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
    ]))
    elements.append(t_comp)
    
    doc.build(elements)

def batch_sectors():
    print("=== BATCH GENERATING SECTOR REPORTS ===")
    conn = sqlite3.connect(DB_PATH)
    ratios = pd.read_sql("SELECT r.*, c.company_name, s.broad_sector FROM financial_ratios r JOIN companies c ON r.company_id = c.id LEFT JOIN sectors s ON c.id = s.company_id", conn)
    conn.close()
    
    latest_year = ratios['year'].max()
    latest_ratios = ratios[ratios['year'] == latest_year]
    
    sectors = latest_ratios['broad_sector'].dropna().unique()
    
    count = 0
    for sector in sectors:
        sector_df = latest_ratios[latest_ratios['broad_sector'] == sector]
        generate_sector_report(sector, sector_df)
        count += 1
        
    print(f"Generated {count} sector reports in {OUTPUT_DIR}")

if __name__ == "__main__":
    batch_sectors()
