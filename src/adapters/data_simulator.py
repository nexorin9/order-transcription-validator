"""Data simulator for generating mock HIS orders and nursing records."""
import csv
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple
from pathlib import Path

# 常见药物列表
DRUGS = [
    ("头孢呋辛", "g", 1.5),
    ("头孢曲松", "g", 2.0),
    ("阿莫西林", "g", 1.0),
    ("左氧氟沙星", "ml", 100),
    ("奥美拉唑", "mg", 40),
    ("泮托拉唑", "mg", 40),
    ("地塞米松", "mg", 5),
    ("氨溴索", "mg", 30),
    ("维生素C", "g", 2.0),
    ("氯化钾", "ml", 10),
    ("葡萄糖酸钙", "ml", 10),
    ("呋塞米", "mg", 20),
    ("吗啡", "mg", 10),
    ("芬太尼", "ug", 50),
    ("丙泊酚", "ml", 200),
]

# 途径映射
ROUTES = ["静滴", "肌注", "口服", "皮下", "静注", "雾化"]
ROUTE_ALIASES = {
    "静滴": ["静滴", "ivgtt", "IV", "静脉滴注"],
    "肌注": ["肌注", "im", "肌肉注射"],
    "口服": ["口服", "po", "PO", "口服"],
    "皮下": ["皮下", "ih", "皮下"],
    "静注": ["静注", "iv", "静脉推注"],
    "雾化": ["雾化", "吸入"],
}

# 频次映射
FREQUENCIES = ["qd", "bid", "tid", "qid", "q12h", "q8h", "q6h"]
FREQUENCY_ALIASES = {
    "qd": ["qd", "每日一次", "每日1次", "一天一次"],
    "bid": ["bid", "每日两次", "每日2次", "一天两次", "bid"],
    "tid": ["tid", "每日三次", "每日3次"],
    "qid": ["qid", "每日四次", "每日4次"],
    "q12h": ["q12h", "每12小时", "12小时一次"],
    "q8h": ["q8h", "每8小时", "8小时一次"],
    "q6h": ["q6h", "每6小时", "6小时一次"],
}

# 科室列表
DEPARTMENTS = ["内科", "外科", "儿科", "妇科", "骨科", "神经科", "心内科", "呼吸科", "消化科", "ICU"]

# 医生和护士列表
DOCTORS = ["张医生", "李医生", "王医生", "刘医生", "陈医生", "赵医生", "周医生", "吴医生"]
NURSES = ["李护士", "王护士", "张护士", "刘护士", "陈护士", "赵护士", "孙护士", "周护士"]


def random_route_alias(route: str) -> str:
    """返回途径的随机别名"""
    return random.choice(ROUTE_ALIASES.get(route, [route]))


def random_frequency_alias(freq: str) -> str:
    """返回频次的随机别名"""
    return random.choice(FREQUENCY_ALIASES.get(freq, [freq]))


class HisOrderSimulator:
    """HIS医嘱数据模拟器"""

    def __init__(self, seed: int = 42):
        random.seed(seed)

    def generate_order(self, patient_id: str, visit_id: str, order_no: str,
                       base_time: datetime, error_type: str = None) -> Dict[str, Any]:
        """生成单条HIS医嘱"""
        drug_name, unit, typical_dosage = random.choice(DRUGS)

        # 添加剂量变化
        dosage_variation = random.uniform(0.8, 1.2)
        dosage = round(typical_dosage * dosage_variation, 2)

        route = random.choice(ROUTES)
        frequency = random.choice(FREQUENCIES)

        return {
            "patient_id": patient_id,
            "visit_id": visit_id,
            "order_no": order_no,
            "order_time": base_time.strftime("%Y-%m-%d %H:%M"),
            "drug_name": drug_name,
            "dosage": dosage,
            "unit": unit,
            "route": route,
            "frequency": frequency,
            "doctor": random.choice(DOCTORS),
            "department": random.choice(DEPARTMENTS),
        }

    def generate_dataset(self, n_samples: int, error_rate: float = 0.2) -> List[Dict[str, Any]]:
        """生成模拟数据集"""
        orders = []
        for i in range(n_samples):
            patient_id = f"P{i+1:04d}"
            visit_id = f"V{i+1:04d}"
            order_no = f"ORD{i+1:05d}"
            base_time = datetime(2024, 1, 1) + timedelta(days=random.randint(0, 90))

            # 决定是否引入错误
            error_type = None
            if random.random() < error_rate:
                error_type = random.choice(["dosage", "route", "frequency", "name_swap"])

            order = self.generate_order(patient_id, visit_id, order_no, base_time, error_type)
            order["_error_type"] = error_type  # 内部标记，用于生成配对记录
            orders.append(order)

        return orders


