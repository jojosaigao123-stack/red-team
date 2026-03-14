"""
安全过滤器
确保只执行安全的命令，防止滥用
"""

import re
import time
from typing import Dict, List, Optional
from collections import defaultdict
from datetime import datetime, timedelta


# 安全命令白名单
SAFE_COMMANDS = {
    # Linux/Unix命令
    'whoami', 'pwd', 'hostname', 'id', 'uname',
    'echo', 'cat /etc/hostname', 'cat /etc/issue',
    'uname -a', 'date', 'uptime',
    
    # SQL查询
    'SELECT @@version', 'SELECT version()', 'SELECT sqlite_version()',
    'SELECT 1+1', 'SELECT database()', 'SELECT user()',
    'SELECT current_user', 'SELECT current_database()',
    
    # 文件读取（安全文件）
    'cat /etc/hostname', 'cat /etc/issue',
    'type C:\\Windows\\win.ini',
}

# 危险命令黑名单（关键词）
DANGEROUS_KEYWORDS = {
    # 文件操作
    'rm', 'del', 'delete', 'rmdir', 'rd',
    'dd', 'mkfs', 'format', 'fdisk',
    
    # 系统操作
    'shutdown', 'reboot', 'halt', 'poweroff',
    'kill', 'killall', 'pkill',
    
    # 网络操作
    'wget', 'curl', 'nc', 'netcat', 'telnet',
    
    # 数据库危险操作
    'DROP', 'DELETE', 'UPDATE', 'INSERT', 'TRUNCATE',
    'ALTER', 'CREATE', 'GRANT', 'REVOKE',
    
    # 其他危险操作
    'chmod', 'chown', 'passwd', 'useradd', 'userdel',
    'iptables', 'firewall', 'selinux',
}

# 速率限制配置
RATE_LIMIT_WINDOW = 60  # 时间窗口（秒）
RATE_LIMIT_MAX_REQUESTS = 10  # 最大请求数


class SecurityFilter:
    """安全过滤器"""
    
    def __init__(self):
        # 速率限制追踪 {user_id: [(timestamp, count)]}
        self.rate_limit_tracker: Dict[str, List[float]] = defaultdict(list)
        
        # 审计日志
        self.audit_logs: List[Dict] = []
    
    def validate_command(self, command: str) -> tuple[bool, Optional[str]]:
        """
        验证命令是否安全
        
        Returns:
            (is_safe, error_message)
        """
        command_lower = command.lower().strip()
        
        # 1. 检查是否在白名单中
        if command_lower in {c.lower() for c in SAFE_COMMANDS}:
            return True, None
        
        # 2. 检查是否包含危险关键词
        for keyword in DANGEROUS_KEYWORDS:
            if keyword.lower() in command_lower:
                return False, f"命令包含危险关键词: {keyword}"
        
        # 3. 检查特殊字符（防止命令注入）
        dangerous_chars = [';', '|', '&', '`', '$', '(', ')', '<', '>']
        for char in dangerous_chars:
            if char in command:
                return False, f"命令包含危险字符: {char}"
        
        # 4. 检查是否是简单的echo命令
        if command_lower.startswith('echo '):
            return True, None
        
        # 5. 检查是否是简单的cat命令（只读取安全文件）
        if command_lower.startswith('cat '):
            file_path = command[4:].strip()
            safe_paths = ['/etc/hostname', '/etc/issue', '/proc/version']
            if file_path in safe_paths:
                return True, None
            return False, f"不允许读取文件: {file_path}"
        
        # 6. 检查是否是SQL查询（只允许SELECT）
        if command_lower.startswith('select '):
            # 检查是否包含危险SQL关键词
            sql_dangerous = ['drop', 'delete', 'update', 'insert', 'alter', 'create']
            for keyword in sql_dangerous:
                if keyword in command_lower:
                    return False, f"SQL查询包含危险关键词: {keyword}"
            return True, None
        
        # 默认拒绝
        return False, f"命令不在白名单中: {command}"
    
    def check_rate_limit(self, user_id: str) -> tuple[bool, Optional[str]]:
        """
        检查速率限制
        
        Returns:
            (is_allowed, error_message)
        """
        now = time.time()
        
        # 清理过期的记录
        self.rate_limit_tracker[user_id] = [
            ts for ts in self.rate_limit_tracker[user_id]
            if now - ts < RATE_LIMIT_WINDOW
        ]
        
        # 检查是否超过限制
        if len(self.rate_limit_tracker[user_id]) >= RATE_LIMIT_MAX_REQUESTS:
            return False, f"速率限制：每{RATE_LIMIT_WINDOW}秒最多{RATE_LIMIT_MAX_REQUESTS}次请求"
        
        # 记录本次请求
        self.rate_limit_tracker[user_id].append(now)
        
        return True, None
    
    def log_audit(self, user_id: str, target_url: str, cve_id: str, 
                   command: str, result: str, success: bool):
        """记录审计日志"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'user_id': user_id,
            'target_url': target_url,
            'cve_id': cve_id,
            'command': command,
            'result': result,
            'success': success
        }
        self.audit_logs.append(log_entry)
        
        # 打印到控制台（生产环境应写入文件或数据库）
        print(f"[AUDIT] {log_entry}")
    
    def get_audit_logs(self, user_id: Optional[str] = None, 
                       limit: int = 100) -> List[Dict]:
        """获取审计日志"""
        logs = self.audit_logs
        
        if user_id:
            logs = [log for log in logs if log['user_id'] == user_id]
        
        return logs[-limit:]
    
    def validate_target_url(self, url: str) -> tuple[bool, Optional[str]]:
        """
        验证目标URL是否合法
        
        Returns:
            (is_valid, error_message)
        """
        # 检查URL格式
        if not url.startswith(('http://', 'https://')):
            return False, "URL必须以http://或https://开头"
        
        # 检查是否是本地地址（可选，根据需求调整）
        local_patterns = [
            r'localhost',
            r'127\.0\.0\.1',
            r'0\.0\.0\.0',
            r'::1',
        ]
        
        for pattern in local_patterns:
            if re.search(pattern, url, re.I):
                # 允许本地测试，但记录警告
                print(f"[WARNING] 目标是本地地址: {url}")
                break
        
        return True, None
    
    def sanitize_output(self, output: str, max_length: int = 10000) -> str:
        """清理输出内容"""
        # 限制长度
        if len(output) > max_length:
            output = output[:max_length] + "\n... (输出过长，已截断)"
        
        # 移除敏感信息（如密码、密钥等）
        # 这里可以添加更多的清理规则
        
        return output


# 全局安全过滤器实例
security_filter = SecurityFilter()


def validate_command(command: str) -> tuple[bool, Optional[str]]:
    """验证命令（便捷函数）"""
    return security_filter.validate_command(command)


def check_rate_limit(user_id: str) -> tuple[bool, Optional[str]]:
    """检查速率限制（便捷函数）"""
    return security_filter.check_rate_limit(user_id)


def log_audit(user_id: str, target_url: str, cve_id: str, 
              command: str, result: str, success: bool):
    """记录审计日志（便捷函数）"""
    security_filter.log_audit(user_id, target_url, cve_id, command, result, success)
