import os
import sys
import webbrowser
import socketserver
import http.server


if getattr(sys, 'frozen', False):
    BASE_DIR = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))


os.chdir(BASE_DIR)


PORT = 26181


class StrictResourceHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def log_message(self, format, *args):
        pass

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
            
            webbrowser.open(url)
            
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已成功停止。")
        sys.exit(0)

if __name__ == "__main__":
    main()