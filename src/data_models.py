"""Data models for HIS orders and nursing records."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any


@dataclass
class HisOrder:
    """HIS 医嘱数据模型"""
    patient_id: str
    visit_id: str
    order_no: str
    order_time: str
    drug_name: str
    dosage: float
    unit: str
    route: str
    frequency: str
    doctor: str
    department: str

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "patient_id": self.patient_id,
            "visit_id": self.visit_id,
            "order_no": self.order_no,
            "order_time": self.order_time,
            "drug_name": self.drug_name,
            "dosage": self.dosage,
            "unit": self.unit,
            "route": self.route,
            "frequency": self.frequency,
            "doctor": self.doctor,
            "department": self.department,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "HisOrder":
        """从字典创建"""
        required_fields = ["patient_id", "visit_id", "order_no", "order_time",
                          "drug_name", "dosage", "unit", "route", "frequency",
                          "doctor", "department"]
        for f in required_fields:
            if f not in data:
                raise ValueError(f"Missing required field: {f}")

        return cls(
            patient_id=str(data["patient_id"]),
            visit_id=str(data["visit_id"]),
            order_no=str(data["order_no"]),
            order_time=str(data["order_time"]),
            drug_name=str(data["drug_name"]),
            dosage=float(data["dosage"]),
            unit=str(data["unit"]),
            route=str(data["route"]),
            frequency=str(data["frequency"]),
            doctor=str(data["doctor"]),
            department=str(data["department"]),
        )

    def __repr__(self) -> str:
        return (f"HisOrder(patient={self.patient_id}, order_no={self.order_no}, "
                f"drug={self.drug_name}, dosage={self.dosage}{self.unit})")


@dataclass
class NursingRecord:
    """护理执行记录数据模型"""
    patient_id: str
    visit_id: str
    order_no: str
    execution_time: str
    actual_dosage: float
    actual_unit: str
    actual_route: str
    actual_frequency: str
    nurse: str
    signature: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "patient_id": self.patient_id,
            "visit_id": self.visit_id,
            "order_no": self.order_no,
            "execution_time": self.execution_time,
            "actual_dosage": self.actual_dosage,
            "actual_unit": self.actual_unit,
            "actual_route": self.actual_route,
            "actual_frequency": self.actual_frequency,
            "nurse": self.nurse,
            "signature": self.signature,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NursingRecord":
        """从字典创建"""
        required_fields = ["patient_id", "visit_id", "order_no", "execution_time",
                          "actual_dosage", "actual_unit", "actual_route",
                          "actual_frequency", "nurse"]
        for f in required_fields:
            if f not in data:
                raise ValueError(f"Missing required field: {f}")

        return cls(
            patient_id=str(data["patient_id"]),
            visit_id=str(data["visit_id"]),
            order_no=str(data["order_no"]),
            execution_time=str(data["execution_time"]),
            actual_dosage=float(data["actual_dosage"]),
            actual_unit=str(data["actual_unit"]),
            actual_route=str(data["actual_route"]),
            actual_frequency=str(data["actual_frequency"]),
            nurse=str(data["nurse"]),
            signature=data.get("signature"),
        )

    def link_to_order(self, order_no: str) -> bool:
        """关联到医嘱"""
        return self.order_no == order_no

    def __repr__(self) -> str:
        return (f"NursingRecord(patient={self.patient_id}, order_no={self.order_no}, "
                f"actual_dosage={self.actual_dosage}{self.actual_unit})")


@dataclass
class ValidationResult:
    """校验结果数据模型"""
    is_pass: bool
    order_no: str
    patient_id: str
    error_type: str
    severity: str  # normal, warning, error
    deviation_rate: Optional[float] = None
    message: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_pass": self.is_pass,
            "order_no": self.order_no,
            "patient_id": self.patient_id,
            "error_type": self.error_type,
            "severity": self.severity,
            "deviation_rate": self.deviation_rate,
            "message": self.message,
        }