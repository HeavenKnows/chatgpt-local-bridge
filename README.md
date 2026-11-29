# ChatGPT Local Bridge

v0.1.0 开发原型，非 OpenAI 官方产品。无需服务器、模型 API key 或云端文件服务。

## 安装（尚未实机验证）

1. 下载仓库 ZIP 并解压到固定目录，安装 Python 3.12 或更新版本。
2. 打开 Chrome 的 chrome://extensions 或 Edge 的 edge://extensions，启用开发者模式，加载 extension 文件夹，复制扩展 ID。
3. 创建专用测试工作区，不要选择整个磁盘或用户主目录。
4. 在源码目录运行：

Windows PowerShell:
```powershell
py -3 install.py --extension-id YOUR_ID --workspace "D:\BridgeTest" --browser chrome
```

macOS Terminal:
```bash
mkdir -p "$HOME/BridgeTest"
python3 install.py --extension-id YOUR_ID --workspace "$HOME/BridgeTest" --browser chrome
```

Edge 使用 --browser edge。点击扩展图标打开侧边栏。刷新文件列表，选择文件读取；主动复制到 ChatGPT 对话。将 ChatGPT 回答复制到侧边栏文本框，输入相对路径并确认保存。覆盖文件前先读取。

## 限制

仅支持 UTF-8 文本，单文件 500 KB；列表最多 1000 条。无模型原生工具调用、自动抓取、自动写入、Diff、恢复界面或二进制文档支持。备份存于 ~/.chatgpt-local-bridge/backups。安装脚本与浏览器通信尚未在 Windows/macOS 上验证。请只使用非敏感测试数据；路径限制不是针对恶意本地进程的安全沙箱。不要将本地数据提交至公开仓库。
