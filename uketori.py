import http.server
import socketserver
from urllib.parse import urlparse, parse_qs

PORT = 8000  
REDIRECT_PATH = "/callback" 

class OAuthCallbackHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path == REDIRECT_PATH:
            query_params = parse_qs(parsed_url.query)
            auth_code = query_params.get("code", [None])[0]

            if auth_code:
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()

                message = f"""
                <html>
                  <body>
                    <h1>Authorization Code を受け取りました</h1>
                    <p>コード:</p>
                    <code>{auth_code}</code>
                  </body>
                </html>
                """
                self.wfile.write(message.encode("utf-8"))

                print(f"Authorization Code: {auth_code}")

            else:
                self.send_error(400, "No 'code' parameter found in query.")
        else:
            self.send_error(404, f"Path {parsed_url.path} not found.")

def run_local_server():
    with socketserver.TCPServer(("localhost", PORT), OAuthCallbackHandler) as httpd:
        print(f"ローカルサーバーを起動: http://localhost:{PORT}{REDIRECT_PATH}")
        httpd.serve_forever()

if __name__ == "__main__":
    run_local_server()
py