# -*- coding: utf-8 -*-
"""查看数据库中的API key"""

import sqlite3
import os

db_path = 'scanner.db'

if not os.path.exists(db_path):
    print(f"❌ 数据库文件不存在: {db_path}")
    exit(1)

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 查看所有表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    
    print("=" * 60)
    print("数据库表:")
    print("=" * 60)
    for table in tables:
        print(f"- {table[0]}")
    
    # 查找可能包含API key的表
    for table in tables:
        table_name = table[0]
        print(f"\n{'=' * 60}")
        print(f"表: {table_name}")
        print("=" * 60)
        
        try:
            # 获取表结构
            cursor.execute(f"PRAGMA table_info({table_name})")
            columns = cursor.fetchall()
            
            print("列:")
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
            
            # 查询数据
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
            rows = cursor.fetchall()
            
            if rows:
                print(f"\n数据 (前5条):")
                for row in rows:
                    print(f"  {row}")
            else:
                print("\n数据: (空)")
                
        except Exception as e:
            print(f"  错误: {e}")
    
    conn.close()
    
except Exception as e:
    print(f"❌ 数据库错误: {e}")
