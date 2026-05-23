"""Python CLI entry point for order transcription validation."""
import argparse
import json
import sys
from pathlib import Path

from .data_models import HisOrder, NursingRecord
from .engine.validation_engine import ValidationEngine
from .adapters.his_adapter import load_his_orders, save_his_orders
from .adapters.nursing_adapter import load_nursing_records, align_records
from .cli_reporter import CliReporter


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="医嘱转录双向校验引擎",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--his-orders",
        type=str,
        help="HIS 医嘱数据文件路径 (CSV/JSON)",
    )
    parser.add_argument(
        "--nursing-records",
        type=str,
        help="护理执行记录数据文件路径 (CSV/JSON)",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        help="数据目录（包含 his_orders.csv 和 nursing_records.csv）",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.10,
        help="剂量偏差阈值（默认 0.10，即 10%%）",
    )
    parser.add_argument(
        "--warning-threshold",
        type=float,
        default=0.05,
        help="剂量偏差警告阈值（默认 0.05，即 5%%）",
    )
    parser.add_argument(
        "--output-format",
        type=str,
        choices=["json", "csv", "html", "cli"],
        default="cli",
        help="输出格式（默认 cli）",
    )
    parser.add_argument(
        "--output",
        type=str,
        help="输出文件路径",
    )
    parser.add_argument(
        "--time-window",
        type=int,
        default=30,
        help="时序对齐窗口（分钟，默认 30）",
    )
    return parser.parse_args()


def main():
    """Main CLI entry point."""
    args = parse_args()

    # Determine data source
    his_file = None
    nursing_file = None

    if args.his_orders and args.nursing_records:
        his_file = args.his_orders
        nursing_file = args.nursing_records
    elif args.data_dir:
        data_dir = Path(args.data_dir)
        his_file = str(data_dir / "his_orders.csv")
        nursing_file = str(data_dir / "nursing_records.csv")
    else:
        # Use default data directory
        his_file = "data/sample_his_orders.csv"
        nursing_file = "data/sample_nursing_records.csv"

    # Load data
    print(f"加载 HIS 医嘱数据: {his_file}")
    try:
        his_orders = load_his_orders(his_file)
        print(f"  加载 {len(his_orders)} 条 HIS 医嘱")
    except FileNotFoundError:
        print(f"错误: 文件不存在 {his_file}")
        print("使用 --his-orders 和 --nursing-records 指定数据文件，或使用 --data-dir 指定目录")
        sys.exit(1)

    print(f"加载护理执行记录: {nursing_file}")
    try:
        nursing_records = load_nursing_records(nursing_file)
        print(f"  加载 {len(nursing_records)} 条护理执行记录")
    except FileNotFoundError:
        print(f"错误: 文件不存在 {nursing_file}")
        sys.exit(1)

    # Align records
    print("对齐 HIS 医嘱与护理执行记录...")
    pairs = align_records(his_orders, nursing_records, time_window_minutes=args.time_window)
    print(f"  匹配 {len(pairs)} 条记录")

    if not pairs:
        print("错误: 未找到任何匹配的记录")
        sys.exit(1)

    # Run validation
    print(f"运行校验（阈值: {args.threshold*100:.0f}%%）...")
    engine = ValidationEngine(dosage_threshold=args.threshold, warning_threshold=args.warning_threshold)
    stats = engine.validate_batch(pairs)

    # Output results
    if args.output_format == "json":
        output = json.dumps(stats, ensure_ascii=False, indent=2)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
            print(f"JSON 报告已保存到: {args.output}")
        else:
            print(output)

    elif args.output_format == "cli":
        reporter = CliReporter()
        reporter.print_summary(stats)
        reporter.print_error_distribution(stats)
        reporter.print_department_summary(stats)
        reporter.print_suspicious_records(stats, limit=20)

    elif args.output_format == "html":
        # Generate HTML report
        from .html_exporter import generate_html_report
        html = generate_html_report(stats)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(html)
            print(f"HTML 报告已保存到: {args.output}")
        else:
            print(html)

    else:
        # CSV format
        import csv
        output = []
        for rec in stats.get("error_records", []):
            order = rec.get("his_order", {})
            results = rec.get("results", [])
            first_error = next((r for r in results if not r.is_pass), None) if results else None
            if first_error:
                output.append({
                    "科室": order.get("department", ""),
                    "患者ID": order.get("patient_id", ""),
                    "医嘱号": order.get("order_no", ""),
                    "药品": order.get("drug_name", ""),
                    "错误类型": first_error.error_type,
                    "严重程度": first_error.severity,
                    "详情": first_error.message,
                })

        if args.output:
            with open(args.output, "w", newline="", encoding="utf-8") as f:
                if output:
                    writer = csv.DictWriter(f, fieldnames=output[0].keys())
                    writer.writeheader()
                    writer.writerows(output)
            print(f"CSV 报告已保存到: {args.output}")
        else:
            for row in output:
                print(row)


if __name__ == "__main__":
    main()