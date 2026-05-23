/**
 * HTML Report Generator for Order Transcription Validation
 * 生成错误分布热力图、科室下钻等可视化 HTML
 */

interface ValidationResult {
  order_no: string;
  patient_id: string;
  department: string;
  drug_name: string;
  errors: ValidationError[];
  severity: 'normal' | 'warning' | 'error';
}

interface ValidationError {
  type: 'dosage' | 'route' | 'frequency' | 'name_mismatch';
  expected: string;
  actual: string;
  deviation?: number;
  severity: 'normal' | 'warning' | 'error';
  message: string;
}

interface SummaryStats {
  total: number;
  error_count: number;
  error_rate: number;
  by_type: Record<string, number>;
  by_department: Record<string, { total: number; errors: number; rate: number }>;
  by_severity: Record<string, number>;
}

interface ReportData {
  results: ValidationResult[];
  summary: SummaryStats;
}

export function generateHtml(data: ReportData): string {
  const { results, summary } = data;

  return `<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>医嘱转录校验报告</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f5f7fa; color: #333; }
    .container { max-width: 1400px; margin: 0 auto; padding: 20px; }
    h1 { color: #1a1a1a; margin-bottom: 20px; font-size: 24px; }
    h2 { color: #333; margin: 20px 0 10px; font-size: 18px; }

    .summary-panel { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 16px; margin-bottom: 30px; }
    .summary-card { background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); }
    .summary-card .label { color: #666; font-size: 14px; margin-bottom: 8px; }
    .summary-card .value { font-size: 28px; font-weight: bold; color: #1a1a1a; }
    .summary-card .value.error { color: #e53935; }
    .summary-card .value.warning { color: #fb8c00; }
    .summary-card .value.success { color: #43a047; }

    .heatmap-section { background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); margin-bottom: 20px; }
    .heatmap { width: 100%; border-collapse: collapse; }
    .heatmap th, .heatmap td { border: 1px solid #e0e0e0; padding: 12px; text-align: center; font-size: 13px; }
    .heatmap th { background: #f5f7fa; font-weight: 600; }
    .heatmap td.dept { text-align: left; font-weight: 500; background: #fafafa; }
    .heatmap td { cursor: pointer; transition: all 0.2s; }
    .heatmap td:hover { transform: scale(1.05); box-shadow: 0 2px 8px rgba(0,0,0,0.15); }
    .cell-error { background: #ffcdd2; color: #c62828; }
    .cell-warning { background: #ffe0b2; color: #e65100; }
    .cell-normal { background: #c8e6c9; color: #2e7d32; }
    .cell-empty { background: #f5f5f5; color: #9e9e9e; }

    .error-table-section { background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); margin-bottom: 20px; }
    .error-table { width: 100%; border-collapse: collapse; }
    .error-table th, .error-table td { border: 1px solid #e0e0e0; padding: 12px; text-align: left; font-size: 13px; }
    .error-table th { background: #f5f7fa; font-weight: 600; }
    .error-table tr:hover { background: #f5f7fa; }
    .badge { display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: 600; }
    .badge-error { background: #ffcdd2; color: #c62828; }
    .badge-warning { background: #ffe0b2; color: #e65100; }
    .badge-normal { background: #c8e6c9; color: #2e7d32; }

    .detail-panel { display: none; background: white; border-radius: 8px; padding: 20px; box-shadow: 0 2px 8px rgba(0,0,0,0.08); margin-bottom: 20px; }
    .detail-panel.active { display: block; }
    .detail-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
    .detail-title { font-size: 18px; font-weight: 600; }
    .close-btn { background: #f5f7fa; border: none; padding: 8px 16px; border-radius: 4px; cursor: pointer; font-size: 14px; }
    .close-btn:hover { background: #e0e0e0; }

    .severity-legend { display: flex; gap: 20px; margin-bottom: 20px; font-size: 13px; }
    .legend-item { display: flex; align-items: center; gap: 8px; }
    .legend-color { width: 20px; height: 20px; border-radius: 4px; }
  </style>
</head>
<body>
  <div class="container">
    <h1>医嘱转录双向校验报告</h1>

    <div class="severity-legend">
      <div class="legend-item"><div class="legend-color cell-error"></div>错误 (>10%偏差)</div>
      <div class="legend-item"><div class="legend-color cell-warning"></div>警告 (5-10%偏差)</div>
      <div class="legend-item"><div class="legend-color cell-normal"></div>正常 (<5%偏差)</div>
    </div>

    <div class="summary-panel">
      <div class="summary-card">
        <div class="label">总记录数</div>
        <div class="value">${summary.total}</div>
      </div>
      <div class="summary-card">
        <div class="label">异常数</div>
        <div class="value error">${summary.error_count}</div>
      </div>
      <div class="summary-card">
        <div class="label">异常率</div>
        <div class="value ${summary.error_rate > 0.1 ? 'error' : summary.error_rate > 0.05 ? 'warning' : 'success'}">${(summary.error_rate * 100).toFixed(1)}%</div>
      </div>
      <div class="summary-card">
        <div class="label">错误类型分布</div>
        <div class="value" style="font-size:16px;">
          ${Object.entries(summary.by_type).map(([type, count]) => `${type}:${count}`).join(' | ') || '无'}
        </div>
      </div>
    </div>

    <div class="heatmap-section">
      <h2>科室 × 错误类型 热力图</h2>
      ${generateHeatmap(results, summary)}
    </div>

    <div class="error-table-section">
      <h2>异常记录明细</h2>
      ${generateErrorTable(results)}
    </div>

    <div class="detail-panel" id="detailPanel">
      <div class="detail-header">
        <div class="detail-title" id="detailTitle">科室详情</div>
        <button class="close-btn" onclick="closeDetail()">关闭</button>
      </div>
      <div id="detailContent"></div>
    </div>
  </div>

  <script>
    function showDetail(dept) {
      const panel = document.getElementById('detailPanel');
      const title = document.getElementById('detailTitle');
      const content = document.getElementById('detailContent');

      title.textContent = dept + ' - 异常记录明细';
      const filtered = ${JSON.stringify(results)}.filter(r => r.department === dept && r.errors.length > 0);
      content.innerHTML = generateTableHtml(filtered);
      panel.classList.add('active');
      panel.scrollIntoView({ behavior: 'smooth' });
    }

    function closeDetail() {
      document.getElementById('detailPanel').classList.remove('active');
    }

    function generateTableHtml(records) {
      if (records.length === 0) return '<p>无异常记录</p>';
      let html = '<table class="error-table"><thead><tr><th>医嘱号</th><th>患者</th><th>药品</th><th>错误类型</th><th>详情</th><th>严重度</th></tr></thead><tbody>';
      for (const r of records) {
        for (const e of r.errors) {
          html += '<tr><td>' + r.order_no + '</td><td>' + r.patient_id + '</td><td>' + r.drug_name + '</td><td>' + e.type + '</td><td>' + e.message + '</td><td><span class="badge badge-' + e.severity + '">' + e.severity + '</span></td></tr>';
        }
      }
      html += '</tbody></table>';
      return html;
    }
  </script>
</body>
</html>`;
}

