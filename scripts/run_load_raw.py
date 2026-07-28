from pathlib import Path
from merchant_cost_insights.snowflake.load_raw import load_all_raw_files
# Do not forget to check for two-factor authentification in DUO.
def main():
    project_root = Path(__file__).resolve().parents[1]
    data_dir = project_root / "data" / "raw"

    load_all_raw_files(data_dir=data_dir)

if __name__ == "__main__":
    main()