"""HIS data adapter for loading and parsing HIS order data."""
import csv
import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from ..data_models import HisOrder


def load_his_orders(file_path: str) -> List[HisOrder]:
    """Load HIS orders from CSV or JSON file.

    Args:
        file_path: Path to the data file (CSV or JSON)

    Returns:
        List of HisOrder objects
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".csv":
        return _load_from_csv(file_path)
    elif suffix == ".json":
        return _load_from_json(file_path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}. Use .csv or .json")


def _load_from_csv(file_path: str) -> List[HisOrder]:
    """Load HIS orders from CSV file."""
    orders = []
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                order = HisOrder.from_dict(row)
                orders.append(order)
            except (ValueError, KeyError) as e:
                # Skip invalid rows but log warning
                print(f"Warning: Skipping invalid row: {row}, error: {e}")
    return orders


def _load_from_json(file_path: str) -> List[HisOrder]:
    """Load HIS orders from JSON file."""
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    if isinstance(data, list):
        return [HisOrder.from_dict(item) for item in data]
    elif isinstance(data, dict) and "orders" in data:
        return [HisOrder.from_dict(item) for item in data["orders"]]
    else:
        raise ValueError("JSON format not recognized. Expected list or dict with 'orders' key.")


def save_his_orders(orders: List[HisOrder], file_path: str):
    """Save HIS orders to CSV or JSON file.

    Args:
        orders: List of HisOrder objects
        file_path: Output file path
    """
    path = Path(file_path)
    suffix = path.suffix.lower()

    data = [order.to_dict() for order in orders]

    if suffix == ".csv":
        if not orders:
            return
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=orders[0].to_dict().keys())
            writer.writeheader()
            writer.writerows(data)
    elif suffix == ".json":
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    else:
        raise ValueError(f"Unsupported file format: {suffix}")