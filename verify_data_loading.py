import sys
import os
import pandas as pd

# Add the project root to sys.path
sys.path.append(os.getcwd())

from data.kibana_loader import KibanaLoader
from data.quantum_loader import QuantumMetricLoader
from data.sitecatalyst_loader import SiteCatalystLoader
from data.qualtrics_loader import QualtricsLoader
from data.unified_repository import UnifiedSessionRepository

def verify():
    print("--- Starting Verification ---")
    
    loaders = [
        KibanaLoader("raw_data/kibana_order_flow_logs.csv"),
        QuantumMetricLoader("raw_data/quantum_metric_page_logs_raw.csv"),
        SiteCatalystLoader("raw_data/sitecatalyst_logs_raw.csv"),
        QualtricsLoader("raw_data/qualtrics_data_synthetic.csv")
    ]
    
    repo = UnifiedSessionRepository(loaders)
    
    print("Loading all data...")
    df = repo.load_all()
    
    print(f"Total records loaded: {len(df)}")
    print("\nColumns found:", df.columns.tolist())
    
    expected_cols = ["session_id", "page", "device", "timestamp", "dropped"]
    for col in expected_cols:
        if col not in df.columns:
            print(f"ERROR: Missing expected column '{col}'")
        else:
            print(f"OK: Found column '{col}'")
            
    print("\nSample Data (first 5 rows):")
    print(df.head())
    
    print("\nData distribution by source (inferred):")
    # This is a bit of a hack since source isn't explicitly stored, but we can check row counts
    for loader in loaders:
        try:
            loader_df = loader.load_and_normalize()
            print(f"{loader.__class__.__name__}: {len(loader_df)} rows")
        except Exception as e:
            print(f"Error loading {loader.__class__.__name__}: {e}")

    print("\nDrop Rate verification:")
    drop_rate = df["dropped"].mean()
    print(f"Overall Drop Rate: {round(drop_rate * 100, 2)}%")
    
    print("\n--- Verification Complete ---")

if __name__ == "__main__":
    verify()
