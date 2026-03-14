"""
Callback Server - 回调服务器
用于验证SSRF、XXE、反序列化等漏洞
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, Optional
from dataclasses import dataclass, field
from aiohttp import web
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@dataclass
class CallbackRecord:
    """回调记录"""
    callback_id: str
    cve_id: str
    target_url: str
    timestamp: datetime
    received: bool = False
    data: Optional[Dict] = None
    request_headers: Dict = field(default_factory=dict)
    request_body: str = ""


class CallbackServer:
    """回调服务器 - 接收SSRF/XXE/反序列化回调"""
    
    def __init__(self, host: str = '0.0.0.0', port: int = 8888):
        self.host = host
        self.port = port
        self.callbacks: Dict[str, CallbackRecord] = {}
        self.app = web.Application()
        self.runner = None
        
        # 设置路由
        self.app.router.add_get('/{callback_id}', self.handle_callback)
        self.app.router.add_post('/{callback_id}', self.handle_callback)
        self.app.router.add_get('/health', self.health_check)
    
    async def handle_callback(self, request: web.Request) -> web.Response:
        """处理回调请求"""
        callback_id = request.match_info.get('callback_id', '')
        
        logger.info(f"[Callback] Received: {callback_id}")
        
        # 记录回调
        if callback_id in self.callbacks:
            record = self.callbacks[callback_id]
            record.received = True
            record.timestamp = datetime.now()
            record.request_headers = dict(request.headers)
            record.request_body = await request.text()
            
            logger.info(f"[Callback] Matched: {record.cve_id} for {record.target_url}")
        else:
            # 未知回调，也记录
            logger.warning(f"[Callback] Unknown callback_id: {callback_id}")
        
        return web.Response(text='OK', status=200)
    
    async def health_check(self, request: web.Request) -> web.Response:
        """健康检查"""
        return web.json_response({
            'status': 'running',
            'callbacks_count': len(self.callbacks),
            'active_callbacks': sum(1 for c in self.callbacks.values() if not c.received)
        })
    
    def generate_unique_url(self, cve_id: str, target: str) -> tuple[str, str]:
        """
        生成唯一的回调URL
        
        Returns:
            (callback_id, callback_url)
        """
        callback_id = str(uuid.uuid4())
        callback_url = f"http://{self.host}:{self.port}/{callback_id}"
        
        # 创建回调记录
        record = CallbackRecord(
            callback_id=callback_id,
            cve_id=cve_id,
            target_url=target,
            timestamp=datetime.now()
        )
        self.callbacks[callback_id] = record
        
        logger.info(f"[Callback] Generated: {callback_url} for {cve_id}")
        
        return callback_id, callback_url
    
    def check_callback(self, callback_id: str, timeout: int = 10) -> bool:
        """
        检查是否收到回调
        
        Args:
            callback_id: 回调ID
            timeout: 超时时间（秒）
        
        Returns:
            是否收到回调
        """
        if callback_id not in self.callbacks:
            return False
        
        record = self.callbacks[callback_id]
        
        # 等待回调
        start_time = datetime.now()
        while (datetime.now() - start_time).seconds < timeout:
            if record.received:
                logger.info(f"[Callback] Verified: {callback_id}")
                return True
            asyncio.sleep(0.5)
        
        logger.warning(f"[Callback] Timeout: {callback_id}")
        return False
    
    def get_callback_data(self, callback_id: str) -> Optional[Dict]:
        """获取回调数据"""
        if callback_id not in self.callbacks:
            return None
        
        record = self.callbacks[callback_id]
        if not record.received:
            return None
        
        return {
            'callback_id': record.callback_id,
            'cve_id': record.cve_id,
            'target_url': record.target_url,
            'timestamp': record.timestamp.isoformat(),
            'headers': record.request_headers,
            'body': record.request_body
        }
    
    async def start(self):
        """启动回调服务器"""
        self.runner = web.AppRunner(self.app)
        await self.runner.setup()
        site = web.TCPSite(self.runner, self.host, self.port)
        await site.start()
        
        logger.info(f"[Callback Server] Started on http://{self.host}:{self.port}")
    
    async def stop(self):
        """停止回调服务器"""
        if self.runner:
            await self.runner.cleanup()
            logger.info("[Callback Server] Stopped")


# 全局实例
_callback_server = None


async def get_callback_server(host: str = '0.0.0.0', port: int = 8888) -> CallbackServer:
    """获取全局回调服务器实例"""
    global _callback_server
    
    if _callback_server is None:
        _callback_server = CallbackServer(host, port)
        await _callback_server.start()
    
    return _callback_server


# 测试代码
if __name__ == '__main__':
    async def test():
        # 启动服务器
        server = CallbackServer('127.0.0.1', 8888)
        await server.start()
        
        # 生成回调URL
        callback_id, callback_url = server.generate_unique_url('CVE-2021-44228', 'http://target.com')
        print(f"Callback URL: {callback_url}")
        print(f"Callback ID: {callback_id}")
        
        # 模拟等待回调
        print("Waiting for callback...")
        print("Test: curl " + callback_url)
        
        # 保持运行
        try:
            await asyncio.Event().wait()
        except KeyboardInterrupt:
            await server.stop()
    
    asyncio.run(test())
