import socket
import threading
import json

class RPCServer:
    def __init__(self, host='127.0.0.1', port=5000):
        self.host = host
        self.port = port
        self.funcs = {}
        self._sock = None
        self._stop = threading.Event()

    def register(self, func, name=None):
        self.funcs[name or func.__name__] = func

    def serve_forever(self):
        self._sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self._sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._sock.bind((self.host, self.port))
        self._sock.listen(5)
        try:
            while not self._stop.is_set():
                conn, addr = self._sock.accept()
                t = threading.Thread(target=self._handle_conn, args=(conn,), daemon=True)
                t.start()
        finally:
            self._sock.close()

    def _handle_conn(self, conn):
        f = conn.makefile(mode='rw')
        while True:
            line = f.readline()
            if not line:
                break
            try:
                req = json.loads(line)
                resp = self._handle_request(req)
            except Exception as e:
                resp = {"id": None, "result": None, "error": str(e)}
            f.write(json.dumps(resp) + "\n")
            f.flush()
        try:
            f.close()
        except Exception:
            pass
        conn.close()

    def _handle_request(self, req):
        req_id = req.get("id")
        method = req.get("method")
        params = req.get("params", [])
        if method not in self.funcs:
            return {"id": req_id, "result": None, "error": f"Unknown method {method}"}
        try:
            result = self.funcs[method](*params)
            return {"id": req_id, "result": result, "error": None}
        except Exception as e:
            return {"id": req_id, "result": None, "error": str(e)}

    def shutdown(self):
        self._stop.set()
        try:
            socket.create_connection((self.host, self.port), timeout=1).close()
        except Exception:
            pass


class RPCClient:
    def __init__(self, host='127.0.0.1', port=5000, persistent=False):
        self.host = host
        self.port = port
        self.persistent = persistent
        self._conn = None
        self._file = None
        if persistent:
            self._connect()

    def _connect(self):
        if self._conn:
            return
        self._conn = socket.create_connection((self.host, self.port))
        self._file = self._conn.makefile(mode='rw')

    def call(self, method, params):
        if not self.persistent:
            conn = socket.create_connection((self.host, self.port))
            f = conn.makefile(mode='rw')
            req = {"id": 1, "method": method, "params": params}
            f.write(json.dumps(req) + "\n")
            f.flush()
            line = f.readline()
            resp = json.loads(line)
            try:
                f.close()
            except Exception:
                pass
            conn.close()
            if resp.get("error"):
                raise RuntimeError(resp["error"])
            return resp.get("result")
        else:
            self._connect()
            req = {"id": 1, "method": method, "params": params}
            self._file.write(json.dumps(req) + "\n")
            self._file.flush()
            line = self._file.readline()
            resp = json.loads(line)
            if resp.get("error"):
                raise RuntimeError(resp["error"])
            return resp.get("result")

    def close(self):
        if self._file:
            try:
                self._file.close()
            except Exception:
                pass
        if self._conn:
            try:
                self._conn.close()
            except Exception:
                pass
        self._file = None
        self._conn = None