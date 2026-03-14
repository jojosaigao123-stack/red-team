# -*- coding: utf-8 -*-
"""
Report Generator - 报告生成器
"""

import logging
from typing import Dict
from datetime import datetime

from .models import ScanResult

logger = logging.getLogger(__name__)


class ReportGenerator:
    """报告生成器"""
    
    async def generate_report(self, scan_result: ScanResult, format: str = 'html') -> str:
        """生成报告"""
        logger.info(f"Generating {format} report for scan {scan_result.scan_id}")
        
        if format == 'html':
            return self._generate_html(scan_result)
        elif format == 'markdown':
            return self._generate_markdown(scan_result)
        elif format == 'json':
            return self._generate_json(scan_result)
        else:
            return self._generate_text(scan_result)
    
    def _generate_html(self, result: ScanResult) -> str:
        """生成HTML报告"""
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>扫描报告 - {result.target}</title>
    <style>
        body {{ font-family: Arial; margin: 20px; }}
        h1 {{ color: #333; }}
        .section {{ margin: 20px 0; }}
        .critical {{ color: red; }}
        .high {{ color: orange; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
    </style>
</head>
<body>
    <h1>HTB主机扫描报告</h1>
    <div class="section">
        <h2>扫描信息</h2>
        <p>目标: {result.target}</p>
        <p>状态: {result.host_status}</p>
        <p>扫描时长: {result.duration:.2f}秒</p>
        <p>风险评分: {result.risk_score:.1f}/100</p>
    </div>
    <div class="section">
        <h2>开放端口 ({len(result.open_ports)})</h2>
        <table>
            <tr><th>端口</th><th>协议</th><th>服务</th></tr>
            {''.join(f'<tr><td>{p.port}</td><td>{p.protocol}</td><td>{p.service or "unknown"}</td></tr>' for p in result.open_ports)}
        </table>
    </div>
    <div class="section">
        <h2>漏洞统计</h2>
        <p class="critical">严重: {result.critical_vulnerabilities}</p>
        <p class="high">高危: {result.high_vulnerabilities}</p>
        <p>中危: {result.medium_vulnerabilities}</p>
        <p>低危: {result.low_vulnerabilities}</p>
    </div>
</body>
</html>
"""
        return html
    
    def _generate_markdown(self, result: ScanResult) -> str:
        """生成Markdown报告"""
        md = f"""# HTB主机扫描报告

## 扫描信息
- 目标: {result.target}
- 状态: {result.host_status}
- 扫描时长: {result.duration:.2f}秒
- 风险评分: {result.risk_score:.1f}/100

## 开放端口 ({len(result.open_ports)})
| 端口 | 协议 | 服务 |
|------|------|------|
{''.join(f'| {p.port} | {p.protocol} | {p.service or "unknown"} |\n' for p in result.open_ports)}

## 漏洞统计
- 🔴 严重: {result.critical_vulnerabilities}
- 🟠 高危: {result.high_vulnerabilities}
- 🟡 中危: {result.medium_vulnerabilities}
- 🟢 低危: {result.low_vulnerabilities}
"""
        return md
    
    def _generate_json(self, result: ScanResult) -> str:
        """生成JSON报告"""
        import json
        return json.dumps({
            'target': result.target,
            'status': result.host_status,
            'duration': result.duration,
            'risk_score': result.risk_score,
            'open_ports': len(result.open_ports),
            'vulnerabilities': {
                'critical': result.critical_vulnerabilities,
                'high': result.high_vulnerabilities,
                'medium': result.medium_vulnerabilities,
                'low': result.low_vulnerabilities
            }
        }, indent=2)
    
    def _generate_text(self, result: ScanResult) -> str:
        """生成文本报告"""
        return f"""
HTB主机扫描报告
{'='*60}
目标: {result.target}
状态: {result.host_status}
扫描时长: {result.duration:.2f}秒
风险评分: {result.risk_score:.1f}/100

开放端口: {len(result.open_ports)}
漏洞: 严重{result.critical_vulnerabilities} 高危{result.high_vulnerabilities} 中危{result.medium_vulnerabilities} 低危{result.low_vulnerabilities}
"""


_report_generator = None

def get_report_generator():
    global _report_generator
    if _report_generator is None:
        _report_generator = ReportGenerator()
    return _report_generator
