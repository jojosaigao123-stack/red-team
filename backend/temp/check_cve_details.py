#!/usr/bin/env python3
"""查看CVE漏洞详情"""

import sqlite3

conn = sqlite3.connect('scanner.db')
cursor = conn.cursor()

# 查询CVE漏洞
cursor.execute('''
    SELECT id, type, severity, location, description, payload
    FROM vulnerabilities 
    WHERE scan_id = 31 AND type = 'cve' 
    ORDER BY severity DESC
    LIMIT 15
''')

rows = cursor.fetchall()

print('\n' + '='*100)
print(f'扫描 #31 的CVE漏洞详情（前15个）')
print('='*100)

for r in rows:
    # 从描述中提取CVE ID
    desc = r[4]
    cve_id = 'Unknown'
    if 'CVE-' in desc:
        import re
        match = re.search(r'CVE-\d{4}-\d+', desc)
        if match:
            cve_id = match.group(0)
    
    print(f'''
ID: {r[0]}
类型: {r[1]}
严重性: {r[2]}
位置: {r[3][:80]}{'...' if len(r[3]) > 80 else ''}
描述: {r[4]}
Payload: {r[5]}
CVE ID: {cve_id}
{'='*100}
''')

# 统计CVE类型（从描述中提取）
cursor.execute('''
    SELECT description, COUNT(*) as count
    FROM vulnerabilities 
    WHERE scan_id = 31 AND type = 'cve'
    GROUP BY description
    ORDER BY count DESC
''')

cve_stats = cursor.fetchall()

print('\nCVE统计:')
print('='*100)
import re
for desc, count in cve_stats[:10]:
    cve_id = 'Unknown'
    if 'CVE-' in desc:
        match = re.search(r'CVE-\d{4}-\d+', desc)
        if match:
            cve_id = match.group(0)
    print(f'{cve_id}: {count} 个 - {desc[:60]}...')

conn.close()
