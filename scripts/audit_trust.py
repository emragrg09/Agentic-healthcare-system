import json

with open("data/facilities_enriched.json") as f:
    data = json.load(f)

print(f"Total facilities: {len(data)}\n")

scores = [(f["facility_name"], f["trust_min"], f.get("rule_violations", []), f.get("unsupported_claims", []), f.get("peer_anomaly_percentile")) for f in data]
scores.sort(key=lambda x: x[1])

print("=== LOWEST TRUST (most suspicious) ===")
for name, score, violations, unsupported, peer in scores[:5]:
    print(f"\n  {name}")
    print(f"  trust_min: {score}")
    print(f"  rule_violations: {[v['rule'] for v in violations]}")
    print(f"  unsupported_claims: {len(unsupported)}")
    print(f"  peer_anomaly_percentile: {peer}")

print("\n=== HIGHEST TRUST (most reliable) ===")
for name, score, violations, unsupported, peer in scores[-5:]:
    print(f"\n  {name}")
    print(f"  trust_min: {score}")
    print(f"  rule_violations: {[v['rule'] for v in violations]}")
    print(f"  unsupported_claims: {len(unsupported)}")
    print(f"  peer_anomaly_percentile: {peer}")

print(f"\n=== DISTRIBUTION ===")
buckets = {"0.0–0.3": 0, "0.3–0.5": 0, "0.5–0.7": 0, "0.7–0.9": 0, "0.9–1.0": 0}
for _, score, *_ in scores:
    if score <= 0.3: buckets["0.0–0.3"] += 1
    elif score <= 0.5: buckets["0.3–0.5"] += 1
    elif score <= 0.7: buckets["0.5–0.7"] += 1
    elif score <= 0.9: buckets["0.7–0.9"] += 1
    else: buckets["0.9–1.0"] += 1
for bucket, count in buckets.items():
    print(f"  {bucket}: {count} facilities")
