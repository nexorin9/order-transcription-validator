"""Route validator for checking medication administration route consistency."""
from typing import Optional, Dict, List
from ..data_models import HisOrder, NursingRecord, ValidationResult


# Route standardization mapping
ROUTE_MAPPING = {
    # 静脉类
    "静滴": ["静滴", "ivgtt", "IV", "静脉滴注", "点滴", "静点"],
    "静注": ["静注", "iv", "静脉推注", "静推"],
    "静脉": ["静滴", "ivgtt", "IV", "静脉滴注"],
    # 肌肉注射
    "肌注": ["肌注", "im", "肌肉注射", "肌内"],
    # 口服
    "口服": ["口服", "po", "PO", "口服给药"],
    "po": ["口服", "po", "PO", "口服给药"],
    # 皮下
    "皮下": ["皮下", "ih", "皮下注射"],
    # 雾化/吸入
    "雾化": ["雾化", "吸入", "雾化吸入"],
    "吸入": ["雾化", "吸入", "雾化吸入"],
}


class RouteValidator:
    """Validates medication administration route consistency."""

    def __init__(self):
        """Initialize route validator with route mapping."""
        # Build reverse lookup: alias -> standard route
        self._alias_to_standard: Dict[str, str] = {}
        for standard, aliases in ROUTE_MAPPING.items():
            for alias in aliases:
                self._alias_to_standard[alias.lower()] = standard

    def standardize_route(self, route: str) -> str:
        """Standardize a route expression to canonical form.

        Args:
            route: Route expression (e.g., "ivgtt", "静滴", "PO")

        Returns:
            Standardized route name (e.g., "静滴")
        """
        if not route:
            return route

        route_lower = route.lower().strip()
        return self._alias_to_standard.get(route_lower, route)

    def validate(self, his_order: HisOrder, nursing_record: NursingRecord) -> ValidationResult:
        """Validate route consistency between HIS order and nursing record.

        Args:
            his_order: HIS order record
            nursing_record: Nursing execution record

        Returns:
            ValidationResult with route mismatch details
        """
        std_order_route = self.standardize_route(his_order.route)
        std_nursing_route = self.standardize_route(nursing_record.actual_route)

        is_mismatch = std_order_route != std_nursing_route

        if is_mismatch:
            severity = "error"
            message = f"途径不一致：医嘱 {his_order.route}({std_order_route}) vs 执行 {nursing_record.actual_route}({std_nursing_route})"
            is_pass = False
        else:
            severity = "normal"
            message = "途径一致"
            is_pass = True

        return ValidationResult(
            is_pass=is_pass,
            order_no=his_order.order_no,
            patient_id=his_order.patient_id,
            error_type="route",
            severity=severity,
            deviation_rate=None,
            message=message,
        )


if __name__ == "__main__":
    validator = RouteValidator()

    # Test route standardization
    test_routes = ["静滴", "ivgtt", "IV", "肌注", "im", "口服", "po"]
    print("Route standardization tests:")
    for route in test_routes:
        print(f"  {route} -> {validator.standardize_route(route)}")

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
    print(f"\nNormal route: {result1.is_pass}, {result1.message}")

    # Error case - IV vs 肌注
    record2 = NursingRecord(
        patient_id="P001", visit_id="V001", order_no="ORD001",
        execution_time="2024-01-15 10:30", actual_dosage=1.5, actual_unit="g",
        actual_route="肌注", actual_frequency="bid", nurse="李护士"
    )
    result2 = validator.validate(order, record2)
    print(f"Wrong route: {result2.is_pass}, {result2.message}")