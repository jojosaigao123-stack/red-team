#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
主机扫描 API 端点
独立文件，避免被main.py的问题影响
"""

from typing import Dict, Any, List, Optional
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from pydantic import BaseModel

from host_scanner import (
    get_orchestrator,
    ScanConfig as HostScanConfig,
    ScanMode
)
from host_scanner.cve_exploit_engine import get_exploit_engine
from host_scanner.history_manager import get_history_manager

# 主机扫描WebSocket连接
host_scan_connections: Dict[str, List[WebSocket]] = {}


class HostScanRequest(BaseModel):
    target: str
    config: Dict[str, Any]


class ExploitRequest(BaseModel):
    """Exploit执行请求"""
    cve_id: str
    exploit_index: int
    target: str
    lhost: Optional[str] = None
    lport: Optional[int] = None
    timeout: int = 30


def register_host_scan_routes(app: FastAPI):
    """注册主机扫描路由到FastAPI应用"""
    
    print("[DEBUG] 开始注册主机扫描API端点...")
    
    @app.post("/api/host-scan/start")
    async def start_host_scan(request: HostScanRequest):
        """启动主机扫描"""
        try:
            # 构建扫描配置
            scan_mode_map = {
                'quick': ScanMode.QUICK,
                'standard': ScanMode.STANDARD,
                'full': ScanMode.FULL,
                'stealth': ScanMode.STEALTH,
                'htb': ScanMode.HTB
            }
            
            scan_mode = scan_mode_map.get(request.config.get('scan_mode', 'htb'), ScanMode.HTB)
            
            config = HostScanConfig(
                scan_mode=scan_mode,
                enable_service_detection=request.config.get('enable_service_detection', True),
                enable_os_detection=request.config.get('enable_os_detection', True),
                enable_cve_scan=request.config.get('enable_cve_scan', False),
                enable_web_scan=request.config.get('enable_web_scan', False),
                enable_subdomain_enum=request.config.get('enable_subdomain_enum', False),
                enable_directory_brute=request.config.get('enable_directory_brute', False),
                enable_credential_test=request.config.get('enable_credential_test', False),
                enable_exploit=request.config.get('enable_exploit', False)
            )
            
            # 获取编排器并启动扫描
            orchestrator = get_orchestrator()
            scan_id = await orchestrator.scan_host(request.target, config)
            
            # 注册事件回调
            async def event_callback(event):
                await broadcast_host_scan_event(scan_id, {
                    'type': event.type,
                    'data': event.data,
                    'timestamp': event.timestamp.isoformat()
                })
            
            orchestrator.register_event_callback(scan_id, event_callback)
            
            return {
                'success': True,
                'scan_id': scan_id,
                'message': '扫描已启动'
            }
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/host-scan/{scan_id}/status")
    async def get_host_scan_status(scan_id: str):
        """获取扫描状态"""
        try:
            orchestrator = get_orchestrator()
            progress = await orchestrator.get_scan_progress(scan_id)
            
            if not progress:
                raise HTTPException(status_code=404, detail="扫描不存在")
            
            return {
                'scan_id': progress.scan_id,
                'phase': progress.phase.value,
                'progress': progress.progress,
                'current_task': progress.current_task,
                'ports_scanned': progress.ports_scanned,
                'services_detected': progress.services_detected,
                'vulnerabilities_found': progress.vulnerabilities_found,
                'estimated_time_remaining': progress.estimated_time_remaining
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.post("/api/host-scan/{scan_id}/stop")
    async def stop_host_scan(scan_id: str):
        """停止扫描"""
        try:
            orchestrator = get_orchestrator()
            success = await orchestrator.stop_scan(scan_id)
            
            if not success:
                raise HTTPException(status_code=404, detail="扫描不存在或已完成")
            
            return {
                'success': True,
                'message': '扫描已停止'
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.get("/api/host-scan/{scan_id}/results")
    async def get_host_scan_results(scan_id: str):
        """获取扫描结果"""
        try:
            orchestrator = get_orchestrator()
            result = await orchestrator.get_scan_result(scan_id)
            
            if not result:
                raise HTTPException(status_code=404, detail="扫描不存在")
            
            # 转换为JSON可序列化的格式
            return {
                'scan_id': result.scan_id,
                'target': result.target,
                'status': result.status.value,
                'host_status': result.host_status,
                'start_time': result.start_time.isoformat() if result.start_time else None,
                'end_time': result.end_time.isoformat() if result.end_time else None,
                'duration': result.duration,
                'open_ports': [
                    {
                        'port': p.port,
                        'protocol': p.protocol,
                        'state': p.state,
                        'service': p.service
                    }
                    for p in result.open_ports
                ],
                'services': [
                    {
                        'port': s.port,
                        'service_name': s.service_name,
                        'version': s.version,
                        'banner': s.banner,
                        'ssl_enabled': s.ssl_enabled,
                        'ssl_version': s.ssl_version,
                        'cpe': s.cpe
                    }
                    for s in result.services
                ],
                'vulnerabilities': [
                    {
                        'cve_id': cve.cve_id,
                        'severity': cve.severity,
                        'description': cve.description,
                        'cvss_score': cve.cvss_score,
                        'affected_versions': cve.affected_versions,
                        'exploits_available': cve.exploits_available,
                        'exploit_links': cve.exploit_links or []
                    }
                    for cve in result.cves
                ],
                'os_info': {
                    'os_family': result.os_info.os_family,
                    'os_name': result.os_info.os_name,
                    'os_version': result.os_info.os_version,
                    'confidence': result.os_info.confidence,
                    'ttl': result.os_info.ttl
                } if result.os_info else None,
                'total_ports_scanned': result.total_ports_scanned,
                'total_vulnerabilities': result.total_vulnerabilities,
                'critical_vulnerabilities': result.critical_vulnerabilities,
                'high_vulnerabilities': result.high_vulnerabilities,
                'medium_vulnerabilities': result.medium_vulnerabilities,
                'low_vulnerabilities': result.low_vulnerabilities,
                'risk_score': result.risk_score,
                'errors': result.errors,
                'warnings': result.warnings
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @app.websocket("/ws/host-scan/{scan_id}")
    async def host_scan_websocket(websocket: WebSocket, scan_id: str):
        """主机扫描WebSocket连接"""
        await websocket.accept()
        
        if scan_id not in host_scan_connections:
            host_scan_connections[scan_id] = []
        host_scan_connections[scan_id].append(websocket)
        
        try:
            await websocket.send_json({
                'type': 'connected',
                'data': {'scan_id': scan_id}
            })
            
            while True:
                try:
                    data = await websocket.receive_text()
                except WebSocketDisconnect:
                    break
                    
        except Exception as e:
            print(f"WebSocket error: {e}")
        finally:
            if scan_id in host_scan_connections:
                host_scan_connections[scan_id].remove(websocket)
                if not host_scan_connections[scan_id]:
                    del host_scan_connections[scan_id]

    async def broadcast_host_scan_event(scan_id: str, event: Dict[str, Any]):
        """广播主机扫描事件"""
        if scan_id not in host_scan_connections:
            return
        
        disconnected = []
        for websocket in host_scan_connections[scan_id]:
            try:
                await websocket.send_json(event)
            except Exception:
                disconnected.append(websocket)
        
        for websocket in disconnected:
            host_scan_connections[scan_id].remove(websocket)

    print("[SUCCESS] 主机扫描API端点已注册")


# CVE Exploit API端点
def register_cve_exploit_routes(app: FastAPI):
    """注册CVE利用API端点"""
    
    print("[DEBUG] 注册CVE利用API端点...")
    
    @app.get("/api/cve/{cve_id}/exploits")
    async def get_cve_exploits(cve_id: str):
        """获取CVE的可用exploits"""
        try:
            engine = get_exploit_engine()
            exploits = engine.get_exploits_for_cve(cve_id)
            
            return {
                'cve_id': cve_id,
                'has_exploits': len(exploits) > 0,
                'exploits': [
                    {
                        'index': i,
                        'name': exp.name,
                        'description': exp.description,
                        'payload_type': exp.payload_type,
                        'requires_lhost': exp.requires_lhost,
                        'requires_lport': exp.requires_lport
                    }
                    for i, exp in enumerate(exploits)
                ]
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/api/cve/exploit")
    async def execute_cve_exploit(request: ExploitRequest):
        """执行CVE exploit"""
        try:
            engine = get_exploit_engine()
            
            # 如果没有提供lhost，自动获取
            lhost = request.lhost
            if not lhost:
                lhost = engine.get_local_ip()
            
            # 如果没有提供lport，使用默认值
            lport = request.lport or 4444
            
            result = await engine.execute_exploit(
                cve_id=request.cve_id,
                exploit_index=request.exploit_index,
                target=request.target,
                lhost=lhost,
                lport=lport,
                timeout=request.timeout
            )
            
            return result
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/cve/{cve_id}/exploit/{exploit_index}/command")
    async def get_exploit_command(
        cve_id: str, 
        exploit_index: int,
        target: str,
        lhost: Optional[str] = None,
        lport: Optional[int] = None
    ):
        """获取exploit命令（用于手动执行）"""
        try:
            engine = get_exploit_engine()
            
            command = engine.generate_exploit_command(
                cve_id=cve_id,
                exploit_index=exploit_index,
                target=target,
                lhost=lhost,
                lport=lport
            )
            
            if not command:
                raise HTTPException(status_code=404, detail="Exploit not found")
            
            return {
                'cve_id': cve_id,
                'exploit_index': exploit_index,
                'command': command,
                'lhost': lhost or engine.get_local_ip(),
                'lport': lport or 4444
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    print("[SUCCESS] CVE利用API端点已注册")


# 扫描历史API端点
def register_scan_history_routes(app: FastAPI):
    """注册扫描历史API端点"""
    
    print("[DEBUG] 注册扫描历史API端点...")
    
    @app.get("/api/host-scan/history")
    async def get_scan_history(limit: int = 20):
        """获取扫描历史列表"""
        try:
            history_manager = get_history_manager()
            history = history_manager.get_recent_scans(limit)
            return {
                'success': True,
                'history': history
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/host-scan/history/{scan_id}")
    async def get_scan_history_detail(scan_id: str):
        """获取历史扫描详情"""
        try:
            history_manager = get_history_manager()
            scan_data = history_manager.get_scan(scan_id)
            
            if not scan_data:
                raise HTTPException(status_code=404, detail="扫描记录不存在")
            
            return scan_data
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.delete("/api/host-scan/history/{scan_id}")
    async def delete_scan_history(scan_id: str):
        """删除历史扫描记录"""
        try:
            history_manager = get_history_manager()
            success = history_manager.delete_scan(scan_id)
            
            if not success:
                raise HTTPException(status_code=404, detail="扫描记录不存在")
            
            return {
                'success': True,
                'message': '扫描记录已删除'
            }
            
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/host-scan/history/search")
    async def search_scan_history(target: Optional[str] = None, status: Optional[str] = None):
        """搜索扫描历史"""
        try:
            history_manager = get_history_manager()
            results = history_manager.search_scans(target=target, status=status)
            return {
                'success': True,
                'results': results
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/api/host-scan/debug/active")
    async def debug_active_scans():
        """调试：查看活动扫描"""
        try:
            orchestrator = get_orchestrator()
            active_scans = {}
            
            for scan_id, scan_result in orchestrator.active_scans.items():
                active_scans[scan_id] = {
                    'target': scan_result.target,
                    'status': scan_result.status.value,
                    'start_time': scan_result.start_time.isoformat() if scan_result.start_time else None,
                    'end_time': scan_result.end_time.isoformat() if scan_result.end_time else None,
                    'open_ports': len(scan_result.open_ports),
                    'services': len(scan_result.services),
                    'cves': len(scan_result.cves),
                    'errors': scan_result.errors,
                    'warnings': scan_result.warnings
                }
            
            return {
                'success': True,
                'active_scans': active_scans,
                'total': len(active_scans)
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))
    
    print("[SUCCESS] 扫描历史API端点已注册")


# 测试函数
if __name__ == "__main__":
    print("测试host_scan_api模块...")
    from fastapi import FastAPI
    app = FastAPI()
    register_host_scan_routes(app)
    
    routes = [r.path for r in app.routes if hasattr(r, 'path')]
    print(f"注册了 {len(routes)} 个路由")
    for route in routes:
        if 'host-scan' in route:
            print(f"  [OK] {route}")
