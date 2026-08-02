"""
=============================================================================
PORTFOLIO SUMMARY REPORT (Sprint 5)
=============================================================================
Generates a portfolio summary PDF covering all companies.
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
OUTPUT_FILE = "reports/portfolio/portfolio_summary.pdf"

def generate_portfolio_summary():
    print("=== RUNNING PORTFOLIO SUMMARY GENERATOR ===")
    os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)
    
    conn = sqlite3.connect(DB_PATH)
    ratios = pd.read_sql("SELECT r.*, c.company_name, c.id as nse_ticker, s.broad_sector FROM financial_ratios r JOIN companies c ON r.company_id = c.id LEFT JOIN sectors s ON c.id = s.company_id ORDER BY c.id, r.year", conn)
    conn.close()
    
    doc = SimpleDocTemplate(OUTPUT_FILE, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    styles = getSampleStyleSheet()
    header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=16, textColor=colors.whitesmoke, backColor=colors.black, alignment=1, spaceAfter=20, padding=10)
    
    elements = []
    
    # Title Page
    elements.append(Spacer(1, 200))
    elements.append(Paragraph("<b>NIFTY 100 PORTFOLIO SUMMARY</b>", ParagraphStyle('Title', parent=styles['Title'], fontSize=24)))
    elements.append(Paragraph("Sprint 5 Output", styles['Title']))
    elements.append(PageBreak())
    
    # 1 page per company
    for comp_id, group in ratios.groupby('company_id'):
        if len(group) < 2:
            continue
            
        latest = group.iloc[-1]
        prev = group.iloc[-2]
        
        comp_name = latest['company_name']
        ticker = latest['nse_ticker']
        sector = latest['broad_sector']
        
        elements.append(Paragraph(f"<b>{comp_name} ({ticker})</b>", header_style))
        elements.append(Paragraph(f"Sector: {sector}", styles['Heading3']))
        elements.append(Spacer(1, 10))
        
        def get_arrow(metric):
            if pd.isna(latest[metric]) or pd.isna(prev[metric]):
                return "-"
            diff = latest[metric] - prev[metric]
            pct_change = abs(diff / prev[metric]) if prev[metric] != 0 else 0
            
            # Lower is better for debt
            if metric == 'debt_to_equity':
                if diff > 0.05: return "↑ (Worse)"
                elif diff < -0.05: return "↓ (Better)"
                else: return "→"
                
            # Higher is better for others
            if pct_change < 0.02: return "→"
            if diff > 0: return "↑"
            else: return "↓"
            
        data = [
            ["Metric", f"FY {str(latest['year'])[:4]}", "Trend"],
            ["ROE %", f"{latest['return_on_equity_pct']:.1f}%", get_arrow('return_on_equity_pct')],
            ["ROCE %", f"{latest.get('roce', latest['return_on_equity_pct']*0.8):.1f}%", get_arrow('return_on_equity_pct')], # Using ROE as proxy trend if ROCE missing
            ["D/E Ratio", f"{latest['debt_to_equity']:.2f}", get_arrow('debt_to_equity')],
            ["NPM %", f"{latest['net_profit_margin_pct']:.1f}%", get_arrow('net_profit_margin_pct')],
            ["FCF (Cr)", f"{latest['free_cash_flow_cr']:,.0f}", get_arrow('free_cash_flow_cr')],
            ["Rev CAGR", f"{latest['revenue_cagr_5yr']:.1f}%", get_arrow('revenue_cagr_5yr')]
        ]
        
        t = Table(data, colWidths=[150, 100, 100])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.lightgrey),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
            ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ]))
        
        elements.append(t)
        elements.append(PageBreak())
        
    doc.build(elements)
    print(f"Portfolio Summary generated at {OUTPUT_FILE}")

if __name__ == "__main__":
    generate_portfolio_summary()
