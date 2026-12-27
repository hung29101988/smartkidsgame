import http.server,re
D="./art/"  # 輸出去 art/w-*.svg（其實係 webp，改名搬去 assets/art/）
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(s):
        n=re.sub(r"[^a-z0-9_-]","",s.path.strip("/"))
        b=s.rfile.read(int(s.headers["Content-Length"])); open(D+n+".svg","wb").write(b)
        s.send_response(204); s.send_header("Access-Control-Allow-Origin","*"); s.end_headers()
    def log_message(s,*a): pass
http.server.HTTPServer(("127.0.0.1",8746),H).serve_forever()
