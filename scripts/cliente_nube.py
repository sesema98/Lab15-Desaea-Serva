"""Cliente HTTPS para Render; no inicia ni detiene procesos .NET locales."""
import io
import json
from http.server import ThreadingHTTPServer
import cliente_http as cliente

class NubeHandler(cliente.Handler):
    def do_GET(self):
        if self.path == '/':
            page = cliente.HTML.replace('<option value="local">Local · 5210</option>', '')
            page = page.replace('Cliente HTTP del laboratorio 15', 'Pruebas HTTPS en nube del laboratorio 15')
            page = page.replace('<div id="local-controls"', '<div hidden id="local-controls"')
            self.reply(page.encode(), 'text/html; charset=utf-8')
        elif self.path.startswith('/results?environment=nube'):
            super().do_GET()
        else:
            self.send_error(404)

    def do_POST(self):
        size = int(self.headers.get('Content-Length', '0'))
        if size > 4096:
            return self.send_error(413)
        body = self.rfile.read(size)
        try:
            request = json.loads(body)
            if request.get('environment') != 'nube' or request.get('action') not in ['suite', 'failure']:
                return self.send_error(403)
        except (ValueError, TypeError):
            return self.send_error(400)
        self.rfile = io.BytesIO(body)
        super().do_POST()

if __name__ == '__main__':
    print('Cliente de NUBE: http://localhost:8768', flush=True)
    print('Mantén esta terminal abierta mientras grabas. Ctrl+C cierra el cliente.', flush=True)
    try:
        ThreadingHTTPServer(('127.0.0.1', 8768), NubeHandler).serve_forever()
    except KeyboardInterrupt:
        print('Cliente HTTPS cerrado.', flush=True)
