"""
generate_data.py
Generates mock raw data for Caldwell Field Services.
Run this once to create the input files for the transformation script.
"""

import pandas as pd
import numpy as np
from datetime import date, timedelta
import random
import os

# ── Reproducibility ──────────────────────────────────────────────────────────
np.random.seed(42)
random.seed(42)

# ── Output path ──────────────────────────────────────────────────────────────
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ── Reference data ───────────────────────────────────────────────────────────
CUSTOMERS = [
    "Aviva Properties Ltd",
    "aviva properties",
    "AVIVA PROPERTIES LTD",
    "Brindleyplace Estate Management",
    "Custodian REIT",
    "Custodian Reit",
    "Hammerson PLC",
    "LaSalle Investment Management",
    "Legal & General Capital",
    "M&G Real Estate",
    "M and G Real Estate",
    "Mailbox REIT",
    "NFU Mutual",
    "Nurton Developments",
    "Patrizia AG",
    "Realty Income Corporation",
    "Stoford Developments",
    "Threadneedle Property",
    "TH Real Estate",
    "Union Investment Real Estate",
    "Warwick Science Park",
    "West Midlands Pension Fund",
]

CUSTOMER_WEIGHTS = [
    0.09, 0.09, 0.09,  # Aviva variants
    0.07,
    0.06, 0.06,        # Custodian variants
    0.05,
    0.05,
    0.05,
    0.04, 0.04,        # M&G variants
    0.04,
    0.03,
    0.03,
    0.03,
    0.03,
    0.03,
    0.03,
    0.03,
    0.03,
    0.02,
    0.02,
]

SERVICE_TYPES = [
    "Lift Maintenance",
    "Fire Safety Inspection",
    "HVAC Servicing",
    "Emergency Lighting",
    "Reactive Repair",
    "Compliance Upgrade",
]

REGIONS = ["West Midlands", "East Midlands", "South West", "Wales", "North West"]

ENGINEERS = [f"ENG-{str(i).zfill(3)}" for i in range(1, 41)]


def random_date(start: date, end: date) -> date:
    return start + timedelta(days=random.randint(0, (end - start).days))


# ── Generate raw transactions ─────────────────────────────────────────────────
def generate_transactions(n: int = 4500) -> pd.DataFrame:
    """
    Reactive and project works transactions for FY2023-FY2025.
    Intentionally messy: inconsistent customer names, nulls, duplicates.
    """
    start = date(2023, 1, 1)
    end = date(2025, 12, 31)

    records = []
    for _ in range(n):
        customer = random.choices(CUSTOMERS, weights=CUSTOMER_WEIGHTS, k=1)[0]
        service = random.choice(SERVICE_TYPES)
        region = random.choice(REGIONS)
        engineer = random.choice(ENGINEERS)
        job_date = random_date(start, end)
        job_value = round(random.gauss(1460, 320), 2)
        job_value = max(200, job_value)  # floor at £200

        # Introduce messiness
        if random.random() < 0.03:
            job_value = None  # ~3% missing values
        if random.random() < 0.02:
            region = None     # ~2% missing region
        if random.random() < 0.015:
            engineer = None   # ~1.5% missing engineer

        records.append({
            "transaction_id": f"TXN-{str(len(records) + 1).zfill(5)}",
            "date": job_date,
            "customer_name": customer,
            "service_type": service,
            "region": region,
            "engineer_id": engineer,
            "job_value_gbp": job_value,
            "invoiced": random.choice(["Yes", "yes", "YES", "No", "no"]),  # inconsistent
        })

    df = pd.DataFrame(records)

    # Inject ~1% exact duplicate rows
    dupes = df.sample(frac=0.01, random_state=42)
    df = pd.concat([df, dupes], ignore_index=True)

    return df.sample(frac=1, random_state=42).reset_index(drop=True)  # shuffle


# ── Generate raw contracts ────────────────────────────────────────────────────
def generate_contracts(n: int = 1900) -> pd.DataFrame:
    """
    Contracted maintenance agreements active at some point in FY2023-FY2025.
    """
    records = []
    for i in range(n):
        customer = random.choices(CUSTOMERS, weights=CUSTOMER_WEIGHTS, k=1)[0]
        region = random.choice(REGIONS)
        start_year = random.choice([2022, 2023, 2024, 2025])
        start_month = random.randint(1, 12)
        contract_start = date(start_year, start_month, 1)
        duration_years = random.choice([1, 1, 1, 2, 3])  # weighted toward 1yr
        contract_end = date(
            contract_start.year + duration_years,
            contract_start.month,
            1
        ) - timedelta(days=1)
        acv = round(random.gauss(8400, 1800), -2)  # rounded to nearest £100
        acv = max(2000, acv)

        # Introduce messiness
        if random.random() < 0.02:
            acv = None
        if random.random() < 0.02:
            region = None

        records.append({
            "contract_id": f"CON-{str(i + 1).zfill(4)}",
            "customer_name": customer,
            "region": region,
            "contract_start": contract_start,
            "contract_end": contract_end,
            "annual_contract_value_gbp": acv,
            "service_category": random.choice(["Lift", "Fire", "HVAC", "Multi-service"]),
            "status": random.choice(["Active", "Active", "Active", "Expired", "Cancelled"]),
        })

    return pd.DataFrame(records)


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    transactions = generate_transactions()
    contracts = generate_contracts()

    transactions_path = os.path.join(OUTPUT_DIR, "raw_transactions.csv")
    contracts_path = os.path.join(OUTPUT_DIR, "raw_contracts.csv")

    transactions.to_csv(transactions_path, index=False)
    contracts.to_csv(contracts_path, index=False)

    print(f"Transactions: {len(transactions):,} rows → {transactions_path}")
    print(f"Contracts:    {len(contracts):,} rows → {contracts_path}")
    print("\nDone. Review raw files before running transform.py.")
