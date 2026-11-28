"""Runs the full data pipeline in order. Run: python scripts/run_pipeline.py"""
import subprocess, sys
from pathlib import Path
here = Path(__file__).parent
for s in ["generate_data", "data_cleaning", "exploratory_analysis", "sales_analysis", "customer_analysis", "product_analysis",
          "delivery_analysis", "create_visualizations", "build_database", "export_reports"]:
    print(f"\n>>> {s}.py"); subprocess.run([sys.executable, str(here / f"{s}.py")], check=True, cwd=here)
subprocess.run([sys.executable, str(here.parent / "backend" / "seed_admin.py")], check=True)
print("\nPipeline complete.")
