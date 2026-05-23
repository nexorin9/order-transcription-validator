"""Dosage validator for checking medication dosage deviations."""
from typing import Optional
from ..data_models import HisOrder, NursingRecord, ValidationResult


class DosageValidator:
    """Validates medication dosage between HIS order and nursing record."""

    def __init__(self, warning_threshold: float = 0.05, error_threshold: float = 0.10):
        """Initialize dosage validator.

        Args:
            warning_threshold: Threshold for warning (default 5%)
            error_threshold: Threshold for error (default 10%)
        """
        self.warning_threshold = warning_threshold
        self.error_threshold = error_threshold

    def validate(self, his_order: HisOrder, nursing_record: NursingRecord) -> ValidationResult:
        """Validate dosage between HIS order and nursing record.

        Args:
            his_order: HIS order record
            nursing_record: Nursing execution record

        Returns:
            ValidationResult with pass/fail status and details
        """
        deviation_rate = self.calculate_deviation(
            his_order.dosage, nursing_record.actual_dosage
        )
        severity = self.get_severity(deviation_rate)
        is_pass = severity == "normal"

        if is_pass:
            message = f"剂量正常，偏差 {deviation_rate*100:.1f}%"
        elif severity == "warning":
            message = f"剂量偏差警告，偏差 {deviation_rate*100:.1f}%（阈值 {self.warning_threshold*100:.0f}%-{self.error_threshold*100:.0f}%）"
        else:
            message = f"剂量偏差错误，偏差 {deviation_rate*100:.1f}%（超过 {self.error_threshold*100:.0f}%）"

        return ValidationResult(
            is_pass=is_pass,
            order_no=his_order.order_no,
            patient_id=his_order.patient_id,
            error_type="dosage",
            severity=severity,
            deviation_rate=deviation_rate,
            message=message,
        )

    def calculate_deviation(self, his_dosage: float, actual_dosage: float) -> float:
        """Calculate dosage deviation rate.

        Args:
            his_dosage: Dosage prescribed in HIS order
            actual_dosage: Actual dosage administered

        Returns:
            Absolute deviation rate (0.0 to infinity)
        """
        if his_dosage == 0:
            return 0.0 if actual_dosage == 0 else 1.0

        return abs(actual_dosage - his_dosage) / his_dosage

    def get_severity(self, deviation_rate: float) -> str:
        """Determine severity based on deviation rate.

        Args:
            deviation_rate: Calculated deviation rate

        Returns:
            Severity level: "normal", "warning", or "error"
        """
        if deviation_rate < self.warning_threshold:
            return "normal"
        elif deviation_rate < self.error_threshold:
            return "warning"
        else:
            return "error"


if __name__ == "__main__":
    # Quick test
    validator = DosageValidator()

    # Test case 1: Normal dosage
    order = HisOrder(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        order_time="2024-01-15 10:00", drug_name="头孢呋辛", dosage=1.5,
        unit="g", route="静滴", frequency="bid", doctor="张医生", department="内科"
    )
    record = NursingRecord(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        execution_time="2024-01-15 10:30", actual_dosage=1.5, actual_unit="g",
        actual_route="静滴", actual_frequency="bid", nurse="李护士"
    )

    result = validator.validate(order, record)
    print(f"Test 1 (normal): {result.is_pass}, {result.severity}, {result.message}")

    # Test case 2: Warning dosage (7% deviation)
    record2 = NursingRecord(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        execution_time="2024-01-15 10:30", actual_dosage=1.605, actual_unit="g",
        actual_route="静滴", actual_frequency="bid", nurse="李护士"
    )

    result2 = validator.validate(order, record2)
    print(f"Test 2 (warning): {result2.is_pass}, {result2.severity}, {result2.message}")

    # Test case 3: Error dosage (15% deviation)
    record3 = NursingRecord(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        execution_time="2024-01-15 10:30", actual_dosage=1.725, actual_unit="g",
        actual_route="静滴", actual_frequency="bid", nurse="李护士"
    )

    result3 = validator.validate(order, record3)
    print(f"Test 3 (error): {result3.is_pass}, {result3.severity}, {result3.message}")