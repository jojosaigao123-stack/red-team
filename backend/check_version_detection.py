"""
检查版本检测功能
"""

import asyncio
import sys
sys.path.insert(0, '.')

from host_scanner.service_detector import get_service_detector

async def test_ftp_version():
    """测试FTP版本检测"""
    print("=" * 50)
    print("测试 FTP 版本检测")
    print("=" * 50)
    
    detector = get_service_detector()
    
    # 测试端口21
    target = "10.129.100.28"  # HTB IP
    port = 21
    
    print(f"\n目标: {target}:{port}")
    print("正在检测服务版本...")
    
    try:
        services = await detector.detect_all_services(target, [port])
        
        if services:
            for service in services:
                print(f"\n✅ 检测成功:")
                print(f"  端口: {service.port}")
                print(f"  服务名: {service.service_name}")
                print(f"  版本: {service.version}")
                print(f"  产品: {service.product}")
                print(f"  Banner: {service.banner}")
                print(f"  额外信息: {service.extra_info}")
        else:
            print("\n❌ 未检测到服务信息")
            
            # 尝试banner抓取
            print("\n尝试banner抓取...")
            banner = await detector.get_banner(target, port)
            if banner:
                print(f"Banner: {banner}")
            else:
                print("Banner抓取失败")
                
    except Exception as e:
        print(f"\n❌ 检测失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_ftp_version())
