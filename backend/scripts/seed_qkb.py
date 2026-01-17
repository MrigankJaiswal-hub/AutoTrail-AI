# Load sample regulatory entries into Q KB
"""
Seed Amazon Q Knowledge Base with common CFR/ICH references (placeholder).
Replace logic with official Q KB ingestion or console-based upload.
"""
import json

seed = [
    {"id": "cfr_312", "title": "21 CFR Part 312", "summary": "Investigational new drug application (IND)."},
    {"id": "ich_gcp_e6r2", "title": "ICH-GCP E6(R2)", "summary": "Good Clinical Practice guidance."},
]

print(json.dumps(seed, indent=2))
print("NOTE: Use Amazon Q KB ingestion methods to load these items.")
