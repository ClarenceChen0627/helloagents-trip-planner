"""调试脚本：列出 amap-mcp-server 实际注册的所有工具"""
import os
import asyncio

# 清除无效的 SSL 证书环境变量
_ssl = os.environ.get("SSL_CERT_FILE")
if _ssl and not os.path.exists(_ssl):
    del os.environ["SSL_CERT_FILE"]

# 加载 .env
from dotenv import load_dotenv
load_dotenv()

amap_api_key = os.environ.get("AMAP_API_KEY", "")
print(f"AMAP API Key (前8位): {amap_api_key[:8]}...")

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# uvx 的完整路径
UVX_PATH = r"D:\Anaconda3\envs\trip\Scripts\uvx.exe"

async def list_tools():
    server_params = StdioServerParameters(
        command=UVX_PATH,
        args=["amap-mcp-server"],
        env={"AMAP_MAPS_API_KEY": amap_api_key}
    )
    
    print(f"\n正在启动 MCP 服务器: {UVX_PATH} amap-mcp-server")
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            print("\n" + "=" * 60)
            print(f"✅ 共发现 {len(tools.tools)} 个工具:")
            print("=" * 60)
            for t in tools.tools:
                print(f"\n🔧 工具名: {t.name}")
                print(f"   描述: {t.description}")
                if hasattr(t, 'inputSchema') and t.inputSchema:
                    props = t.inputSchema.get('properties', {})
                    if props:
                        print(f"   参数: {list(props.keys())}")
            print("\n" + "=" * 60)

asyncio.run(list_tools())