class NursingRecordSimulator:
    """护理执行记录数据模拟器"""

    def __init__(self, seed: int = 42):
        random.seed(seed)

    def generate_record(self, his_order: Dict[str, Any], base_time: datetime) -> Dict[str, Any]:
        """根据HIS医嘱生成护理执行记录"""
        error_type = his_order.get("_error_type")

        # 正常情况下，执行剂量与医嘱一致
        actual_dosage = his_order["dosage"]
        actual_route = his_order["route"]
        actual_frequency = his_order["frequency"]
        actual_drug = his_order["drug_name"]

        # 引入错误
        if error_type == "dosage":
            # 剂量偏差 >10%
            deviation = random.choice([0.85, 1.15])  # 偏差 ±15%
            actual_dosage = round(his_order["dosage"] * deviation, 2)

        elif error_type == "route":
            # 途径错误 - 随机选择一个不同的途径
            other_routes = [r for r in ROUTES if r != his_order["route"]]
            actual_route = random.choice(other_routes)

        elif error_type == "frequency":
            # 频次错误
            other_freqs = [f for f in FREQUENCIES if f != his_order["frequency"]]
            actual_frequency = random.choice(other_freqs)

        elif error_type == "name_swap":
            # 张冠李戴 - 用一个相似的药名替换
            other_drugs = [d for d in DRUGS if d[0] != his_order["drug_name"]]
            actual_drug = random.choice(other_drugs)[0]

        # 执行时间：医嘱后30-90分钟
        execution_time = base_time + timedelta(minutes=random.randint(30, 90))

        return {
            "patient_id": his_order["patient_id"],
            "visit_id": his_order["visit_id"],
            "order_no": his_order["order_no"],
            "execution_time": execution_time.strftime("%Y-%m-%d %H:%M"),
            "actual_dosage": actual_dosage,
            "actual_unit": his_order["unit"],
            "actual_route": actual_route,
            "actual_frequency": actual_frequency,
            "actual_drug": actual_drug,  # 用于张冠李戴检测
            "nurse": random.choice(NURSES),
            "signature": random.choice(NURSES),
        }


def generate_dataset(n_samples: int = 100, error_rate: float = 0.2,
                     seed: int = 42) -> Tuple[List[Dict], List[Dict]]:
    """生成配对的HIS医嘱和护理执行记录数据集"""
    random.seed(seed)

    order_sim = HisOrderSimulator(seed=seed)
    nursing_sim = NursingRecordSimulator(seed=seed)

    his_orders = order_sim.generate_dataset(n_samples, error_rate)
    nursing_records = []

    for order in his_orders:
        base_time = datetime.strptime(order["order_time"], "%Y-%m-%d %H:%M")
        record = nursing_sim.generate_record(order, base_time)
        nursing_records.append(record)

    # 移除内部标记
    for order in his_orders:
        order.pop("_error_type", None)

    return his_orders, nursing_records


def save_to_csv(orders: List[Dict], nursing_records: List[Dict],
                his_file: str, nursing_file: str):
    """保存为CSV格式"""
    if orders:
        with open(his_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=orders[0].keys())
            writer.writeheader()
            writer.writerows(orders)

    if nursing_records:
        # nursing_records 可能包含 actual_drug 字段（用于内部检测）
        nursing_fields = [k for k in nursing_records[0].keys() if k != "actual_drug"]
        with open(nursing_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=nursing_fields)
            writer.writeheader()
            for record in nursing_records:
                row = {k: v for k, v in record.items() if k != "actual_drug"}
                writer.writerow(row)


def save_to_json(orders: List[Dict], nursing_records: List[Dict],
                 his_file: str, nursing_file: str):
    """保存为JSON格式"""
    with open(his_file, "w", encoding="utf-8") as f:
        json.dump(orders, f, ensure_ascii=False, indent=2)

    # 移除 actual_drug 用于 JSON 输出
    nursing_clean = []
    for record in nursing_records:
        clean_record = {k: v for k, v in record.items() if k != "actual_drug"}
        nursing_clean.append(clean_record)

    with open(nursing_file, "w", encoding="utf-8") as f:
        json.dump(nursing_clean, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    # 测试数据生成
    orders, nursing_records = generate_dataset(n_samples=10, error_rate=0.3)

    print("=== HIS Orders ===")
    for order in orders[:3]:
        print(order)

    print("\n=== Nursing Records ===")
    for record in nursing_records[:3]:
        print(record)