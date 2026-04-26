"""
Run AFTER enrich.py finishes.
Reads data/facilities_enriched.json and upserts into PostgreSQL.
"""
import json
import os
import psycopg2
from dotenv import load_dotenv
import pgeocode

load_dotenv(".env.local")
nomi = pgeocode.Nominatim("in")


def pincode_to_coords(pincode):
    if not pincode or pincode == "None" or pincode == "null":
        return None, None
    try:
        result = nomi.query_postal_code(str(pincode).strip()[:6])
        if result is not None and not (result.latitude != result.latitude):
            return float(result.latitude), float(result.longitude)
    except Exception:
        pass
    return None, None


def main():
    input_path = "data/facilities_enriched.json"
    if not os.path.exists(input_path):
        print(f"Error: {input_path} not found. Please run enrich.py first.")
        return

    with open(input_path) as f:
        records = json.load(f)

    print(f"Importing {len(records)} records from {input_path}...")

    conn = psycopg2.connect(os.getenv("DATABASE_URL"))
    cur = conn.cursor()

    inserted = 0
    skipped = 0
    for r in records:
        if "error" in r:
            skipped += 1
            continue

        lat = r.get("lat")
        lon = r.get("lon")

        # Geocode from pincode if coordinates are missing
        if lat is None or lon is None:
            lat, lon = pincode_to_coords(r.get("pincode"))

        # Use the pre-computed trust score from enrich.py
        trust = r.get("trust_min", 0.5)

        cur.execute(
            """INSERT INTO facilities (
                facility_name, facility_type, facility_type_confidence, ownership_type,
                state, district, pincode, lat, lon,
                beds, doctors, services, equipment, specialties,
                staff_details, operating_hours, emergency_available,
                extraction_confidence, unsupported_claims,
                rule_violations, peer_anomaly_percentile, peer_anomaly_flags,
                trust_min, raw_notes, raw_summary
            ) VALUES (
                %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s, %s, %s,
                %s, %s, %s,
                %s, %s,
                %s, %s, %s,
                %s, %s, %s
            )
            ON CONFLICT DO NOTHING""",
            (
                r.get("facility_name", "Unknown"),
                r.get("facility_type"),
                r.get("facility_type_confidence"),
                r.get("ownership_type"),
                r.get("state"),
                r.get("district"),
                r.get("pincode"),
                lat,
                lon,
                r.get("beds"),
                r.get("doctors"),
                json.dumps(r.get("services", [])),
                json.dumps(r.get("equipment", [])),
                json.dumps(r.get("specialties", [])),
                json.dumps(r.get("staff_details", [])),
                r.get("operating_hours"),
                r.get("emergency_available"),
                r.get("extraction_confidence"),
                json.dumps(r.get("unsupported_claims", [])),
                json.dumps(r.get("rule_violations", [])),
                r.get("peer_anomaly_percentile"),
                json.dumps(r.get("peer_anomaly_flags", [])),
                trust,
                r.get("raw_notes"),
                r.get("raw_summary"),
            ),
        )
        inserted += 1

    conn.commit()
    cur.close()
    conn.close()
    print(f"Done! Imported {inserted} facilities. Skipped {skipped} with errors.")


if __name__ == "__main__":
    main()
