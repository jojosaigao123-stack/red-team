# 🔥 端口一键攻击功能

## 快速开始

```bash
# 1. 启动服务器
cd backend
python main.py

# 2. 打开浏览器
# http://localhost:8000

# 3. 扫描 → 攻击 → 获取结果
```

## 支持的协议

| 端口 | 协议 | 状态 |
|------|------|------|
| 23 | Telnet | ✅ |
| 21 | FTP | ✅ |
| 22 | SSH | ✅ |
| 3306 | MySQL | ✅ |
| 5432 | PostgreSQL | ✅ |
| 1433 | MSSQL | ✅ |

## 可选依赖

```bash
pip install paramiko pymysql psycopg2-binary pymssql
```

## 文档

- 📖 [快速上手](backend/一键攻击功能使用说明.md)
- 📚 [完整文档](backend/PORT_ATTACK_COMPLETE.md)
- 📋 [使用指南](backend/PORT_ATTACK_USAGE_GUIDE.md)
- ✅ [完成报告](backend/TASK_COMPLETE_SUMMARY.md)

## 功能特点

- ✅ 6种协议全部支持
- ✅ 一键完成攻击
- ✅ 自动获取IP
- ✅ 详细结果显示
- ✅ 友好错误提示

## 使用示例

### HTB Meow靶机
```
输入IP: 10.129.98.105
模式: HTB模式
结果: 获取FLAG
```

### FTP服务器
```
扫描 → 发现端口21 → 一键攻击 → 查看文件列表
```

### 数据库服务器
```
扫描 → 发现端口3306 → 一键攻击 → 查看数据库
```

## ⚠️ 重要提示

**仅用于授权的渗透测试！**

---

**享受一键攻击的便利！** 🚀
