#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('backend/scanner.db')
cursor = conn.cursor()

# 查看scans表结构
cursor.execute("PRAGMA table_info(scans)")
print("scans表结构:")
for row in cursor.fetchall():
    print(f"  {row}")

# 查看scan_logs表结构
cursor.execute("PRAGMA table_info(scan_logs)")
print("\nscan_logs表结构:")
for row in cursor.fetchall():
    print(f"  {row}")

# 查看最近的扫描
cursor.execute("SELECT * FROM scans ORDER BY id DESC LIMIT 1")
print("\n最近的扫描:")
print(cursor.fetchone())

# 查看最近的日志
cursor.execute("SELECT * FROM scan_logs WHERE scan_id = (SELECT MAX(id) FROM scans) LIMIT 10")
print("\n最近扫描的日志:")
for row in cursor.fetchall():
    print(row)

conn.close()
