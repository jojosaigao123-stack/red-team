"""
FastAPI backend for Web Vulnerability Scanner
"""

import asyncio
import json
import subprocess
import sys
from datetime import datetime
from typing import Optional, List, Dict, Any
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import database as db
from scanner import VulnerabilityScanner, ScanEvent

# 导入主机扫描模块
print("✅ [STARTUP] 开始导入host_scanner模块...")
from host_scanner import (
    get_orchestrator,
    ScanConfig as HostScanConfig,
    ScanMode
)
print("✅ [STARTUP] host_scanner模块导入成功")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await db.init_db()
    print("Database initialized")
    yield
    # Shutdown (if needed)
    pass


app = FastAPI(title="Web Vulnerability Scanner API", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册主机扫描API
try:
    print("✅ [STARTUP] 注册主机扫描API...")
    from host_scan_api import register_host_scan_routes, register_cve_exploit_routes, register_scan_history_routes
    register_host_scan_routes(app)
    register_cve_exploit_routes(app)
    register_scan_history_routes(app)
    print("✅ [STARTUP] 主机扫描API注册成功")
    print("✅ [STARTUP] CVE利用API注册成功")
    print("✅ [STARTUP] 扫描历史API注册成功")
except ImportError as e:
    print(f"⚠️  [STARTUP] 主机扫描API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] 主机扫描API注册失败: {e}")
    import traceback
    traceback.print_exc()

# 注册Telnet漏洞利用API
try:
    print("✅ [STARTUP] 注册Telnet漏洞利用API...")
    from telnet_api import register_telnet_routes
    register_telnet_routes(app)
except ImportError as e:
    print(f"⚠️  [STARTUP] Telnet API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] Telnet API注册失败: {e}")
    import traceback
    traceback.print_exc()

# 注册FTP漏洞利用API
try:
    print("✅ [STARTUP] 注册FTP漏洞利用API...")
    from ftp_api import register_ftp_routes
    register_ftp_routes(app)
except ImportError as e:
    print(f"⚠️  [STARTUP] FTP API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] FTP API注册失败: {e}")

# 注册SSH漏洞利用API
try:
    print("✅ [STARTUP] 注册SSH漏洞利用API...")
    from ssh_api import register_ssh_routes
    register_ssh_routes(app)
except ImportError as e:
    print(f"⚠️  [STARTUP] SSH API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] SSH API注册失败: {e}")

# 注册数据库漏洞利用API
try:
    print("✅ [STARTUP] 注册数据库漏洞利用API...")
    from database_api import register_database_routes
    register_database_routes(app)
except ImportError as e:
    print(f"⚠️  [STARTUP] 数据库API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] 数据库API注册失败: {e}")

# 注册Windows服务攻击API (RDP, MSRPC, NetBIOS, WinRM)
try:
    print("✅ [STARTUP] 注册Windows服务攻击API...")
    from windows_services_api import router as windows_router
    app.include_router(windows_router)
    print("✅ [STARTUP] Windows服务API注册成功 (RDP, MSRPC, NetBIOS, WinRM)")
except ImportError as e:
    print(f"⚠️  [STARTUP] Windows服务API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] Windows服务API注册失败: {e}")
    import traceback
    traceback.print_exc()

# 注册SMB文件浏览器API (类似FTP)
try:
    print("✅ [STARTUP] 注册SMB文件浏览器API...")
    from smb_file_browser import router as smb_router
    app.include_router(smb_router)
    print("✅ [STARTUP] SMB文件浏览器API注册成功 (文件浏览/下载/读取)")
except ImportError as e:
    print(f"⚠️  [STARTUP] SMB文件浏览器API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] SMB文件浏览器API注册失败: {e}")
    import traceback
    traceback.print_exc()

# 注册Redis/MongoDB攻击API
try:
    print("✅ [STARTUP] 注册NoSQL数据库攻击API...")
    from redis_mongodb_api import router as nosql_router
    app.include_router(nosql_router)
    print("✅ [STARTUP] NoSQL数据库API注册成功 (Redis, MongoDB)")
except ImportError as e:
    print(f"⚠️  [STARTUP] NoSQL数据库API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] NoSQL数据库API注册失败: {e}")
    import traceback
    traceback.print_exc()

# 注册Redis利用API (SSH公钥, Crontab, RCE)
try:
    print("✅ [STARTUP] 注册Redis利用API...")
    from redis_exploit_api import router as redis_exploit_router
    app.include_router(redis_exploit_router)
    print("✅ [STARTUP] Redis利用API注册成功 (SSH公钥, Crontab, 命令执行)")
except ImportError as e:
    print(f"⚠️  [STARTUP] Redis利用API注册失败（导入错误）: {e}")
except Exception as e:
    print(f"❌ [STARTUP] Redis利用API注册失败: {e}")
    import traceback
    traceback.print_exc()

# WebSocket connections
connections: Dict[int, List[WebSocket]] = {}  # scan_id -> websockets
global_connections: List[WebSocket] = []

# Active scan processes
active_scans: Dict[int, subprocess.Popen] = {}

# Mount static files from src/web/public
static_path = Path(__file__).parent.parent / "src" / "web" / "public"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")
    print(f"✅ Static files mounted from: {static_path}")
else:
    print(f"⚠️ Warning: Static files directory not found: {static_path}")



# ============ Pydantic Models ============

class SettingUpdate(BaseModel):
    value: str


class ScanConfig(BaseModel):
    target: str
    maxDepth: int = 3
    maxPages: int = 100
    concurrency: int = 5
    enableXSS: bool = True
    enableSQLi: bool = True
    enablePathTraversal: bool = True
    enableCSRF: bool = True
    enableSSRF: bool = True
    enableCVE: bool = True
    enableHeaders: bool = True
    enablePorts: bool = False
    enableSensitive: bool = True
    useVision: bool = True  # 是否使用视觉模式
    maxActionsPerPage: int = 5  # 每页最大点击次数
    enableLoginBruteforce: bool = True
    bruteforceMaxAttempts: int = 30
    bruteforceDelay: float = 0.5


class APIKeyConfig(BaseModel):
    qwen_api_key: str
    llm_provider: str = "qwen"
    llm_model: str = "qwen-turbo"
    llm_base_url: Optional[str] = None
    vision_provider: Optional[str] = "qwen"
    vision_model: Optional[str] = "qwen-vl-plus"
    enable_proxy: bool = False
    proxy_url: Optional[str] = None


# ============ Settings API ============

@app.get("/api/settings")
async def get_settings():
    """Get all settings (API keys masked)"""
    settings = await db.get_all_settings()
    # Mask API keys
    masked = {}
    for key, value in settings.items():
        if 'api_key' in key.lower() and value:
            masked[key] = value[:8] + '*' * (len(value) - 12) + value[-4:] if len(value) > 12 else '****'
        else:
            masked[key] = value
    return masked


@app.get("/api/settings/{key}")
async def get_setting(key: str):
    """Get a specific setting"""
    value = await db.get_setting(key)
    if value is None:
        raise HTTPException(status_code=404, detail="Setting not found")
    # Mask API keys
    if 'api_key' in key.lower() and value:
        value = value[:8] + '*' * (len(value) - 12) + value[-4:] if len(value) > 12 else '****'
    return {"key": key, "value": value}


@app.put("/api/settings/{key}")
async def update_setting(key: str, data: SettingUpdate):
    """Update a setting"""
    await db.set_setting(key, data.value)
    return {"success": True, "key": key}


@app.delete("/api/settings/{key}")
async def delete_setting(key: str):
    """Delete a setting"""
    await db.delete_setting(key)
    return {"success": True}


@app.post("/api/settings/apikey")
async def save_api_key(config: APIKeyConfig):
    """Save API key configuration"""
    await db.set_setting("qwen_api_key", config.qwen_api_key)
    await db.set_setting("llm_provider", config.llm_provider)
    await db.set_setting("llm_model", config.llm_model)
    if config.llm_base_url:
        await db.set_setting("llm_base_url", config.llm_base_url)
    if config.vision_provider:
        await db.set_setting("vision_provider", config.vision_provider)
    if config.vision_model:
        await db.set_setting("vision_model", config.vision_model)
    await db.set_setting("enable_proxy", "true" if config.enable_proxy else "false")
    if config.proxy_url:
        await db.set_setting("proxy_url", config.proxy_url)
    return {"success": True, "message": "Settings saved"}


@app.get("/api/settings/apikey/check")
async def check_api_key():
    """Check if API key is configured"""
    api_key = await db.get_setting("qwen_api_key")
    return {
        "configured": bool(api_key),
        "provider": await db.get_setting("llm_provider") or "qwen",
        "model": await db.get_setting("llm_model") or "qwen-turbo",
        "llm_base_url": await db.get_setting("llm_base_url") or "",
        "vision_provider": await db.get_setting("vision_provider") or "qwen",
        "vision_model": await db.get_setting("vision_model") or "qwen-vl-plus",
        "enable_proxy": await db.get_setting("enable_proxy") == "true",
        "proxy_url": await db.get_setting("proxy_url") or ""
    }


# ============ Scan API ============

@app.post("/api/scan/start")
async def start_scan(config: ScanConfig):
    """Start a new vulnerability scan"""
    # Check API key
    api_key = await db.get_setting("qwen_api_key")
    if not api_key:
        raise HTTPException(status_code=400, detail="API key not configured")
    
    # Create scan record
    scan_config = {
        "maxDepth": config.maxDepth,
        "maxPages": config.maxPages,
        "concurrency": config.concurrency,
        "enableXSS": config.enableXSS,
        "enableSQLi": config.enableSQLi,
        "enablePathTraversal": config.enablePathTraversal,
        "enableLoginBruteforce": config.enableLoginBruteforce,
        "bruteforceMaxAttempts": config.bruteforceMaxAttempts,
        "bruteforceDelay": config.bruteforceDelay,
    }
    scan_id = await db.create_scan(config.target, scan_config)
    
    # Add initial log
    await db.add_log(scan_id, "info", f"Scan started for {config.target}")
    
    # Start scan process
    asyncio.create_task(run_scan(scan_id, config, api_key))
    
    # Broadcast to global connections
    await broadcast_global({
        "type": "scan_started",
        "scan_id": scan_id,
        "target": config.target,
        "timestamp": datetime.now().isoformat()
    })
    
    return {"success": True, "scan_id": scan_id}


@app.post("/api/scan/{scan_id}/stop")
async def stop_scan(scan_id: int):
    """Stop a running scan (can be resumed later)"""
    if scan_id in active_scans:
        # Mark as stopped (not terminated, so it can be resumed)
        active_scans[scan_id]['stop_requested'] = True
        
        await db.update_scan_status(scan_id, "stopped")
        await db.add_log(scan_id, "warning", "Scan stopped by user - can be resumed")
        
        await broadcast_scan(scan_id, {
            "type": "scan_stopped",
            "scan_id": scan_id,
            "resumable": True,
            "timestamp": datetime.now().isoformat()
        })
        
        return {"success": True, "message": "Scan stopped", "resumable": True}
    
    # Check if scan exists and can be marked as stopped
    scan = await db.get_scan(scan_id)
    if scan and scan['status'] == 'running':
        await db.update_scan_status(scan_id, "stopped")
        return {"success": True, "message": "Scan marked as stopped", "resumable": True}
    
    raise HTTPException(status_code=404, detail="Scan not found or not running")


@app.post("/api/scan/{scan_id}/resume")
async def resume_scan(scan_id: int):
    """Resume a stopped scan"""
    # Check API key
    api_key = await db.get_setting("qwen_api_key")
    if not api_key:
        raise HTTPException(status_code=400, detail="API key not configured")
    
    # Get scan details
    scan = await db.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    if scan['status'] not in ('stopped', 'paused'):
        raise HTTPException(status_code=400, detail=f"Scan cannot be resumed (status: {scan['status']})")
    
    # Get checkpoint data
    checkpoint = await db.get_scan_checkpoint(scan_id)
    if not checkpoint:
        raise HTTPException(status_code=400, detail="No checkpoint data available")
    
    # Parse config
    config_data = json.loads(scan['config']) if scan['config'] else {}
    config = ScanConfig(
        target=scan['target'],
        maxDepth=config_data.get('maxDepth', 3),
        maxPages=config_data.get('maxPages', 100),
        concurrency=config_data.get('concurrency', 5),
        enableXSS=config_data.get('enableXSS', True),
        enableSQLi=config_data.get('enableSQLi', True),
        enablePathTraversal=config_data.get('enablePathTraversal', True),
        enableLoginBruteforce=config_data.get('enableLoginBruteforce', True),
        bruteforceMaxAttempts=config_data.get('bruteforceMaxAttempts', 30),
        bruteforceDelay=config_data.get('bruteforceDelay', 0.5),
    )
    
    # Update status
    await db.update_scan_status(scan_id, "running")
    await db.add_log(scan_id, "info", f"Scan resumed from {checkpoint['current_phase']} phase")
    
    # Start scan process with checkpoint
    asyncio.create_task(run_scan_with_checkpoint(scan_id, config, api_key, checkpoint))
    
    # Broadcast
    await broadcast_global({
        "type": "scan_resumed",
        "scan_id": scan_id,
        "target": scan['target'],
        "phase": checkpoint['current_phase'],
        "timestamp": datetime.now().isoformat()
    })
    
    return {
        "success": True, 
        "scan_id": scan_id,
        "resumed_from": checkpoint['current_phase'],
        "pages_already_scanned": checkpoint['pages_scanned']
    }


@app.get("/api/scans/resumable")
async def get_resumable_scans():
    """Get list of scans that can be resumed"""
    scans = await db.get_resumable_scans()
    return scans


@app.get("/api/scan/{scan_id}")
async def get_scan(scan_id: int):
    """Get scan details"""
    scan = await db.get_scan(scan_id)
    if not scan:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    # Parse JSON fields
    if scan.get('config'):
        scan['config'] = json.loads(scan['config'])
    if scan.get('report'):
        scan['report'] = json.loads(scan['report'])
    
    return scan


@app.get("/api/scan/{scan_id}/vulnerabilities")
async def get_vulnerabilities(scan_id: int):
    """Get vulnerabilities for a scan"""
    return await db.get_vulnerabilities(scan_id)


@app.get("/api/scan/{scan_id}/pages")
async def get_pages(scan_id: int):
    """Get crawled pages for a scan"""
    return await db.get_pages(scan_id)


@app.get("/api/scan/{scan_id}/logs")
async def get_logs(scan_id: int, limit: int = 100):
    """Get logs for a scan"""
    return await db.get_logs(scan_id, limit)


@app.get("/api/scans")
async def get_scans(limit: int = 20):
    """Get recent scans"""
    return await db.get_recent_scans(limit)


@app.delete("/api/scan/{scan_id}")
async def delete_scan(scan_id: int):
    """Delete a scan"""
    await db.delete_scan(scan_id)
    return {"success": True}


# ============ WebSocket ============

@app.websocket("/ws")
async def websocket_global(websocket: WebSocket):
    """Global WebSocket for all scan updates"""
    await websocket.accept()
    global_connections.append(websocket)
    
    try:
        # Send current status
        await websocket.send_json({
            "type": "connected",
            "active_scans": list(active_scans.keys())
        })
        
        while True:
            data = await websocket.receive_text()
            # Handle ping/pong
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        global_connections.remove(websocket)


@app.websocket("/ws/scan/{scan_id}")
async def websocket_scan(websocket: WebSocket, scan_id: int):
    """WebSocket for specific scan updates"""
    await websocket.accept()
    
    if scan_id not in connections:
        connections[scan_id] = []
    connections[scan_id].append(websocket)
    
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connections[scan_id].remove(websocket)
        if not connections[scan_id]:
            del connections[scan_id]


async def broadcast_global(message: dict):
    """Broadcast to all global connections"""
    for ws in global_connections:
        try:
            await ws.send_json(message)
        except:
            pass


async def broadcast_scan(scan_id: int, message: dict):
    """Broadcast to scan-specific connections"""
    # Broadcast to scan-specific connections
    if scan_id in connections:
        for ws in connections[scan_id]:
            try:
                await ws.send_json(message)
            except:
                pass
    
    # Also broadcast to global connections
    await broadcast_global(message)


# ============ Scan Runner ============

# Active scanners (for stop functionality)
active_scanners: Dict[int, VulnerabilityScanner] = {}

async def run_scan(scan_id: int, config: ScanConfig, api_key: str):
    """Run the vulnerability scan using Python scanner"""
    
    try:
        await db.add_log(scan_id, "info", f"开始扫描目标: {config.target}")
        
        # 获取代理配置
        enable_proxy = await db.get_setting('enable_proxy') == 'true'
        proxy_url = await db.get_setting('proxy_url') if enable_proxy else None
        
        # 创建扫描器配置
        scanner_config = {
            'maxDepth': config.maxDepth,
            'maxPages': config.maxPages,
            'concurrency': config.concurrency,
            'enableXSS': config.enableXSS,
            'enableSQLi': config.enableSQLi,
            'enablePathTraversal': config.enablePathTraversal,
            'enableCSRF': config.enableCSRF,
            'enableSSRF': config.enableSSRF,
            'enableCVE': config.enableCVE,
            'enableHeaders': config.enableHeaders,
            'enablePorts': config.enablePorts,
            'enableSensitive': config.enableSensitive,
            'useVision': config.useVision,
            'maxActionsPerPage': config.maxActionsPerPage,
            'enableLoginBruteforce': config.enableLoginBruteforce,
            'bruteforceMaxAttempts': config.bruteforceMaxAttempts,
            'bruteforceDelay': config.bruteforceDelay,
            'llm_model': await db.get_setting('llm_model') or 'qwen-turbo',
            'vision_model': await db.get_setting('vision_model') or 'qwen-vl-plus',
            'llm_base_url': await db.get_setting('llm_base_url'),
            'proxy_url': proxy_url
        }
        
        # 创建扫描器
        scanner = VulnerabilityScanner(
            target=config.target,
            api_key=api_key,
            config=scanner_config
        )
        
        # 注册活动扫描器
        active_scans[scan_id] = {'stop_requested': False}
        active_scanners[scan_id] = scanner
        
        pages_crawled = 0
        pages_discovered = 0
        vulns_found = 0
        
        # 执行扫描
        async for event in scanner.scan():
            # 检查是否请求停止
            if active_scans.get(scan_id, {}).get('stop_requested', False):
                scanner.stop()
                await db.update_scan_status(scan_id, "stopped", pages_crawled, vulns_found)
                await db.add_log(scan_id, "warning", "扫描已被用户停止")
                await broadcast_scan(scan_id, {
                    "type": "scan_stopped",
                    "scan_id": scan_id,
                    "resumable": True,
                    "timestamp": datetime.now().isoformat()
                })
                return
            
            # 处理事件
            if event.type == "progress":
                pages_crawled = event.data.get('pages_crawled', pages_crawled)
                pages_discovered = event.data.get('pages_discovered', pages_discovered)
                vulns_found = event.data.get('vulns_found', vulns_found)
                
                await broadcast_scan(scan_id, {
                    "type": "progress",
                    "scan_id": scan_id,
                    "phase": event.data.get('phase', 'crawling'),
                    "pagesCrawled": pages_crawled,
                    "pagesDiscovered": pages_discovered,
                    "vulnerabilitiesFound": vulns_found,
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "page_crawled":
                await db.add_page(scan_id, {
                    "url": event.data['url'],
                    "title": event.data.get('title', ''),
                    "status_code": event.data.get('status_code', 200),
                    "links_count": event.data.get('links_count', 0),
                    "forms_count": event.data.get('forms_count', 0)
                })
                
                await db.add_log(scan_id, "info", f"爬取完成: {event.data['url']}")
                
                await broadcast_scan(scan_id, {
                    "type": "page_crawled",
                    "scan_id": scan_id,
                    "url": event.data['url'],
                    "title": event.data.get('title', ''),
                    "linksFound": event.data.get('links_count', 0),
                    "formsFound": event.data.get('forms_count', 0),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "page_discovered":
                await broadcast_scan(scan_id, {
                    "type": "page_discovered",
                    "scan_id": scan_id,
                    "url": event.data['url'],
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "vulnerability_found":
                vulns_found += 1
                
                await db.add_vulnerability(scan_id, {
                    "type": event.data['type'],
                    "severity": event.data['severity'],
                    "location": event.data['location'],
                    "description": event.data['description'],
                    "confirmed": event.data.get('confirmed', False),
                    "payload": event.data.get('payload', '')
                })
                
                await db.add_log(scan_id, "warning", f"发现漏洞 [{event.data['severity'].upper()}] {event.data['type'].upper()}: {event.data['location']}")
                
                await broadcast_scan(scan_id, {
                    "type": "vulnerability_found",
                    "scan_id": scan_id,
                    "vulnType": event.data['type'],
                    "severity": event.data['severity'],
                    "location": event.data['location'],
                    "description": event.data['description'],
                    "payload": event.data.get('payload', ''),
                    "test_url": event.data.get('test_url', ''),  # 用于半自动测试
                    "timestamp": datetime.now().isoformat()
                })
            
            # 视觉模式事件
            elif event.type == "screenshot":
                await broadcast_scan(scan_id, {
                    "type": "screenshot",
                    "scan_id": scan_id,
                    "url": event.data.get('url', ''),
                    "title": event.data.get('title', ''),
                    "screenshot": event.data.get('screenshot', ''),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "elements_detected":
                await broadcast_scan(scan_id, {
                    "type": "elements_detected",
                    "scan_id": scan_id,
                    "url": event.data.get('url', ''),
                    "elements": event.data.get('elements', []),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "click_start":
                element = event.data.get('element', {})
                await db.add_log(scan_id, "info", f"准备点击: {element.get('description', '未知元素')}")
                
                await broadcast_scan(scan_id, {
                    "type": "click_start",
                    "scan_id": scan_id,
                    "element": element,
                    "screenshot": event.data.get('screenshot', ''),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "click_complete":
                element = event.data.get('element', {})
                success = event.data.get('success', False)
                
                if success:
                    url_changed = event.data.get('url_changed', False)
                    msg = f"点击成功: {element.get('description', '未知元素')}"
                    if url_changed:
                        msg += f" -> 跳转到 {event.data.get('after_url', '')}"
                    await db.add_log(scan_id, "success", msg)
                else:
                    await db.add_log(scan_id, "warning", f"点击失败: {element.get('description', '未知元素')} - {event.data.get('error', '')}")
                
                await broadcast_scan(scan_id, {
                    "type": "click_complete",
                    "scan_id": scan_id,
                    "element": element,
                    "success": success,
                    "url_changed": event.data.get('url_changed', False),
                    "before_url": event.data.get('before_url', ''),
                    "after_url": event.data.get('after_url', ''),
                    "screenshot": event.data.get('screenshot', ''),
                    "error": event.data.get('error', ''),
                    "timestamp": datetime.now().isoformat()
                })
            
            # 技术栈检测事件
            elif event.type == "tech_detected":
                await broadcast_scan(scan_id, {
                    "type": "tech_detected",
                    "scan_id": scan_id,
                    "url": event.data.get('url', ''),
                    "tech": event.data.get('tech', {}),
                    "summary": event.data.get('summary', {}),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "tech_summary":
                await broadcast_scan(scan_id, {
                    "type": "tech_summary",
                    "scan_id": scan_id,
                    "tech": event.data.get('tech', {}),
                    "timestamp": datetime.now().isoformat()
                })
            
            elif event.type == "log":
                await db.add_log(scan_id, event.data.get('level', 'info'), event.data.get('message', ''))
            
            elif event.type == "error":
                await db.add_log(scan_id, "error", f"错误: {event.data.get('error', 'Unknown error')}")
            
            elif event.type == "complete":
                # 扫描完成
                await db.update_scan_status(scan_id, "completed", 
                                           event.data.get('pages_scanned', pages_crawled),
                                           event.data.get('total_vulnerabilities', vulns_found))
                await db.add_log(scan_id, "info", f"扫描完成: {event.data.get('pages_scanned', 0)} 页面, {event.data.get('total_vulnerabilities', 0)} 漏洞")
                
                await broadcast_scan(scan_id, {
                    "type": "scan_complete",
                    "scan_id": scan_id,
                    "report": {
                        "target": config.target,
                        "duration": event.data.get('duration', 0),
                        "pagesScanned": event.data.get('pages_scanned', 0),
                        "totalVulnerabilities": event.data.get('total_vulnerabilities', 0),
                        "confirmedVulnerabilities": event.data.get('confirmed_vulnerabilities', 0),
                        "bySeverity": event.data.get('by_severity', {}),
                        "techStack": event.data.get('tech_stack', {})
                    },
                    "timestamp": datetime.now().isoformat()
                })
        
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        await db.update_scan_status(scan_id, "failed")
        await db.add_log(scan_id, "error", f"扫描失败: {str(e)}")
        await db.add_log(scan_id, "error", f"详细错误: {error_detail}")
        await broadcast_scan(scan_id, {
            "type": "error",
            "scan_id": scan_id,
            "message": str(e),
            "timestamp": datetime.now().isoformat()
        })
    finally:
        # 清理
        if scan_id in active_scans:
            del active_scans[scan_id]
        if scan_id in active_scanners:
            del active_scanners[scan_id]


async def run_scan_with_checkpoint(scan_id: int, config: ScanConfig, 
                                   api_key: str, checkpoint: Dict[str, Any]):
    """Resume scan from checkpoint - currently just restarts the scan"""
    await db.add_log(scan_id, "info", f"恢复扫描 (从头开始)")
    await run_scan(scan_id, config, api_key)


# ============ Static Files ============

# Serve frontend
frontend_path = Path(__file__).parent.parent / "src" / "web" / "public"


@app.get("/")
async def root():
    """Serve frontend"""
    index_path = frontend_path / "index.html"
    if index_path.exists():
        return FileResponse(str(index_path))
    return {"message": "Web Vulnerability Scanner API", "docs": "/docs"}


@app.get("/style.css")
async def get_style():
    """Serve CSS"""
    css_path = frontend_path / "style.css"
    if css_path.exists():
        return FileResponse(str(css_path), media_type="text/css")
    raise HTTPException(status_code=404)


@app.get("/app.js")
async def get_js():
    """Serve JavaScript"""
    js_path = frontend_path / "app.js"
    if js_path.exists():
        return FileResponse(str(js_path), media_type="application/javascript")
    raise HTTPException(status_code=404)


@app.get("/webshell.js")
async def get_webshell_js():
    """Serve webshell.js"""
    js_path = frontend_path / "webshell.js"
    if js_path.exists():
        return FileResponse(str(js_path), media_type="application/javascript")
    raise HTTPException(status_code=404)


@app.get("/smart-verify.js")
async def get_smart_verify_js():
    """Serve smart-verify.js"""
    js_path = frontend_path / "smart-verify.js"
    if js_path.exists():
        return FileResponse(str(js_path), media_type="application/javascript")
    raise HTTPException(status_code=404)


@app.post("/api/test/vulnerability")
async def test_vulnerability(request: dict):
    """Test a vulnerability by sending a request and analyzing the response"""
    import aiohttp
    import re
    
    url = request.get('url')
    vuln_type = request.get('vuln_type')
    severity = request.get('severity')
    payload = request.get('payload', '')
    
    if not url:
        raise HTTPException(status_code=400, detail="URL is required")
    
    # 获取代理配置
    enable_proxy = await db.get_setting('enable_proxy') == 'true'
    proxy_url = await db.get_setting('proxy_url') if enable_proxy else None
    
    try:
        # 配置 connector 和 session
        connector = aiohttp.TCPConnector(ssl=False)
        async with aiohttp.ClientSession(connector=connector) as session:
            async with session.get(
                url, 
                timeout=aiohttp.ClientTimeout(total=10), 
                proxy=proxy_url
            ) as response:
                status_code = response.status
                text = await response.text()
                headers = dict(response.headers)
                
                # Analyze response based on vulnerability type
                vulnerable = False
                evidence = None
                message = "未检测到漏洞特征"
                uncertain = False
                
                # Get response snippet (first 500 chars)
                response_snippet = text[:500] if text else ""
                
                if vuln_type == 'sqli':
                    # 尝试多种 SQL 注入 payload
                    # 从 URL 中提取参数值，判断注入类型
                    from urllib.parse import urlparse, parse_qs
                    parsed = urlparse(url)
                    params = parse_qs(parsed.query)
                    
                    # 判断注入类型并提供建议
                    test_payloads = []
                    injection_type = "未知"
                    
                    # 从URL中提取参数值来判断类型
                    for param_name, param_values in params.items():
                        if param_values and param_values[0]:
                            original_value = param_values[0]
                            # 检查是否是纯数字（数字型注入）
                            if original_value.replace(' ', '').replace('OR', '').replace('AND', '').replace('1=1', '').replace('--', '').replace('#', '').strip().isdigit():
                                injection_type = "数字型"
                                test_payloads = [
                                    f"{original_value.split()[0]} OR 1=1",  # 数字型：1 OR 1=1
                                    f"{original_value.split()[0]} AND 1=1",  # 数字型：1 AND 1=1
                                    f"{original_value.split()[0]} OR 1=1--",  # 带注释
                                    f"-1 UNION SELECT 1,2,3",  # UNION注入
                                ]
                                break
                            # 检查是否包含引号（字符型注入）
                            elif "'" in original_value or '"' in original_value:
                                injection_type = "字符型"
                                test_payloads = [
                                    "' OR '1'='1",
                                    '" OR "1"="1',
                                    "' OR 1=1--",
                                    "' UNION SELECT 1,2,3--",
                                ]
                                break
                    
                    # Check for SQL error messages
                    sql_errors = [
                        r'SQL syntax.*MySQL',
                        r'Warning.*mysql_',
                        r'MySQLSyntaxErrorException',
                        r'valid MySQL result',
                        r'PostgreSQL.*ERROR',
                        r'Warning.*pg_',
                        r'valid PostgreSQL result',
                        r'SQLite.*error',
                        r'SQLITE_ERROR',
                        r'ORA-\d{5}',
                        r'Microsoft SQL Server',
                        r'ODBC SQL Server Driver',
                        r'SQLServer JDBC Driver',
                        r'com\.microsoft\.sqlserver',
                        r'Unclosed quotation mark',
                        r'quoted string not properly terminated'
                    ]
                    
                    for pattern in sql_errors:
                        match = re.search(pattern, text, re.I)
                        if match:
                            vulnerable = True
                            evidence = match.group(0)
                            message = f"检测到SQL错误信息: {evidence}\n"
                            message += f"注入类型: {injection_type}\n"
                            if test_payloads:
                                message += f"建议尝试其他payload:\n" + "\n".join([f"  - {p}" for p in test_payloads])
                            break
                    
                    # 如果没有SQL错误，检查响应长度变化（可能是盲注）
                    if not vulnerable:
                        # 对于数字型注入，如果响应正常且长度合理，可能注入成功
                        if injection_type == "数字型" and status_code == 200 and len(text) > 1000:
                            uncertain = True
                            message = f"可能存在数字型SQL注入（盲注）\n"
                            message += f"响应长度: {len(text)} 字节\n"
                            message += f"建议对比正常请求和注入请求的响应差异\n"
                            if test_payloads:
                                message += f"建议payload:\n" + "\n".join([f"  - {p}" for p in test_payloads])
                        elif status_code == 500:
                            uncertain = True
                            message = f"服务器返回500错误，可能存在SQL注入\n"
                            message += f"注入类型: {injection_type}\n"
                            if test_payloads:
                                message += f"建议尝试:\n" + "\n".join([f"  - {p}" for p in test_payloads])
                
                elif vuln_type == 'xss':
                    # Check if payload is reflected in response
                    if '<script>alert(1)</script>' in text or '<script>alert(1)</script>' in text.lower():
                        vulnerable = True
                        evidence = "<script>alert(1)</script>"
                        message = "XSS payload 被反射到响应中"
                    elif 'alert(1)' in text:
                        uncertain = True
                        message = "检测到部分payload，但可能被编码或过滤"
                
                elif vuln_type == 'rce':
                    # Check for command execution output
                    rce_patterns = [
                        r'uid=\d+\([\w-]+\)',  # Linux uid output
                        r'root:.*:0:0:',  # /etc/passwd
                        r'Windows.*Microsoft',  # Windows version
                        r'Volume in drive',  # Windows dir
                    ]
                    
                    for pattern in rce_patterns:
                        match = re.search(pattern, text, re.I)
                        if match:
                            vulnerable = True
                            evidence = match.group(0)
                            message = f"检测到命令执行输出: {evidence}"
                            break
                
                elif vuln_type == 'lfi' or vuln_type == 'path_traversal':
                    # Check for file inclusion indicators
                    lfi_patterns = [
                        r'root:.*:0:0:',  # /etc/passwd
                        r'\[boot loader\]',  # boot.ini
                        r'<\?php',  # PHP source
                    ]
                    
                    for pattern in lfi_patterns:
                        match = re.search(pattern, text, re.I)
                        if match:
                            vulnerable = True
                            evidence = match.group(0)
                            message = f"检测到文件包含: {evidence}"
                            break
                
                elif vuln_type == 'xxe':
                    # Check for XXE indicators
                    if 'ENTITY' in text or 'DOCTYPE' in text:
                        uncertain = True
                        message = "检测到XML实体，可能存在XXE"
                
                elif vuln_type == 'cve':
                    # CVE vulnerability testing
                    # Extract CVE ID from payload or description
                    cve_id = request.get('cve_id', '')
                    
                    # Test common CVE patterns
                    if 'actuator' in url.lower():
                        # Spring Boot Actuator exposure
                        if status_code == 200 and ('env' in text or 'properties' in text or 'beans' in text):
                            vulnerable = True
                            evidence = "Spring Actuator端点暴露"
                            message = "检测到Spring Boot Actuator敏感端点暴露"
                        else:
                            uncertain = True
                            message = "Actuator端点可访问，但需要进一步确认敏感信息"
                    
                    elif 'druid' in url.lower():
                        # Druid monitoring panel
                        if status_code == 200 and ('druid' in text.lower() or 'datasource' in text.lower()):
                            vulnerable = True
                            evidence = "Druid监控面板"
                            message = "检测到Druid监控面板暴露"
                        else:
                            uncertain = True
                            message = "Druid路径可访问，但需要确认"
                    
                    elif '.git' in url:
                        # Git repository exposure
                        if status_code == 200 or status_code == 403:
                            if 'index' in text or 'HEAD' in text or 'config' in text:
                                vulnerable = True
                                evidence = "Git仓库文件"
                                message = "检测到Git仓库泄露"
                            else:
                                uncertain = True
                                message = ".git路径存在，可能泄露源代码"
                    
                    elif '.env' in url:
                        # Environment file exposure
                        if status_code == 200:
                            env_patterns = [
                                r'DB_PASSWORD',
                                r'API_KEY',
                                r'SECRET',
                                r'AWS_',
                                r'MYSQL_',
                                r'REDIS_'
                            ]
                            for pattern in env_patterns:
                                if re.search(pattern, text, re.I):
                                    vulnerable = True
                                    evidence = f"环境变量: {pattern}"
                                    message = "检测到.env文件泄露，包含敏感配置"
                                    break
                            
                            if not vulnerable:
                                uncertain = True
                                message = ".env文件可访问，可能包含敏感信息"
                    
                    elif 'phpinfo' in url.lower() or 'info.php' in url.lower():
                        # PHP Info exposure
                        if status_code == 200 and 'phpinfo()' in text:
                            vulnerable = True
                            evidence = "phpinfo()输出"
                            message = "检测到PHP Info页面暴露"
                    
                    elif 'struts' in payload.lower() or 's2-' in cve_id.lower():
                        # Struts2 vulnerabilities
                        struts_indicators = [
                            r'ognl\.OgnlException',
                            r'com\.opensymphony\.xwork2',
                            r'struts\.action',
                        ]
                        for pattern in struts_indicators:
                            if re.search(pattern, text, re.I):
                                vulnerable = True
                                evidence = f"Struts2特征: {pattern}"
                                message = "检测到Struts2框架特征，可能存在已知漏洞"
                                break
                    
                    # Generic CVE check
                    if not vulnerable and not uncertain:
                        # Check for version information in headers
                        server = headers.get('server', '').lower()
                        powered_by = headers.get('x-powered-by', '').lower()
                        
                        if server or powered_by:
                            uncertain = True
                            message = f"检测到版本信息，建议手动验证CVE: {server or powered_by}"
                        else:
                            message = "CVE漏洞需要特定的exploit代码，建议手动验证"
                
                # Generic checks
                if not vulnerable and not uncertain:
                    # Check if status code changed significantly
                    if status_code >= 500:
                        uncertain = True
                        message = f"服务器返回{status_code}错误，可能存在漏洞"
                    elif status_code == 200:
                        message = "请求成功但未检测到明显的漏洞特征"
                
                return {
                    "vulnerable": vulnerable,
                    "uncertain": uncertain,
                    "message": message,
                    "evidence": evidence,
                    "status_code": status_code,
                    "response_snippet": response_snippet
                }
                
    except asyncio.TimeoutError:
        return {
            "vulnerable": False,
            "uncertain": True,
            "message": "请求超时，无法完成测试",
            "status_code": None,
            "response_snippet": None
        }
    except Exception as e:
        return {
            "vulnerable": False,
            "uncertain": True,
            "message": f"测试失败: {str(e)}",
            "status_code": None,
            "response_snippet": None
        }


# ============ CVE验证API ============

from exploit_executor import ExploitExecutor
from cve_exploits import get_exploit, get_all_exploits, search_exploits, CVEExploit
from security_filter import security_filter


class CVEVerifyRequest(BaseModel):
    cve_id: str
    target_url: str
    command: str = "whoami"


@app.post("/api/cve/verify")
async def verify_cve(request: CVEVerifyRequest):
    """
    验证CVE漏洞（无害化测试）
    
    执行无害命令验证CVE漏洞是否真实存在
    """
    # 检查是否为版本检测型CVE（无法通过payload测试）
    version_detection_cves = [
        'CVE-2024-2756', 'CVE-2023-3824', 'CVE-2022-31629',  # PHP
        'CVE-2024-7347', 'CVE-2023-44487', 'CVE-2022-41741', 'CVE-2021-23017',  # Nginx
        'CVE-2024-27316', 'CVE-2023-45802', 'CVE-2023-25690',  # Apache
    ]
    
    if request.cve_id in version_detection_cves:
        return {
            "cve_id": request.cve_id,
            "vulnerable": False,
            "confidence": "N/A",
            "command": "",
            "output": "",
            "error": f"此CVE是版本检测型漏洞，无法通过payload测试。\n\n"
                    f"说明：{request.cve_id} 只能通过检测软件版本来判断是否存在。\n"
                    f"系统已在扫描时自动检测版本，请查看扫描结果中的'检测方式'字段。\n\n"
                    f"如果扫描结果中显示了此CVE，说明版本确实受影响。\n"
                    f"建议：升级到安全版本以修复此漏洞。",
            "execution_time": 0,
            "exit_code": -1,
            "evidence": "版本检测型CVE，请查看扫描结果",
            "timestamp": "",
            "raw_response": ""
        }
    
    # 验证目标URL
    is_valid, error_msg = security_filter.validate_target_url(request.target_url)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # 检查速率限制
    user_id = "anonymous"  # 实际应用中应从session获取
    is_allowed, error_msg = security_filter.check_rate_limit(user_id)
    if not is_allowed:
        raise HTTPException(status_code=429, detail=error_msg)
    
    # 获取代理配置
    enable_proxy = await db.get_setting('enable_proxy') == 'true'
    proxy_url = await db.get_setting('proxy_url') if enable_proxy else None
    
    # 创建executor并执行exploit
    executor = ExploitExecutor(proxy_url=proxy_url)
    result = await executor.execute_rce_exploit(
        cve_id=request.cve_id,
        target_url=request.target_url,
        command=request.command,
        user_id=user_id
    )
    
    return {
        "cve_id": result.cve_id,
        "vulnerable": result.vulnerable,
        "confidence": result.confidence,
        "command": result.command,
        "output": result.output,
        "error": result.error,
        "execution_time": result.execution_time,
        "exit_code": result.exit_code,
        "evidence": result.evidence,
        "timestamp": result.timestamp,
        "raw_response": result.raw_response
    }


@app.get("/api/cve/{cve_id}/exploit")
async def get_cve_exploit(cve_id: str, language: str = "python"):
    """
    获取CVE的exploit代码
    
    支持的语言: python, bash, powershell
    """
    exploit = get_exploit(cve_id)
    if not exploit:
        raise HTTPException(status_code=404, detail=f"未找到CVE: {cve_id}")
    
    # 生成exploit代码
    if language == "python":
        code = generate_python_exploit(exploit)
    elif language == "bash":
        code = generate_bash_exploit(exploit)
    elif language == "powershell":
        code = generate_powershell_exploit(exploit)
    else:
        raise HTTPException(status_code=400, detail=f"不支持的语言: {language}")
    
    return {
        "cve_id": exploit.cve_id,
        "name": exploit.name,
        "exploit_code": code,
        "language": language,
        "usage": f"使用方法请参考代码注释"
    }


@app.get("/api/cve/list")
async def list_cve_exploits(type: Optional[str] = None, search: Optional[str] = None):
    """
    列出所有可用的CVE exploits
    
    参数:
    - type: 按类型过滤 (rce, sqli, xxe, etc)
    - search: 搜索关键词
    """
    if search:
        exploits = search_exploits(search)
    elif type:
        from cve_exploits import get_exploits_by_type
        exploits = get_exploits_by_type(type)
    else:
        exploits = get_all_exploits()
    
    return {
        "total": len(exploits),
        "exploits": [
            {
                "cve_id": e.cve_id,
                "name": e.name,
                "type": e.type,
                "severity": e.severity,
                "target_framework": e.target_framework,
                "description": e.description
            }
            for e in exploits
        ]
    }


@app.get("/api/cve/audit-logs")
async def get_audit_logs(limit: int = 100):
    """获取CVE验证审计日志"""
    logs = security_filter.get_audit_logs(limit=limit)
    return {"total": len(logs), "logs": logs}


def generate_python_exploit(exploit: CVEExploit) -> str:
    """生成Python exploit代码"""
    return f'''#!/usr/bin/env python3
"""
{exploit.name} ({exploit.cve_id})
{exploit.description}

使用方法:
    python exploit.py <target_url> <command>

示例:
    python exploit.py http://example.com whoami
"""

import requests
import sys

def exploit(target_url, command):
    """执行exploit"""
    print(f"[*] 目标: {{target_url}}")
    print(f"[*] 命令: {{command}}")
    
    # Payload
    payload = """{exploit.exploit_template}"""
    
    # 发送请求
    try:
        if "{exploit.cve_id}" == "CVE-2017-5638":
            # Struts2 S2-045
            headers = {{'Content-Type': payload}}
            response = requests.post(target_url, headers=headers, timeout=30)
        else:
            response = requests.post(target_url, data=payload, timeout=30)
        
        print(f"[+] 状态码: {{response.status_code}}")
        print(f"[+] 响应:\\n{{response.text}}")
        
    except Exception as e:
        print(f"[-] 错误: {{e}}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("使用方法: python exploit.py <target_url> <command>")
        sys.exit(1)
    
    target_url = sys.argv[1]
    command = sys.argv[2]
    exploit(target_url, command)
'''


def generate_bash_exploit(exploit: CVEExploit) -> str:
    """生成Bash exploit代码"""
    return f'''#!/bin/bash
# {exploit.name} ({exploit.cve_id})
# {exploit.description}

TARGET_URL="$1"
COMMAND="${{2:-whoami}}"

if [ -z "$TARGET_URL" ]; then
    echo "使用方法: bash exploit.sh <target_url> [command]"
    exit 1
fi

echo "[*] 目标: $TARGET_URL"
echo "[*] 命令: $COMMAND"

# 发送exploit请求
curl -X POST "$TARGET_URL" \\
    -H "Content-Type: {exploit.exploit_template}" \\
    --max-time 30 \\
    -v
'''


def generate_powershell_exploit(exploit: CVEExploit) -> str:
    """生成PowerShell exploit代码"""
    return f'''# {exploit.name} ({exploit.cve_id})
# {exploit.description}

param(
    [Parameter(Mandatory=$true)]
    [string]$TargetUrl,
    
    [Parameter(Mandatory=$false)]
    [string]$Command = "whoami"
)

Write-Host "[*] 目标: $TargetUrl"
Write-Host "[*] 命令: $Command"

# Payload
$payload = "{exploit.exploit_template}"

# 发送请求
try {{
    $response = Invoke-WebRequest -Uri $TargetUrl -Method POST -Body $payload -TimeoutSec 30
    Write-Host "[+] 状态码: $($response.StatusCode)"
    Write-Host "[+] 响应:"
    Write-Host $response.Content
}} catch {{
    Write-Host "[-] 错误: $_"
}}
'''


# ============ Smart Payload Verification API ============

class SmartVerifyRequest(BaseModel):
    location: str
    vuln_type: str
    severity: str = "medium"
    description: str = ""
    payload: str = ""
    use_ai: bool = False
    ai_provider: Optional[str] = None  # 'openai', 'qwen', etc.


@app.post("/api/verify/smart")
async def smart_verify_vulnerability(request: SmartVerifyRequest):
    """
    智能验证漏洞 - 三层验证系统
    隐私保护：不发送完整URL给AI，只发送必要的分析信息
    """
    from smart_payload_engine import SmartPayloadEngine
    
    # 使用请求中的数据构建漏洞信息
    vuln = {
        'location': request.location,
        'type': request.vuln_type,
        'severity': request.severity,
        'description': request.description,
        'payload': request.payload,
        'test_url': request.location
    }
    
    # 解析URL和参数
    from urllib.parse import urlparse, parse_qs
    parsed = urlparse(vuln['location'])
    params = parse_qs(parsed.query)
    
    # 提取参数名（从test_url或location）
    param_name = None
    test_url = vuln.get('test_url', vuln['location'])
    
    # 尝试从test_url中提取参数名
    if test_url:
        test_parsed = urlparse(test_url)
        test_params = parse_qs(test_parsed.query)
        # 找到与原始URL不同的参数（即被修改的参数）
        for k in test_params.keys():
            if k in params:
                if test_params[k] != params[k]:
                    param_name = k
                    break
            else:
                param_name = k
                break
    
    # 如果还是没找到，尝试从描述中提取
    if not param_name and vuln.get('description'):
        import re
        match = re.search(r'参数\s+(\w+)', vuln['description'])
        if match:
            param_name = match.group(1)
    
    # 对于 CVE 类型的漏洞，如果没有参数名，使用默认值
    if not param_name:
        if request.vuln_type == 'cve':
            # CVE 漏洞通常不需要参数，直接测试路径
            return {
                "success": False,
                "confirmed": False,
                "message": "CVE 漏洞验证需要使用专门的 CVE 验证接口，而不是智能验证",
                "method": "error",
                "suggestion": "请使用 '快速测试' 或 CVE 专用的验证按钮"
            }
        else:
            # 对于其他类型，尝试使用第一个参数
            if params:
                param_name = list(params.keys())[0]
            else:
                return {
                    "success": False,
                    "confirmed": False,
                    "message": "无法确定要测试的参数名。URL 中没有查询参数，无法进行智能验证。",
                    "method": "error",
                    "suggestion": "智能验证需要带参数的 URL，例如: ?id=123"
                }
    
    # 创建智能引擎
    engine = SmartPayloadEngine()
    
    # 如果使用AI，配置AI提供商
    if request.use_ai and request.ai_provider:
        # TODO: 集成真正的AI模型
        # engine.set_ai_provider(request.ai_provider, api_key)
        pass
    
    # 执行智能验证
    try:
        result = engine.verify_vulnerability(
            vuln_type=vuln['type'],
            url=vuln['location'],
            param_name=param_name
        )
        
        if result:
            # 更新数据库 - 标记为已确认
            await db.update_vulnerability_confirmed(
                request.vuln_id,
                confirmed=True,
                verified_payload=result.payload,
                confidence=result.confidence
            )
            
            return {
                "success": True,
                "confirmed": True,
                "payload": result.payload,
                "method": result.method,
                "confidence": result.confidence,
                "evidence": result.evidence,
                "response_length": result.response_length,
                "response_snippet": result.response_snippet,
                "message": f"✅ 漏洞确认！使用{result.method}方法验证成功"
            }
        else:
            return {
                "success": True,
                "confirmed": False,
                "message": "❌ 无法确认漏洞存在（所有验证方法都失败）",
                "method": "all_failed"
            }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"验证过程出错: {str(e)}",
            "method": "error"
        }


# ============ AI Privacy-Safe Payload Generation ============

class AIPayloadRequest(BaseModel):
    vuln_type: str
    param_name: str
    failed_payloads: List[str]
    # 隐私保护：不包含完整URL
    url_structure: Dict[str, Any]  # 只包含结构信息（协议、扩展名等）
    ai_provider: str = "qwen"


@app.post("/api/ai/generate-payload")
async def ai_generate_payload(request: AIPayloadRequest):
    """
    AI辅助生成payload
    隐私保护：只接收URL结构信息，不接收完整URL
    """
    # 检查AI配置
    api_key = await db.get_setting("qwen_api_key")
    if not api_key:
        raise HTTPException(status_code=400, detail="AI API key not configured")
    
    # 构建隐私安全的提示
    prompt = f"""
你是一个渗透测试专家。请分析以下信息并生成新的{request.vuln_type}漏洞payload：

参数名: {request.param_name}
URL结构: 
  - 协议: {request.url_structure.get('scheme', 'unknown')}
  - 文件扩展名: {request.url_structure.get('extension', 'unknown')}
  - 路径深度: {request.url_structure.get('path_depth', 'unknown')}

已失败的payload ({len(request.failed_payloads)}个):
{chr(10).join(f'  - {p}' for p in request.failed_payloads[:5])}

请生成5-10个创新的payload，考虑：
1. 不同的编码方式（URL编码、双重编码、Unicode）
2. 不同的路径深度或注入点
3. 绕过常见WAF的技巧
4. 特定于该文件类型的payload

返回格式：每行一个payload，不要其他解释
"""
    
    # TODO: 调用真正的AI模型
    # 现在返回模拟结果
    return {
        "success": True,
        "payloads": [
            "../../etc/passwd",
            "../../../etc/passwd",
            "..%2F..%2F..%2Fetc%2Fpasswd",
        ],
        "prompt_used": prompt,
        "privacy_note": "只发送了URL结构信息，未发送完整URL"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)



# ============================================
# 主机扫描 API 端点
# ============================================

print("[DEBUG] 注册主机扫描API端点...")

# 主机扫描WebSocket连接
host_scan_connections: Dict[str, List[WebSocket]] = {}  # scan_id -> websockets


class HostScanRequest(BaseModel):
    target: str
    config: Dict[str, Any]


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
        
        # 注册事件回调，将事件推送到WebSocket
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
    
    # 添加到连接列表
    if scan_id not in host_scan_connections:
        host_scan_connections[scan_id] = []
    host_scan_connections[scan_id].append(websocket)
    
    try:
        # 发送连接成功消息
        await websocket.send_json({
            'type': 'connected',
            'data': {'scan_id': scan_id}
        })
        
        # 保持连接
        while True:
            try:
                data = await websocket.receive_text()
                # 可以处理客户端发送的消息（如果需要）
            except WebSocketDisconnect:
                break
                
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        # 移除连接
        if scan_id in host_scan_connections:
            host_scan_connections[scan_id].remove(websocket)
            if not host_scan_connections[scan_id]:
                del host_scan_connections[scan_id]


async def broadcast_host_scan_event(scan_id: str, event: Dict[str, Any]):
    """广播主机扫描事件到所有连接的WebSocket"""
    if scan_id not in host_scan_connections:
        return
    
    disconnected = []
    for websocket in host_scan_connections[scan_id]:
        try:
            await websocket.send_json(event)
        except Exception:
            disconnected.append(websocket)
    
    # 移除断开的连接
    for websocket in disconnected:
        host_scan_connections[scan_id].remove(websocket)


print("✅ 主机扫描API端点已加载")