function generateHeatmap(results: ValidationResult[], summary: SummaryStats): string {
  const departments = [...new Set(results.map(r => r.department))];
  const errorTypes = ['dosage', 'route', 'frequency', 'name_mismatch'];

  let html = '<table class="heatmap"><thead><tr><th>科室</th>';
  for (const type of errorTypes) {
    html += '<th>' + type + '</th>';
  }
  html += '<th>错误数</th><th>合计</th><th>异常率</th></tr></thead><tbody>';

  for (const dept of departments) {
    const deptRecords = results.filter(r => r.department === dept);
    const deptErrors = deptRecords.filter(r => r.errors.length > 0).length;
    const deptTotal = deptRecords.length;
    const deptRate = deptTotal > 0 ? deptErrors / deptTotal : 0;

    html += '<tr><td class="dept">' + dept + '</td>';

    for (const type of errorTypes) {
      const count = results.filter(r => r.department === dept && r.errors.some(e => e.type === type)).length;
      const cellClass = count === 0 ? 'cell-empty' : count > 2 ? 'cell-error' : 'cell-warning';
      html += '<td class="' + cellClass + '" onclick="showDetail(\'' + dept + '\')">' + count + '</td>';
    }

    html += '<td class="cell-error">' + deptErrors + '</td>';
    html += '<td>' + deptTotal + '</td>';
    html += '<td class="' + (deptRate > 0.1 ? 'cell-error' : deptRate > 0.05 ? 'cell-warning' : 'cell-normal') + '">' + (deptRate * 100).toFixed(1) + '%</td>';
    html += '</tr>';
  }

  html += '</tbody></table>';
  return html;
}

function generateErrorTable(results: ValidationResult[]): string {
  const errorRecords = results.filter(r => r.errors.length > 0);

  if (errorRecords.length === 0) {
    return '<p style="padding:20px; text-align:center; color:#666;">无异常记录</p>';
  }

  let html = '<table class="error-table"><thead><tr><th>医嘱号</th><th>患者ID</th><th>科室</th><th>药品名称</th><th>错误类型</th><th>期望值</th><th>实际值</th><th>严重度</th></tr></thead><tbody>';

  for (const r of errorRecords) {
    for (const e of r.errors) {
      html += '<tr>';
      html += '<td>' + r.order_no + '</td>';
      html += '<td>' + r.patient_id + '</td>';
      html += '<td>' + r.department + '</td>';
      html += '<td>' + r.drug_name + '</td>';
      html += '<td><span class="badge badge-' + e.severity + '">' + e.type + '</span></td>';
      html += '<td>' + e.expected + '</td>';
      html += '<td>' + e.actual + '</td>';
      html += '<td><span class="badge badge-' + e.severity + '">' + e.severity + '</span></td>';
      html += '</tr>';
    }
  }

  html += '</tbody></table>';
  return html;
}

export function generateSummaryPanel(summary: SummaryStats): string {
  return `<div class="summary-panel">
    <div class="summary-card"><div class="label">总记录数</div><div class="value">${summary.total}</div></div>
    <div class="summary-card"><div class="label">异常数</div><div class="value error">${summary.error_count}</div></div>
    <div class="summary-card"><div class="label">异常率</div><div class="value">${(summary.error_rate * 100).toFixed(1)}%</div></div>
  </div>`;
}