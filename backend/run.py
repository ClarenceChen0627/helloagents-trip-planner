"""启动脚本"""

import os
import uvicorn
from app.config import get_settings

# 修复：检查 SSL_CERT_FILE 环境变量是否指向一个不存在的文件
# 这在某些 Conda 环境中会发生，导致 httpx/OpenAI 客户端初始化失败
_ssl_cert_file = os.environ.get("SSL_CERT_FILE")
if _ssl_cert_file and not os.path.exists(_ssl_cert_file):
    print(f"⚠️  SSL_CERT_FILE 指向不存在的文件: {_ssl_cert_file}，已自动清除该变量")
    del os.environ["SSL_CERT_FILE"]

if __name__ == "__main__":
    settings = get_settings()
    
    uvicorn.run(
        "app.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,
        log_level=settings.log_level.lower()
    )

