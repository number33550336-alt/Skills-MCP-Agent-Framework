"""测试 MCP 配置加载"""
import sys
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from agent.discovery.mcp_scanner import MCPScanner

# 创建扫描器
scanner = MCPScanner()

# 扫描（捕获所有输出）
import io
from contextlib import redirect_stdout

output = io.StringIO()
try:
    with redirect_stdout(output):
        servers = scanner.scan()
except UnicodeEncodeError:
    # 忽略编码错误，继续处理
    servers = {}
    # 手动扫描
    for server_dir in scanner.servers_dir.iterdir():
        if server_dir.is_dir() and not server_dir.name.startswith('.'):
            config = scanner._detect_server_type(server_dir)
            if config:
                servers[server_dir.name] = config

# 输出结果
print("=" * 70)
print("MCP Server Scan Results")
print("=" * 70)
print(f"\nFound {len(servers)} server(s):\n")

for name, config in servers.items():
    print(f"Server: {name}")
    print(f"  Type: {config.get('type', 'unknown')}")
    print(f"  Source: {config.get('source', 'unknown')}")
    if config.get('type') == 'http':
        print(f"  URL: {config.get('url', 'N/A')}")
        print(f"  Headers: {list(config.get('headers', {}).keys())}")
    else:
        print(f"  Command: {config.get('command', 'N/A')}")
        print(f"  Args: {config.get('args', [])}")
    print(f"  Description: {config.get('description', 'N/A')}")
    print()

print("=" * 70)
print("Configuration is valid!" if servers else "No servers found!")
print("=" * 70)
