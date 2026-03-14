"""
SQLite database module for Web Vulnerability Scanner
"""

import aiosqlite
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any

DB_PATH = Path(__file__).parent / "scanner.db"


async def init_db():
    """Initialize database tables"""
    async with aiosqlite.connect(DB_PATH) as db:
        # Settings table for API keys and config
        await db.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Scan history table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                config TEXT,
                started_at TIMESTAMP,
                completed_at TIMESTAMP,
                pages_scanned INTEGER DEFAULT 0,
                vulnerabilities_found INTEGER DEFAULT 0,
                report TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                -- Resume support fields
                current_phase TEXT DEFAULT 'crawling',
                crawl_queue TEXT,
                visited_urls TEXT,
                last_checkpoint TIMESTAMP
            )
        """)
        
        # Vulnerabilities table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS vulnerabilities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                severity TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT,
                confirmed INTEGER DEFAULT 0,
                payload TEXT,
                evidence TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (scan_id) REFERENCES scans(id)
            )
        """)
        
        # Crawled pages table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS pages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                url TEXT NOT NULL,
                title TEXT,
                status_code INTEGER,
                links_count INTEGER DEFAULT 0,
                forms_count INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (scan_id) REFERENCES scans(id)
            )
        """)
        
        # Scan logs table
        await db.execute("""
            CREATE TABLE IF NOT EXISTS scan_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (scan_id) REFERENCES scans(id)
            )
        """)
        
        await db.commit()


# ============ Settings Operations ============

async def get_setting(key: str) -> Optional[str]:
    """Get a setting value by key"""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def set_setting(key: str, value: str):
    """Set a setting value"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO settings (key, value, updated_at) 
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET value = ?, updated_at = ?
        """, (key, value, datetime.now(), value, datetime.now()))
        await db.commit()


async def get_all_settings() -> Dict[str, str]:
    """Get all settings"""
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT key, value FROM settings") as cursor:
            rows = await cursor.fetchall()
            return {row[0]: row[1] for row in rows}


async def delete_setting(key: str):
    """Delete a setting"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM settings WHERE key = ?", (key,))
        await db.commit()


# ============ Scan Operations ============

async def create_scan(target: str, config: Dict[str, Any]) -> int:
    """Create a new scan record"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO scans (target, status, config, started_at)
            VALUES (?, 'running', ?, ?)
        """, (target, json.dumps(config), datetime.now()))
        await db.commit()
        return cursor.lastrowid


async def update_scan_status(scan_id: int, status: str, 
                             pages_scanned: int = None,
                             vulnerabilities_found: int = None):
    """Update scan status"""
    async with aiosqlite.connect(DB_PATH) as db:
        updates = ["status = ?"]
        params = [status]
        
        if pages_scanned is not None:
            updates.append("pages_scanned = ?")
            params.append(pages_scanned)
        
        if vulnerabilities_found is not None:
            updates.append("vulnerabilities_found = ?")
            params.append(vulnerabilities_found)
        
        if status == 'completed' or status == 'failed' or status == 'stopped':
            updates.append("completed_at = ?")
            params.append(datetime.now())
        
        # Update checkpoint time
        updates.append("last_checkpoint = ?")
        params.append(datetime.now())
        
        params.append(scan_id)
        
        await db.execute(f"""
            UPDATE scans SET {', '.join(updates)} WHERE id = ?
        """, params)
        await db.commit()


async def save_scan_checkpoint(scan_id: int, phase: str, 
                               crawl_queue: List[str], 
                               visited_urls: List[str]):
    """Save scan checkpoint for resume capability"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE scans SET 
                current_phase = ?,
                crawl_queue = ?,
                visited_urls = ?,
                last_checkpoint = ?
            WHERE id = ?
        """, (
            phase,
            json.dumps(crawl_queue),
            json.dumps(visited_urls),
            datetime.now(),
            scan_id
        ))
        await db.commit()


async def get_scan_checkpoint(scan_id: int) -> Optional[Dict[str, Any]]:
    """Get scan checkpoint for resuming"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT current_phase, crawl_queue, visited_urls, 
                   pages_scanned, vulnerabilities_found
            FROM scans WHERE id = ?
        """, (scan_id,)) as cursor:
            row = await cursor.fetchone()
            if row:
                result = dict(row)
                # Parse JSON fields
                if result.get('crawl_queue'):
                    result['crawl_queue'] = json.loads(result['crawl_queue'])
                else:
                    result['crawl_queue'] = []
                if result.get('visited_urls'):
                    result['visited_urls'] = json.loads(result['visited_urls'])
                else:
                    result['visited_urls'] = []
                return result
            return None


