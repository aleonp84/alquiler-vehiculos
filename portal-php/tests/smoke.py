"""Prueba HTTP sin dependencias externas. Inicia una API simulada y PHP localmente."""
import os, subprocess, sys, time, re, urllib.request, urllib.parse, http.cookiejar, socket
from pathlib import Path
root=Path(__file__).resolve().parent.parent
def free_port():
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0)); return sock.getsockname()[1]
api_port=free_port(); php_port=free_port()
while php_port==api_port: php_port=free_port()
mock=subprocess.Popen([sys.executable,str(root/'tests/mock_api.py'),str(api_port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
php=subprocess.Popen(['php','-S',f'127.0.0.1:{php_port}','-t',str(root)],env={**os.environ,'API_BASE_URL':f'http://127.0.0.1:{api_port}'},stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
base=f'http://127.0.0.1:{php_port}/index.php'
opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(query=''):
    with opener.open(base+query,timeout=10) as r: return r.read().decode()
def post(query,html,**fields):
    csrf=re.search(r'name="csrf" value="([a-f0-9]+)"',html).group(1)
    with opener.open(base+query,urllib.parse.urlencode({'csrf':csrf,**fields},doseq=True).encode(),timeout=10) as r: return r.read().decode()
try:
    for port in (api_port,php_port):
        for attempt in range(50):
            try:
                with socket.create_connection(('127.0.0.1',port),timeout=.2): break
            except OSError: time.sleep(.1)
        else: raise RuntimeError(f'Servidor no disponible en {port}')
    html=get(); assert 'Inicia sesión' in html
    html=post('',html,action='login',usuario='admin',clave='incorrecta'); assert 'Credenciales incorrectas' in html,html
    html=post('',html,action='login',usuario='admin',clave='test123'); assert 'Resumen de operaciones' in html
    for m in ['usuarios','clientes','vehiculos','alquileres','facturas','pagos','compras','extras']:
        for a in ['listar','crear']:
            page=get(f'?m={m}&a={a}'); assert 'Fatal error' not in page and 'class="alert error"' not in page,(m,a)
    html=get('?m=usuarios&a=crear'); html=post('?m=usuarios&a=crear',html,nombre='Prueba PHP',usuario='prueba',clave='1234',rol='empleado',activo='1'); assert 'Registro creado' in html and 'Prueba PHP' in html
    html=get('?m=usuarios&a=editar&id=2'); html=post('?m=usuarios&a=editar&id=2',html,nombre='Editado PHP',usuario='prueba',clave='',rol='empleado',activo='1'); assert 'Registro actualizado' in html and 'Editado PHP' in html
    html=get('?m=usuarios'); html=post('?m=usuarios&a=eliminar&id=2',html); assert 'Registro eliminado' in html and 'Editado PHP' not in html
    html=get('?m=alquileres&a=crear'); fields=dict(cliente_id='1',vehiculo_id='1',fecha_inicio='2026-11-30',fecha_fin='2026-11-30',metodo_pago='efectivo')
    html=post('?m=alquileres&a=crear',html,action='cotizar',**fields); assert 'Cotización de FastAPI' in html and '115.00' in html
    html=post('?m=alquileres&a=crear',html,action='guardar',**fields); assert 'F-000001' in html and 'Imprimir factura' in html
    html=get('?m=facturas&a=editar&id=1'); html=post('?m=facturas&a=editar&id=1',html,fecha='2026-12-01'); assert '2026-12-01' in html,html
    html=post('',html,action='logout'); assert 'Inicia sesión' in html
    html=post('',html,action='login',usuario='empleado',clave='test123'); assert 'Resumen de operaciones' in html
    assert 'No tienes acceso' in get('?m=usuarios')
    print('OK: login, rechazo de credenciales, 8 módulos (listado y creación), CRUD usuarios, cotización, reserva, factura, logout y restricción de rol.')
finally:
    mock.terminate(); php.terminate(); mock.wait(); php.wait()
