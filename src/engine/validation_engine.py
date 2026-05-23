"""Validation engine that combines all validators for comprehensive order checking."""
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

from ..data_models import HisOrder, NursingRecord, ValidationResult
from .dosage_validator import DosageValidator
from .route_validator import RouteValidator
from .frequency_validator import FrequencyValidator
from .name_matcher import DrugNameMatcher


class ValidationEngine:
    """Comprehensive validation engine for HIS orders vs nursing records."""

    def __init__(self, dosage_threshold: float = 0.10, warning_threshold: float = 0.05):
        """Initialize validation engine with all validators.

        Args:
            dosage_threshold: Threshold for dosage error (default 10%)
            warning_threshold: Threshold for dosage warning (default 5%)
        """
        self.dosage_validator = DosageValidator(
            warning_threshold=warning_threshold,
            error_threshold=dosage_threshold
        )
        self.route_validator = RouteValidator()
        self.frequency_validator = FrequencyValidator()
        self.name_matcher = DrugNameMatcher()

        self._validators = [
            self.dosage_validator,
            self.route_validator,
            self.frequency_validator,
        ]

    def add_validator(self, validator):
        """Add a custom validator to the engine."""
        self._validators.append(validator)

    def validate_record(self, his_order: HisOrder, nursing_record: NursingRecord,
                        actual_drug: str = None) -> List[ValidationResult]:
        """Validate a single HIS order against a nursing record.

        Args:
            his_order: HIS order record
            nursing_record: Nursing execution record
            actual_drug: Actual drug name administered (for name_swap detection)

        Returns:
            List of ValidationResult objects (one per validator)
        """
        results = []

        for validator in self._validators:
            if isinstance(validator, DosageValidator):
                result = validator.validate(his_order, nursing_record)
            elif isinstance(validator, RouteValidator):
                result = validator.validate(his_order, nursing_record)
            elif isinstance(validator, FrequencyValidator):
                result = validator.validate(his_order, nursing_record)
            else:
                # Custom validator - call validate method
                result = validator.validate(his_order, nursing_record)
            results.append(result)

        # Add name swap validation if actual_drug is provided
        if actual_drug:
            name_result = self.name_matcher.validate(his_order, nursing_record, actual_drug)
            results.append(name_result)

        return results

    def validate_batch(self, pairs: List[Tuple[HisOrder, NursingRecord]],
                       actual_drugs: List[str] = None) -> Dict[str, Any]:
        """Validate a batch of HIS orders against nursing records.

        Args:
            pairs: List of (his_order, nursing_record) tuples
            actual_drugs: Optional list of actual drug names (for name_swap detection)

        Returns:
            Dictionary with validation statistics and detailed results
        """
        all_results = []
        error_records = []
        department_stats = defaultdict(lambda: {"total": 0, "errors": 0, "error_types": defaultdict(int)})

        for i, (order, record) in enumerate(pairs):
            actual_drug = actual_drugs[i] if actual_drugs and i < len(actual_drugs) else None
            results = self.validate_record(order, record, actual_drug)

            # Check if any result indicates an error
            has_error = any(not r.is_pass for r in results)

            all_results.append({
                "order_no": order.order_no,
                "patient_id": order.patient_id,
                "department": order.department,
                "his_order": order,
                "nursing_record": record,
                "results": results,
                "has_error": has_error,
            })

            if has_error:
                error_records.append(all_results[-1])
                for r in results:
                    if not r.is_pass:
                        department_stats[order.department]["error_types"][r.error_type] += 1

            department_stats[order.department]["total"] += 1
            if has_error:
                department_stats[order.department]["errors"] += 1

        # Calculate overall statistics
        total_count = len(pairs)
        error_count = len(error_records)
        error_rate = error_count / total_count if total_count > 0 else 0

        # Error type distribution
        error_type_dist = defaultdict(int)
        for rec in error_records:
            for r in rec["results"]:
                if not r.is_pass:
                    error_type_dist[r.error_type] += 1

        # Department ranking by error rate
        dept_ranking = []
        for dept, stats in department_stats.items():
            err_rate = stats["errors"] / stats["total"] if stats["total"] > 0 else 0
            dept_ranking.append({
                "department": dept,
                "total": stats["total"],
                "errors": stats["errors"],
                "error_rate": err_rate,
                "error_types": dict(stats["error_types"]),
            })
        dept_ranking.sort(key=lambda x: x["error_rate"], reverse=True)

        return {
            "total": total_count,
            "errors": error_count,
            "error_rate": error_rate,
            "error_type_distribution": dict(error_type_dist),
            "department_stats": dict(department_stats),
            "department_ranking": dept_ranking,
            "error_records": error_records,
            "all_results": all_results,
        }

    def print_summary(self, stats: Dict[str, Any]):
        """Print validation summary to console."""
        print("\n" + "="*60)
        print("医嘱转录校验报告")
        print("="*60)
        print(f"总校验数: {stats['total']}")
        print(f"错误数: {stats['errors']}")
        print(f"错误率: {stats['error_rate']*100:.1f}%")

        print("\n错误类型分布:")
        for error_type, count in stats["error_type_distribution"].items():
            print(f"  {error_type}: {count}")

        print("\n科室排名（按错误率）:")
        for i, dept in enumerate(stats["department_ranking"], 1):
            print(f"  {i}. {dept['department']}: {dept['errors']}/{dept['total']} ({dept['error_rate']*100:.1f}%)")
            for err_type, count in dept["error_types"].items():
                print(f"      - {err_type}: {count}")

        print("="*60)


if __name__ == "__main__":
    # Quick integration test
    from ..adapters.his_adapter import load_his_orders
    from ..adapters.nursing_adapter import align_records, load_nursing_records
    from ..adapters.data_simulator import generate_dataset

    # Generate test data
    orders, nursing = generate_dataset(20, error_rate=0.3)
    from ..data_models import HisOrder, NursingRecord

    his_orders = [HisOrder.from_dict(o) for o in orders]
    nursing_records = [NursingRecord.from_dict(r) for r in nursing]

    pairs = align_records(his_orders, nursing_records)

    # Validate
    engine = ValidationEngine()
    stats = engine.validate_batch(pairs)

    engine.print_summary(stats)