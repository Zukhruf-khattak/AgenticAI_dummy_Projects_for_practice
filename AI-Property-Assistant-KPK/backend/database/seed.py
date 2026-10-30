import sys
from datetime import datetime
from pathlib import Path
import pandas as pd
from sqlalchemy.orm import Session

# Add project root to sys.path if running as script directly
project_root = Path(__file__).resolve().parent.parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from backend.database.connection import Base, engine, SessionLocal, get_engine
from backend.database.models import Property


def parse_date(date_val):
    """Safely parse date string into a date object."""
    if pd.isna(date_val) or not date_val:
        return None
    try:
        return datetime.strptime(str(date_val).strip(), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def clean_int(val, default=0):
    """Safely cast value to integer."""
    if pd.isna(val):
        return default
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


def clean_float(val, default=None):
    """Safely cast value to float."""
    if pd.isna(val):
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def clean_str(val, default=None):
    """Safely cast value to string."""
    if pd.isna(val) or val is None:
        return default
    return str(val).strip()


def clean_bool(val, default=False):
    """Safely cast value to boolean."""
    if pd.isna(val):
        return default
    if isinstance(val, bool):
        return val
    str_val = str(val).strip().lower()
    return str_val in ("true", "1", "yes", "t")


def seed_properties(csv_path: str = None, session: Session = None, engine_to_use=None) -> int:
    """Read CSV dataset and seed properties into the database."""
    if csv_path is None:
        csv_path = project_root / "data" / "raw" / "kpk_property_dataset_synthetic_3000.csv"

    csv_file = Path(csv_path)
    if not csv_file.exists():
        raise FileNotFoundError(f"Dataset not found at {csv_file}")

    own_session = False
    if session is None:
        target_engine = engine_to_use or engine or get_engine()
        session = SessionLocal() if SessionLocal is not None else Session(bind=target_engine)
        own_session = True
    else:
        target_engine = session.get_bind()

    # Create tables if they do not exist
    Base.metadata.create_all(bind=target_engine)

    try:
        df = pd.read_csv(csv_file)
        print(f"Reading dataset: {len(df)} records found in {csv_file.name}")

        existing_ids = {
            pid[0]
            for pid in session.query(Property.property_id).all()
        }

        records = df.to_dict(orient="records")
        properties_to_insert = []
        for row in records:
            prop_id = clean_str(row.get("property_id"))
            if not prop_id or prop_id in existing_ids:
                continue

            prop = Property(
                property_id=prop_id,
                listing_id=clean_str(row.get("listing_id")),
                data_source=clean_str(row.get("data_source")),
                city=clean_str(row.get("city")),
                district=clean_str(row.get("district")),
                locality=clean_str(row.get("locality")),
                address=clean_str(row.get("address")),
                latitude_approx=clean_float(row.get("latitude_approx")),
                longitude_approx=clean_float(row.get("longitude_approx")),
                property_type=clean_str(row.get("property_type")),
                purpose=clean_str(row.get("purpose")),
                title=clean_str(row.get("title")),
                size_marla=clean_int(row.get("size_marla")),
                area_sqft=clean_int(row.get("area_sqft")),
                bedrooms=clean_int(row.get("bedrooms"), default=None),
                bathrooms=clean_int(row.get("bathrooms"), default=None),
                floors=clean_int(row.get("floors"), default=None),
                furnishing=clean_str(row.get("furnishing")),
                road_width_ft=clean_int(row.get("road_width_ft"), default=None),
                age_years=clean_int(row.get("age_years"), default=None),
                condition=clean_str(row.get("condition")),
                facing=clean_str(row.get("facing")),
                parking_available=clean_bool(row.get("parking_available")),
                parking_spaces=clean_int(row.get("parking_spaces"), default=0),
                garage=clean_bool(row.get("garage")),
                basement=clean_bool(row.get("basement")),
                garden=clean_bool(row.get("garden")),
                servant_quarter=clean_bool(row.get("servant_quarter")),
                security=clean_bool(row.get("security")),
                cctv=clean_bool(row.get("cctv")),
                boundary_wall=clean_bool(row.get("boundary_wall")),
                electricity=clean_bool(row.get("electricity"), default=True),
                gas=clean_bool(row.get("gas")),
                water_supply=clean_bool(row.get("water_supply"), default=True),
                sewerage=clean_bool(row.get("sewerage"), default=True),
                internet=clean_bool(row.get("internet")),
                solar=clean_bool(row.get("solar")),
                amenities=clean_str(row.get("amenities")),
                price_pkr=clean_int(row.get("price_pkr")),
                rent_monthly_pkr=clean_int(row.get("rent_monthly_pkr"), default=None),
                price_per_marla_pkr=clean_int(row.get("price_per_marla_pkr"), default=None),
                nearby_school_km=clean_float(row.get("nearby_school_km")),
                nearby_hospital_km=clean_float(row.get("nearby_hospital_km")),
                nearby_market_km=clean_float(row.get("nearby_market_km")),
                nearby_mosque_km=clean_float(row.get("nearby_mosque_km")),
                status=clean_str(row.get("status"), default="Available"),
                owner_type=clean_str(row.get("owner_type")),
                description=clean_str(row.get("description")),
                listed_date=parse_date(row.get("listed_date")),
                updated_date=parse_date(row.get("updated_date")),
                verification_status=clean_str(row.get("verification_status")),
            )
            properties_to_insert.append(prop)
            existing_ids.add(prop_id)

        if properties_to_insert:
            session.bulk_save_objects(properties_to_insert)
            session.commit()
            print(f"Successfully inserted {len(properties_to_insert)} properties.")
        else:
            print("No new properties to insert. Database is already up to date.")

        total_count = session.query(Property).count()
        print(f"Total properties in database: {total_count}")
        return len(properties_to_insert)
    except Exception as e:
        session.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        if own_session:
            session.close()


if __name__ == "__main__":
    seed_properties()
