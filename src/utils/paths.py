from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
GENERATED_DATA_DIR = PROJECT_ROOT / "sample_data" / "generated"
LANDING_DIR = GENERATED_DATA_DIR / "landing"
LAKE_DIR = PROJECT_ROOT / "lake"
BRONZE_DIR = LAKE_DIR / "bronze" / "sales"
SILVER_DIR = LAKE_DIR / "silver" / "sales"
GOLD_DIR = LAKE_DIR / "gold" / "sales"


def ensure_data_dirs() -> None:
    for path in [LANDING_DIR, BRONZE_DIR, SILVER_DIR, GOLD_DIR]:
        path.mkdir(parents=True, exist_ok=True)
