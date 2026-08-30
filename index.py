import os
import sys
import webbrowser
import socketserver
import http.server

# 1. 兼容 PyInstaller 打包后的单文件/文件夹静态资源路径获取
if getattr(sys, 'frozen', False):
    # 如果是打包后的可执行文件，读取临时解压目录或程序所在目录
    BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
else:
    # 如果是直接运行 Python 脚本
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 将工作目录切换至资源根目录
os.chdir(BASE_DIR)

# 设置服务端口
PORT = 26181

# 2. 自定义请求处理类，指定静态资源根目录
class StrictResourceHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    # 屏蔽控制台刷屏的 HTTP 请求日志（如果需要调试可以删掉这几行）
    def log_message(self, format, *args):
        pass

# 3. 继承 TCPServer 并开启端口复用，解决 OSError: [Errno 48] 报错
class ReusableTCPServer(socketserver.TCPServer):
    allow_reuse_address = True

def main():
    url = f"http://127.0.0.1:{PORT}"
    
    try:
        with ReusableTCPServer(("", PORT), StrictResourceHandler) as httpd:
            print("=" * 50)
            print(f" 本地文档服务器已启动: {url}")
            print(" 按 Ctrl+C 或关闭终端窗口以停止运行")
            print("=" * 50)
            
            # 自动在默认浏览器中打开网页
            webbrowser.open(url)
            
            # 持续监听请求
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已成功停止。")
        sys.exit(0)

if __name__ == "__main__":
    main()