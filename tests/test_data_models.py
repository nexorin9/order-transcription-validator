# Test data models
from src.data_models import HisOrder, NursingRecord


def test_his_order_from_dict():
    """Test HisOrder.from_dict() normal case"""
    data = {
        'patient_id': 'P001', 'visit_id': 'V001', 'order_no': 'ORD001',
        'order_time': '2024-01-15 10:00', 'drug_name': '头孢呋辛', 'dosage': 1.5,
        'unit': 'g', 'route': '静滴', 'frequency': 'bid', 'doctor': '张医生', 'department': '内科'
    }
    order = HisOrder.from_dict(data)
    assert order.patient_id == 'P001'
    assert order.drug_name == '头孢呋辛'
    assert order.dosage == 1.5
    print("test_his_order_from_dict passed")


def test_his_order_missing_field():
    """Test HisOrder raises exception for missing required field"""
    data = {
        'patient_id': 'P001', 'visit_id': 'V001',
        # missing order_no and other fields
    }
    try:
        HisOrder.from_dict(data)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "order_no" in str(e)
    print("test_his_order_missing_field passed")


def test_nursing_record_from_dict():
    """Test NursingRecord.from_dict() normal case"""
    data = {
        'patient_id': 'P001', 'visit_id': 'V001', 'order_no': 'ORD001',
        'execution_time': '2024-01-15 10:30', 'actual_dosage': 1.5,
        'actual_unit': 'g', 'actual_route': '静滴', 'actual_frequency': 'bid',
        'nurse': '李护士', 'signature': '李护士'
    }
    record = NursingRecord.from_dict(data)
    assert record.patient_id == 'P001'
    assert record.actual_dosage == 1.5
    assert record.link_to_order('ORD001') == True
    print("test_nursing_record_from_dict passed")


def test_nursing_time_parsing():
    """Test NursingRecord time format parsing"""
    data = {
        'patient_id': 'P001', 'visit_id': 'V001', 'order_no': 'ORD001',
        'execution_time': '2024-01-15 14:30', 'actual_dosage': 1.5,
        'actual_unit': 'g', 'actual_route': '静滴', 'actual_frequency': 'bid',
        'nurse': '李护士'
    }
    record = NursingRecord.from_dict(data)
    assert record.execution_time == '2024-01-15 14:30'
    print("test_nursing_time_parsing passed")


def test_his_order_to_dict():
    """Test HisOrder.to_dict()"""
    data = {
        'patient_id': 'P001', 'visit_id': 'V001', 'order_no': 'ORD001',
        'order_time': '2024-01-15 10:00', 'drug_name': '头孢呋辛', 'dosage': 1.5,
        'unit': 'g', 'route': '静滴', 'frequency': 'bid', 'doctor': '张医生', 'department': '内科'
    }
    order = HisOrder.from_dict(data)
    d = order.to_dict()
    assert d['patient_id'] == 'P001'
    assert d['drug_name'] == '头孢呋辛'
    print("test_his_order_to_dict passed")


if __name__ == "__main__":
    test_his_order_from_dict()
    test_his_order_missing_field()
    test_nursing_record_from_dict()
    test_nursing_time_parsing()
    test_his_order_to_dict()
    print("\nAll data model tests passed!")