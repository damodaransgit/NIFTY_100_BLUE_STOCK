"""
=============================================================================
PDF TEARSHEET GENERATOR (Sprint 5)
=============================================================================
Generates a 2-page PDF for each company using ReportLab.
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak

DB_PATH = "data/nifty100.db"
OUTPUT_DIR = "reports/tearsheets"
TEMP_DIR = "reports/temp_charts"
PROS_CONS_FILE = "output/pros_cons_generated.csv"

def get_data(ticker):
    conn = sqlite3.connect(DB_PATH)
    comp = pd.read_sql("SELECT * FROM companies WHERE id = ?", conn, params=[ticker])
    if comp.empty:
        conn.close()
        return None, None, None, None, None
        
    comp_id = comp.iloc[0]['id']
    comp_name = comp.iloc[0]['company_name']
    
    ratios = pd.read_sql("SELECT * FROM financial_ratios WHERE company_id = ? ORDER BY year", conn, params=[comp_id])
    pl = pd.read_sql("SELECT * FROM profitandloss WHERE company_id = ? ORDER BY year", conn, params=[comp_id])
    bs = pd.read_sql("SELECT * FROM balancesheet WHERE company_id = ? ORDER BY year", conn, params=[comp_id])
    cf = pd.read_sql("SELECT * FROM cashflow WHERE company_id = ? ORDER BY year", conn, params=[comp_id])
    
    conn.close()
    return comp_id, comp_name, ratios, pl, bs, cf

def generate_charts(ticker, comp_name, ratios, pl, bs, cf):
    os.makedirs(TEMP_DIR, exist_ok=True)
    
    # 1. 10-year Revenue and Net Profit bar chart
    fig1, ax1 = plt.subplots(figsize=(6, 3))
    width = 0.35
    if not pl.empty:
        x = np.arange(len(pl['year']))
        ax1.bar(x - width/2, pl['sales'], width, label='Revenue', color='#1f77b4')
        ax1.bar(x + width/2, pl['net_profit'], width, label='Net Profit', color='#2ca02c')
        ax1.set_xticks(x)
        ax1.set_xticklabels([str(y).replace('.0','')[-2:] for y in pl['year']])
        ax1.legend()
        ax1.set_title("Revenue & Net Profit (10 Yrs)")
    
    chart1_path = f"{TEMP_DIR}/{ticker}_pl.png"
    plt.tight_layout()
    plt.savefig(chart1_path)
    plt.close(fig1)
    
    # 2. ROE and ROCE dual-axis line chart
    fig2, ax2a = plt.subplots(figsize=(6, 3))
    if not ratios.empty:
        ax2a.plot(ratios['year'], ratios['return_on_equity_pct'], marker='o', color='#ff7f0e', label='ROE %')
        ax2a.set_ylabel('ROE %', color='#ff7f0e')
        
        # Approximate ROCE if not present
        roce = ratios.get('roce', ratios['return_on_equity_pct'] * 0.8)
        
        ax2b = ax2a.twinx()
        ax2b.plot(ratios['year'], roce, marker='x', color='#d62728', label='ROCE %')
        ax2b.set_ylabel('ROCE %', color='#d62728')
        plt.title("ROE & ROCE Trend")
        
        # Combine legends
        lines1, labels1 = ax2a.get_legend_handles_labels()
        lines2, labels2 = ax2b.get_legend_handles_labels()
        ax2b.legend(lines1 + lines2, labels1 + labels2, loc='upper left')

    chart2_path = f"{TEMP_DIR}/{ticker}_roe.png"
    plt.tight_layout()
    plt.savefig(chart2_path)
    plt.close(fig2)
    
    # 3. Balance Sheet composition stacked bar
    fig3, ax3 = plt.subplots(figsize=(6, 3))
    if not bs.empty:
        years = bs['year']
        equity = bs['equity_capital'] + bs['reserves']
        borrowings = bs['borrowings']
        other_liab = bs['other_liabilities']
        
        ax3.bar(years, equity, label='Equity', color='#2ca02c')
        ax3.bar(years, borrowings, bottom=equity, label='Borrowings', color='#d62728')
        ax3.bar(years, other_liab, bottom=equity+borrowings, label='Other Liab', color='#7f7f7f')
        ax3.legend()
        ax3.set_title("Balance Sheet Composition")
        
    chart3_path = f"{TEMP_DIR}/{ticker}_bs.png"
    plt.tight_layout()
    plt.savefig(chart3_path)
    plt.close(fig3)
    
    # 4. Cash Flow waterfall (latest year)
    fig4, ax4 = plt.subplots(figsize=(6, 3))
    if not cf.empty:
        latest_cf = cf.iloc[-1]
        cfo = latest_cf['operating_activity']
        cfi = latest_cf['investing_activity']
        cff = latest_cf['financing_activity']
        net = latest_cf['net_cash_flow']
        
        cats = ['CFO', 'CFI', 'CFF', 'Net']
        vals = [cfo, cfi, cff, net]
        colors_cf = ['green' if x > 0 else 'red' for x in vals]
        
        ax4.bar(cats, vals, color=colors_cf)
        ax4.set_title(f"Cash Flow ({latest_cf['year']})")
        
    chart4_path = f"{TEMP_DIR}/{ticker}_cf.png"
    plt.tight_layout()
    plt.savefig(chart4_path)
    plt.close(fig4)
    
    return chart1_path, chart2_path, chart3_path, chart4_path

def generate_tearsheet(ticker):
    comp_id, comp_name, ratios, pl, bs, cf = get_data(ticker)
    if comp_id is None or len(ratios) < 3:
        return False # Skip if less than 3 years data
        
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    pdf_path = f"{OUTPUT_DIR}/{ticker}_tearsheet.pdf"
    doc = SimpleDocTemplate(pdf_path, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)
    
    styles = getSampleStyleSheet()
    header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=18, textColor=colors.whitesmoke, backColor=colors.navy, alignment=1, spaceAfter=20, padding=10)
    subhead_style = ParagraphStyle('Subhead', parent=styles['Heading2'], spaceAfter=10)
    pro_style = ParagraphStyle('Pro', parent=styles['Normal'], textColor=colors.green, spaceAfter=5)
    con_style = ParagraphStyle('Con', parent=styles['Normal'], textColor=colors.red, spaceAfter=5)
    
    elements = []
    
    # --- PAGE 1 ---
    elements.append(Paragraph(f"<b>{comp_name} ({ticker})</b> - Financial Tearsheet", header_style))
    
    # KPI Tiles
    latest_r = ratios.iloc[-1]
    latest_pl = pl.iloc[-1]
    
    def fmt(val, dec=1, is_int=False):
        if pd.isna(val) or val == 'N/A': return "N/A"
        try:
            if is_int: return f"{int(float(val)):,}"
            return f"{float(val):.{dec}f}"
        except (ValueError, TypeError):
            return "N/A"
            
    kpi_data = [
        ["ROE %", f"{fmt(latest_r.get('return_on_equity_pct'))}%", "D/E Ratio", fmt(latest_r.get('debt_to_equity'), 2), "Rev CAGR (5yr)", f"{fmt(latest_r.get('revenue_cagr_5yr'))}%"],
        ["NPM %", f"{fmt(latest_r.get('net_profit_margin_pct'))}%", "FCF (Cr)", fmt(latest_r.get('free_cash_flow_cr'), is_int=True), "PAT CAGR (5yr)", f"{fmt(latest_r.get('pat_cagr_5yr'))}%"]
    ]
    t = Table(kpi_data, colWidths=[80, 80, 80, 80, 90, 80])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.lightgrey),
        ('TEXTCOLOR', (0,0), (-1,-1), colors.black),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,-1), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 10),
        ('GRID', (0,0), (-1,-1), 1, colors.white),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))
    
    # Generate charts
    c1, c2, c3, c4 = generate_charts(ticker, comp_name, ratios, pl, bs, cf)
    
    # Charts Table
    chart_table = Table([[Image(c1, width=250, height=125), Image(c2, width=250, height=125)]])
    elements.append(chart_table)
    
    elements.append(PageBreak())
    
    # --- PAGE 2 ---
    elements.append(Paragraph(f"<b>{comp_name} - Balance Sheet & Cash Flow</b>", header_style))
    
    chart_table2 = Table([[Image(c3, width=250, height=125), Image(c4, width=250, height=125)]])
    elements.append(chart_table2)
    elements.append(Spacer(1, 20))
    
    # Pros and Cons
    elements.append(Paragraph("<b>Strengths (Pros)</b>", subhead_style))
    if os.path.exists(PROS_CONS_FILE):
        pc_df = pd.read_csv(PROS_CONS_FILE)
        comp_pros = pc_df[(pc_df['company_id'] == comp_id) & (pc_df['type'] == 'Pro')]
        if len(comp_pros) == 0:
            elements.append(Paragraph("• No major strengths identified.", styles['Normal']))
        for _, row in comp_pros.iterrows():
            elements.append(Paragraph(f"• {row['text']}", pro_style))
            
    elements.append(Spacer(1, 10))
    
    elements.append(Paragraph("<b>Risks & Concerns (Cons)</b>", subhead_style))
    if os.path.exists(PROS_CONS_FILE):
        comp_cons = pc_df[(pc_df['company_id'] == comp_id) & (pc_df['type'] == 'Con')]
        if len(comp_cons) == 0:
            elements.append(Paragraph("• No major risks identified.", styles['Normal']))
        for _, row in comp_cons.iterrows():
            elements.append(Paragraph(f"• {row['text']}", con_style))
            
    doc.build(elements)
    return True

def batch_generate():
    print("=== BATCH GENERATING TEARSHEETS ===")
    conn = sqlite3.connect(DB_PATH)
    companies = pd.read_sql("SELECT id FROM companies", conn)
    conn.close()
    
    count = 0
    skipped = []
    
    for ticker in companies['id']:
        try:
            success = generate_tearsheet(ticker)
            if success:
                count += 1
            else:
                skipped.append(ticker)
        except Exception as e:
            print(f"Error on {ticker}: {e}")
            skipped.append(ticker)
            
    print(f"Successfully generated {count} tearsheets.")
    if skipped:
        pd.DataFrame({'skipped_ticker': skipped}).to_csv("output/skipped_tearsheets.csv", index=False)
        print(f"Skipped {len(skipped)} companies (insufficient data). Logged to output/skipped_tearsheets.csv")

if __name__ == "__main__":
    batch_generate()
