"""Frequency validator for checking medication administration frequency consistency."""
from typing import Optional, Dict, List
from ..data_models import HisOrder, NursingRecord, ValidationResult


# Frequency standardization mapping
FREQUENCY_MAPPING = {
    "qd": ["qd", "每日一次", "每日1次", "一天一次", "每日"],
    "bid": ["bid", "每日两次", "每日2次", "一天两次", "每日二次", "2次/日"],
    "tid": ["tid", "每日三次", "每日3次", "一天三次", "3次/日"],
    "qid": ["qid", "每日四次", "每日4次", "一天四次", "4次/日"],
    "q12h": ["q12h", "每12小时", "12小时一次", "每12小时一次"],
    "q8h": ["q8h", "每8小时", "8小时一次", "每8小时一次"],
    "q6h": ["q6h", "每6小时", "6小时一次", "每6小时一次"],
    "q4h": ["q4h", "每4小时", "4小时一次", "每4小时一次"],
    "prn": ["prn", "必要时", "需要时"],
}


class FrequencyValidator:
    """Validates medication administration frequency consistency."""

    def __init__(self):
        """Initialize frequency validator with frequency mapping."""
        # Build reverse lookup: alias -> standard frequency
        self._alias_to_standard: Dict[str, str] = {}
        for standard, aliases in FREQUENCY_MAPPING.items():
            for alias in aliases:
                self._alias_to_standard[alias.lower()] = standard

    def standardize_frequency(self, freq: str) -> str:
        """Standardize a frequency expression to canonical form.

        Args:
            freq: Frequency expression (e.g., "bid", "每日两次")

        Returns:
            Standardized frequency name (e.g., "bid")
        """
        if not freq:
            return freq

        freq_lower = freq.lower().strip()
        return self._alias_to_standard.get(freq_lower, freq)

    def validate(self, his_order: HisOrder, nursing_record: NursingRecord) -> ValidationResult:
        """Validate frequency consistency between HIS order and nursing record.

        Args:
            his_order: HIS order record
            nursing_record: Nursing execution record

        Returns:
            ValidationResult with frequency mismatch details
        """
        std_order_freq = self.standardize_frequency(his_order.frequency)
        std_nursing_freq = self.standardize_frequency(nursing_record.actual_frequency)

        is_mismatch = std_order_freq != std_nursing_freq

        if is_mismatch:
            severity = "error"
            message = f"频次不一致：医嘱 {his_order.frequency}({std_order_freq}) vs 执行 {nursing_record.actual_frequency}({std_nursing_freq})"
            is_pass = False
        else:
            severity = "normal"
            message = "频次一致"
            is_pass = True

        return ValidationResult(
            is_pass=is_pass,
            order_no=his_order.order_no,
            patient_id=his_order.patient_id,
            error_type="frequency",
            severity=severity,
            deviation_rate=None,
            message=message,
        )


if __name__ == "__main__":
    validator = FrequencyValidator()

    # Test frequency standardization
    test_freqs = ["qd", "bid", "每日两次", "tid", "3次/日", "q12h", "每8小时"]
    print("Frequency standardization tests:")
    for freq in test_freqs:
        print(f"  {freq} -> {validator.standardize_frequency(freq)}")

    # Test validation
    order = HisOrder(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        order_time="2024-01-15 10:00", drug_name="头孢呋辛", dosage=1.5,
        unit="g", route="静滴", frequency="bid", doctor="张医生", department="内科"
    )

    # Normal case
    record1 = NursingRecord(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        execution_time="2024-01-15 10:30", actual_dosage=1.5, actual_unit="g",
        actual_route="静滴", actual_frequency="bid", nurse="李护士"
    )
    result1 = validator.validate(order, record1)
    print(f"\nNormal frequency: {result1.is_pass}, {result1.message}")

    # Error case - qid vs bid
    record2 = NursingRecord(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        execution_time="2024-01-15 10:30", actual_dosage=1.5, actual_unit="g",
        actual_route="静滴", actual_frequency="qid", nurse="李护士"
    )
    result2 = validator.validate(order, record2)
    print(f"Wrong frequency: {result2.is_pass}, {result2.message}")