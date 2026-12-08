#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Xsto.r8 — متجر إلكتروني كامل (خادم + SQLite + لوحة تحكم). بدون مكتبات خارجية — Python 3.9+.
التشغيل:   python3 server.py

الملفات: xs_core → xs_db → xs_shop → xs_mail → xs_ops → xs_member → xs_admin → xs_http → server (كلها بنفس المجلد).
"""
from xs_http import *  # noqa


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True
    request_queue_size = 256
    _busy = 0
    _busy_lock = threading.Lock()
    MAX_BUSY = int(os.environ.get("MAX_CONNECTIONS", "600"))

    def process_request(self, request, client_address):
        with self._busy_lock:
            if self._busy >= self.MAX_BUSY:
                try:
                    request.sendall(b"HTTP/1.1 503 Service Unavailable\r\nRetry-After: 3\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                except OSError:
                    pass
                return self.shutdown_request(request)
            self._busy += 1
        super().process_request(request, client_address)

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            with self._busy_lock:
                self._busy -= 1


def main():
    import signal
    init_db()
    threading.Thread(target=backup_loop, daemon=True).start()
    srv = Server((HOST, PORT), Handler)

    def _stop(*_):
        threading.Thread(target=srv.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, _stop)
    print("Xsto.r8 store running on http://%s:%d   (admin: /admin)   data: %s" % ("localhost" if HOST == "0.0.0.0" else HOST, PORT, DATA), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()


if __name__ == "__main__":
    main()
