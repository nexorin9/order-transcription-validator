"""CLI report generator using Rich library."""
from typing import List, Dict, Any, Optional, Callable
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, BarColumn, TextColumn
from rich.text import Text
import csv


class CliReporter:
    """CLI 彩色报告生成器"""

    def __init__(self):
        self.console = Console()
        self._current_results: List[Dict[str, Any]] = []
        self._current_stats: Dict[str, Any] = {}

    def print_summary(self, stats: Dict[str, Any]) -> None:
        """输出总体统计摘要

        Args:
            stats: ValidationEngine.validate_batch() output
        """
        total = stats.get("total", 0)
        errors = stats.get("errors", 0)
        error_rate = stats.get("error_rate", 0.0)

        # 颜色根据错误率
        if error_rate < 0.05:
            rate_color = "green"
        elif error_rate < 0.10:
            rate_color = "yellow"
        else:
            rate_color = "red"

        self.console.print()
        self.console.print(Panel(
            f"[bold]医嘱转录校验报告[/bold]\n\n"
            f"总记录数: [cyan]{total}[/cyan]\n"
            f"错误数: [bold {rate_color}]{errors}[/bold {rate_color}]\n"
            f"错误率: [bold {rate_color}]{error_rate:.1%}[/bold {rate_color}]",
            title="总体统计",
            border_style="blue",
        ))

        # Store for later use
        self._current_stats = stats

    def print_error_distribution(self, stats: Dict[str, Any]) -> None:
        """输出按错误类型分布

        Args:
            stats: ValidationEngine.validate_batch() output
        """
        errors = stats.get("error_type_distribution", {})
        self.console.print()
        table = Table(title="错误类型分布", show_header=True, header_style="bold magenta")
        table.add_column("错误类型", style="cyan", width=20)
        table.add_column("数量", justify="right", style="yellow", width=10)
        table.add_column("说明", style="white", width=30)

        error_descriptions = {
            "dosage": "剂量偏差超过阈值",
            "route": "给药途径不一致",
            "frequency": "频次不一致",
            "name_swap": "药物名称不匹配（张冠李戴）",
        }

        total = sum(errors.values())
        for err_type, count in sorted(errors.items(), key=lambda x: -x[1]):
            desc = error_descriptions.get(err_type, err_type)
            pct = f"({count/total*100:.1f}%)" if total > 0 else ""
            table.add_row(err_type, str(count), f"{desc} {pct}")

        self.console.print(table)

    def print_suspicious_records(self, stats: Dict[str, Any], limit: int = 20) -> None:
        """输出可疑记录明细表

        Args:
            stats: ValidationEngine.validate_batch() output
            limit: 最多显示条数
        """
        self.console.print()
        error_records = stats.get("error_records", [])
        if not error_records:
            self.console.print("[green]✓ 未发现可疑记录[/green]")
            return

        table = Table(
            title=f"可疑记录明细 (共 {len(error_records)} 条，前 {min(limit, len(error_records))} 条)",
            show_header=True,
            header_style="bold red",
        )
        table.add_column("科室", style="cyan", width=12)
        table.add_column("患者ID", style="white", width=10)
        table.add_column("医嘱号", style="white", width=10)
        table.add_column("药物", style="yellow", width=15)
        table.add_column("错误类型", style="red", width=12)
        table.add_column("严重程度", width=10)
        table.add_column("详情", style="white", width=25)

        severity_colors = {
            "normal": "green",
            "warning": "yellow",
            "error": "red",
        }

        for rec in error_records[:limit]:
            order = rec.get("his_order", {})
            # his_order might be a dataclass or dict - handle both
            if hasattr(order, 'patient_id'):
                # It's a HisOrder dataclass object
                patient_id = order.patient_id
                order_no = order.order_no
                drug_name = order.drug_name
                dept = order.department
            else:
                # It's a dict
                patient_id = order.get("patient_id", rec.get("patient_id", ""))
                order_no = order.get("order_no", rec.get("order_no", ""))
                drug_name = order.get("drug_name", "")
                dept = order.get("department", rec.get("department", ""))

            # Get the first error result
            results = rec.get("results", [])
            if results:
                first_error = next((r for r in results if not r.is_pass), results[0])
                err_type = first_error.error_type
                severity = first_error.severity
                message = first_error.message
            else:
                err_type = "unknown"
                severity = "unknown"
                message = ""

            sev_display = f"[{severity_colors.get(severity, 'white')}]{severity}[/{severity_colors.get(severity, 'white')}]"

            table.add_row(
                dept,
                patient_id,
                order_no,
                drug_name,
                err_type,
                sev_display,
                message[:30] if message else "",
            )

        self.console.print(table)
        self._current_results = error_records

    def print_department_summary(self, stats: Dict[str, Any]) -> None:
        """输出科室级统计

        Args:
            stats: ValidationEngine.validate_batch() output
        """
        self.console.print()
        dept_ranking = stats.get("department_ranking", [])

        if not dept_ranking:
            self.console.print("[yellow]无科室统计数据[/yellow]")
            return

        table = Table(title="科室质量排名", show_header=True, header_style="bold cyan")
        table.add_column("排名", justify="center", width=5)
        table.add_column("科室", style="cyan", width=15)
        table.add_column("总记录", justify="right", width=8)
        table.add_column("错误数", justify="right", width=8)
        table.add_column("错误率", justify="right", width=10)

        for rank, dept_data in enumerate(dept_ranking, 1):
            err_rate = dept_data.get("error_rate", 0)
            if err_rate < 0.05:
                rate_color = "green"
            elif err_rate < 0.10:
                rate_color = "yellow"
            else:
                rate_color = "red"

            table.add_row(
                str(rank),
                dept_data.get("department", ""),
                str(dept_data.get("total", 0)),
                str(dept_data.get("errors", 0)),
                f"[{rate_color}]{err_rate:.1%}[/{rate_color}]",
            )

        self.console.print(table)

    def print_progress(self, current: int, total: int, message: str = "") -> None:
        """打印进度条"""
        with Progress(
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            console=self.console,
        ) as progress:
            task = progress.add_task(message or "处理中...", total=total)
            progress.update(task, completed=current)

    def filter_by_department(self, dept: str) -> List[Dict[str, Any]]:
        """Filter records by department"""
        return [r for r in self._current_results if self._get_dept(r) == dept]

    def _get_dept(self, rec):
        order = rec.get("his_order", {})
        if hasattr(order, 'department'):
            return order.department
        return order.get("department", rec.get("department", ""))

    def _get_results(self, rec):
        return rec.get("results", [])

    def filter_by_error_type(self, error_type: str) -> List[Dict[str, Any]]:
        """Filter records by error type"""
        return [
            r for r in self._current_results
            if any(res.error_type == error_type for res in self._get_results(r))
        ]

    def filter_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """Filter records by severity"""
        return [
            r for r in self._current_results
            if any(res.severity == severity for res in self._get_results(r))
        ]

    def export_to_csv(self, records: List[Dict[str, Any]], path: str) -> None:
        """Export records to CSV file

        Args:
            records: List of error records to export
            path: Output CSV file path
        """
        if not records:
            self.console.print("[yellow]无可导出记录[/yellow]")
            return

        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["科室", "患者ID", "医嘱号", "药物", "错误类型", "严重程度", "详情"])

            for rec in records:
                order = rec.get("his_order", {})
                results = rec.get("results", [])
                first_error = next((r for r in results if not r.is_pass), None) if results else None

                writer.writerow([
                    order.get("department", ""),
                    order.get("patient_id", ""),
                    order.get("order_no", ""),
                    order.get("drug_name", ""),
                    first_error.error_type if first_error else "",
                    first_error.severity if first_error else "",
                    first_error.message if first_error else "",
                ])

        self.console.print(f"[green]✓ 已导出 {len(records)} 条记录到 {path}[/green]")

    def interactive_menu(self, stats: Dict[str, Any]) -> None:
        """Show interactive menu for filtering and exporting

        Args:
            stats: ValidationEngine.validate_batch() output
        """
        error_records = stats.get("error_records", [])
        if not error_records:
            self.console.print("[green]✓ 未发现可疑记录[/green]")
            return

        self.console.print("\n[bold cyan]=== 交互式查询 ===[/bold cyan]")
        self.console.print("1. 按科室查看错误记录")
        self.console.print("2. 按错误类型查看")
        self.console.print("3. 按严重程度查看 (warning/error)")
        self.console.print("4. 导出当前过滤结果到 CSV")
        self.console.print("0. 退出")

        self._current_results = error_records

        # Simple non-interactive demo - just show filtered results
        # In real usage, this would be interactive
        pass