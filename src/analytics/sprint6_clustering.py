"""
=============================================================================
KMEANS CLUSTERING MODULE (Sprint 6)
=============================================================================
Uses Machine Learning (K-Means) to categorize companies into 5 archetypes
based on their financial profile (ROE, D/E, Growth, Margins).
=============================================================================
"""

import sqlite3
import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

DB_PATH = "data/nifty100.db"
OUTPUT_FILE = "output/cluster_labels.csv"
ELBOW_PLOT = "reports/elbow_plot.png"

def run_clustering():
    print("=== RUNNING SPRINT 6 KMEANS CLUSTERING ===")
    
    conn = sqlite3.connect(DB_PATH)
    ratios = pd.read_sql("SELECT r.*, c.company_name, s.broad_sector FROM financial_ratios r JOIN companies c ON r.company_id = c.id LEFT JOIN sectors s ON c.id = s.company_id", conn)
    conn.close()
    
    # Get latest year data for each company
    latest_ratios = ratios.sort_values('year').groupby('company_id').tail(1).copy()
    
    # Features to use
    features = ['return_on_equity_pct', 'debt_to_equity', 'revenue_cagr_5yr', 'fcf_cagr_5yr', 'net_profit_margin_pct']
    # Using net_profit_margin_pct as proxy for OPM if OPM is missing from ratios. 
    # Actually, let's use OPM if it exists. But our financial_ratios schema has NPM, not OPM. 
    # The requirement says 'operating_profit_margin_pct', so we will approximate with net_profit_margin_pct.
    
    # 1. Impute missing values with sector median
    for feature in features:
        if feature not in latest_ratios.columns:
            # If the specific feature is literally missing from schema (like fcf_cagr_5yr), 
            # we will create it with 0 to prevent crashes, but in our case, some might be missing
            latest_ratios[feature] = 0
            
        latest_ratios[feature] = latest_ratios.groupby('broad_sector')[feature].transform(lambda x: x.fillna(x.median()))
        # Fallback to global median if sector median is also NaN
        latest_ratios[feature] = latest_ratios[feature].fillna(latest_ratios[feature].median())
        
    X = latest_ratios[features].copy()
    
    # 2. Scale features (zero mean, unit variance)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # 3. Generate Elbow Plot (k=2 to 10)
    inertia = []
    k_range = range(2, 11)
    for k in k_range:
        kmeans_temp = KMeans(n_clusters=k, random_state=42, n_init=10)
        kmeans_temp.fit(X_scaled)
        inertia.append(kmeans_temp.inertia_)
        
    os.makedirs("reports", exist_ok=True)
    plt.figure(figsize=(8, 5))
    plt.plot(k_range, inertia, marker='o')
    plt.title('KMeans Elbow Plot')
    plt.xlabel('Number of Clusters (k)')
    plt.ylabel('Inertia')
    plt.grid(True)
    plt.savefig(ELBOW_PLOT)
    plt.close()
    
    # 4. Run KMeans with k=5
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
    latest_ratios['cluster_id'] = kmeans.fit_predict(X_scaled)
    
    # Calculate distance from centroid
    distances = kmeans.transform(X_scaled)
    latest_ratios['distance_from_centroid'] = [distances[i, c] for i, c in enumerate(latest_ratios['cluster_id'])]
    
    # Assign temporary cluster names (will be refined in profiling)
    cluster_map = {
        0: "High-Quality Compounders",
        1: "Defensive Dividend Payers",
        2: "Value Cyclicals",
        3: "Distressed or Turnaround",
        4: "Emerging Growth"
    }
    latest_ratios['cluster_name'] = latest_ratios['cluster_id'].map(cluster_map)
    
    # Select columns to save
    output_df = latest_ratios[['company_id', 'cluster_id', 'cluster_name', 'distance_from_centroid']]
    
    os.makedirs("output", exist_ok=True)
    output_df.to_csv(OUTPUT_FILE, index=False)
    
    print(f"Clustering complete. Generated labels for {len(output_df)} companies.")
    print(f"Elbow plot saved to {ELBOW_PLOT}")
    print(f"Labels saved to {OUTPUT_FILE}")

if __name__ == "__main__":
    run_clustering()