async def get_resumable_scans() -> List[Dict[str, Any]]:
    """Get scans that can be resumed (stopped or paused)"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, target, status, current_phase, pages_scanned, 
                   vulnerabilities_found, last_checkpoint, config
            FROM scans 
            WHERE status IN ('stopped', 'paused', 'running')
            ORDER BY last_checkpoint DESC
        """) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def save_scan_report(scan_id: int, report: Dict[str, Any]):
    """Save scan report"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            UPDATE scans SET report = ? WHERE id = ?
        """, (json.dumps(report), scan_id))
        await db.commit()


async def get_scan(scan_id: int) -> Optional[Dict[str, Any]]:
    """Get scan by ID"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM scans WHERE id = ?", (scan_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(row)
            return None


async def get_recent_scans(limit: int = 20) -> List[Dict[str, Any]]:
    """Get recent scans"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT id, target, status, pages_scanned, vulnerabilities_found,
                   started_at, completed_at, created_at
            FROM scans ORDER BY created_at DESC LIMIT ?
        """, (limit,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


async def delete_scan(scan_id: int):
    """Delete a scan and related data"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("DELETE FROM scan_logs WHERE scan_id = ?", (scan_id,))
        await db.execute("DELETE FROM pages WHERE scan_id = ?", (scan_id,))
        await db.execute("DELETE FROM vulnerabilities WHERE scan_id = ?", (scan_id,))
        await db.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
        await db.commit()


# ============ Vulnerability Operations ============

async def add_vulnerability(scan_id: int, vuln: Dict[str, Any]) -> int:
    """Add a vulnerability record"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO vulnerabilities 
            (scan_id, type, severity, location, description, confirmed, payload, evidence)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            scan_id,
            vuln.get('type', ''),
            vuln.get('severity', 'info'),
            vuln.get('location', ''),
            vuln.get('description', ''),
            1 if vuln.get('confirmed', False) else 0,
            vuln.get('payload', ''),
            vuln.get('evidence', '')
        ))
        await db.commit()
        return cursor.lastrowid


async def get_vulnerabilities(scan_id: int) -> List[Dict[str, Any]]:
    """Get vulnerabilities for a scan"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM vulnerabilities WHERE scan_id = ? ORDER BY 
            CASE severity 
                WHEN 'critical' THEN 1 
                WHEN 'high' THEN 2 
                WHEN 'medium' THEN 3 
                WHEN 'low' THEN 4 
                ELSE 5 
            END
        """, (scan_id,)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# ============ Page Operations ============

async def add_page(scan_id: int, page: Dict[str, Any]) -> int:
    """Add a crawled page record"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute("""
            INSERT INTO pages (scan_id, url, title, status_code, links_count, forms_count)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            scan_id,
            page.get('url', ''),
            page.get('title', ''),
            page.get('status_code', 200),
            page.get('links_count', 0),
            page.get('forms_count', 0)
        ))
        await db.commit()
        return cursor.lastrowid


async def get_pages(scan_id: int) -> List[Dict[str, Any]]:
    """Get pages for a scan"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM pages WHERE scan_id = ? ORDER BY created_at", (scan_id,)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# ============ Log Operations ============

async def add_log(scan_id: int, level: str, message: str):
    """Add a scan log entry"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO scan_logs (scan_id, level, message)
            VALUES (?, ?, ?)
        """, (scan_id, level, message))
        await db.commit()


async def get_logs(scan_id: int, limit: int = 100) -> List[Dict[str, Any]]:
    """Get logs for a scan"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT * FROM scan_logs WHERE scan_id = ? 
            ORDER BY created_at DESC LIMIT ?
        """, (scan_id, limit)) as cursor:
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]


# ============ Smart Verification Operations ============

async def get_vulnerability(vuln_id: int) -> Optional[Dict]:
    """Get vulnerability by ID"""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """SELECT v.*, s.target as scan_target
               FROM vulnerabilities v
               JOIN scans s ON v.scan_id = s.id
               WHERE v.id = ?""",
            (vuln_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if row:
                return dict(row)
            return None


async def update_vulnerability_confirmed(vuln_id: int, confirmed: bool, 
                                        verified_payload: str = None,
                                        confidence: float = None):
    """Update vulnerability confirmation status"""
    async with aiosqlite.connect(DB_PATH) as db:
        # 构建更新语句
        updates = ["confirmed = ?"]
        params = [1 if confirmed else 0]
        
        if verified_payload:
            updates.append("payload = ?")
            params.append(verified_payload)
        
        # 如果有置信度，可以添加到evidence字段
        if confidence is not None:
            updates.append("evidence = ?")
            params.append(json.dumps({"confidence": confidence}))
        
        params.append(vuln_id)
        
        await db.execute(
            f"UPDATE vulnerabilities SET {', '.join(updates)} WHERE id = ?",
            params
        )
        await db.commit()
