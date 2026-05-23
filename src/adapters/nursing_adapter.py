"""Nursing data adapter for loading and parsing nursing records."""
import csv
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime, timedelta

from ..data_models import NursingRecord


def load_nursing_records(file_path: str) -> List[NursingRecord]:
    """Load nursing records from CSV or JSON file.

    Args:
        file_path: Path to the data file (CSV or JSON)

    Returns:
        List of NursingRecord objects
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        return _load_from_csv(file_path)
    elif suffix == ".json":
        return _load_from_json(file_path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}. Use .csv or .json")


def _load_from_csv(file_path: str) -> List[NursingRecord]:
    """Load nursing records from CSV file."""
    records = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                record = NursingRecord.from_dict(row)
                records.append(record)
            except (ValueError, KeyError) as e:
                print(f"Warning: Skipping invalid row: {row}, error: {e}")
    return records


def _load_from_json(file_path: str) -> List[NursingRecord]:
    """Load nursing records from JSON file."""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return [NursingRecord.from_dict(item) for item in data]
    elif isinstance(data, dict) and "records" in data:
        return [NursingRecord.from_dict(item) for item in data["records"]]
    else:
        raise ValueError("JSON format not recognized. Expected list or dict with 'records' key.")


def save_nursing_records(records: List[NursingRecord], file_path: str):
    """Save nursing records to CSV or JSON file.

    Args:
        records: List of NursingRecord objects
        file_path: Output file path
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    data = [record.to_dict() for record in records]

    if suffix == ".csv":
        if not records:
            return
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=records[0].to_dict().keys())
            writer.writeheader()
            writer.writerows(data)
    elif suffix == ".json":
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")


def align_records(his_orders: List, nursing_records: List,
                  time_window_minutes: int = 30) -> List[tuple]:
    """Align HIS orders with nursing records by patient_id, visit_id, and order_no.

    Args:
        his_orders: List of HisOrder objects
        nursing_records: List of NursingRecord objects
        time_window_minutes: Time window tolerance for order-to-execution matching

    Returns:
        List of tuples (his_order, nursing_record) for matched pairs
    """
    # Build a lookup dict for nursing records
    nursing_lookup = {}
    for record in nursing_records:
        key = (record.patient_id, record.visit_id, record.order_no)
        if key not in nursing_lookup:
            nursing_lookup[key] = []
        nursing_lookup[key].append(record)

    matched_pairs = []
    unmatched_orders = []

    for order in his_orders:
        key = (order.patient_id, order.visit_id, order.order_no)
        if key in nursing_lookup:
            # Try to find a nursing record within the time window
            order_time = datetime.strptime(order.order_time, "%Y-%m-%d %H:%M")

            best_match = None
            best_time_diff = float('inf')

            for record in nursing_lookup[key]:
                exec_time = datetime.strptime(record.execution_time, "%Y-%m-%d %H:%M")
                time_diff = abs((exec_time - order_time).total_seconds() / 60)

                if time_diff <= time_window_minutes and time_diff < best_time_diff:
                    best_match = record
                    best_time_diff = time_diff

            if best_match:
                matched_pairs.append((order, best_match))
            else:
                # No time-window match but key matches - use first record
                matched_pairs.append((order, nursing_lookup[key][0]))
        else:
            unmatched_orders.append(order)

    if unmatched_orders:
        print(f"Warning: {len(unmatched_orders)} HIS orders have no matching nursing records")

    return matched_pairs