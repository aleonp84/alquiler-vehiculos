"""API de prueba local, exclusivamente para validar el transporte del portal."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit
import json, sys

rows = {
    'usuarios': [{'id':1,'nombre':'Admin Demo','usuario':'admin','rol':'admin','activo':True}],
    'clientes': [{'id':1,'nombre':'Cliente Demo','identidad':'12345','telefono':'99999999','correo':'demo@example.com','activo':True}],
    'vehiculos': [{'id':1,'marca':'Toyota','modelo':'Corolla','anio':2025,'tipo':'Sedan','precio_dia':100,'cantidad':2,'activo':True,'disponible':True}],
    'extras': [{'id':1,'clave':'gps','nombre':'GPS','precio_dia':10}],
    'alquileres': [], 'facturas': [], 'pagos': [], 'compras': []
}
class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        self.send_response(status); self.send_header('Content-Type','application/json'); self.end_headers(); self.wfile.write(json.dumps(data).encode())
    def handle_request(self):
        parts=urlsplit(self.path).path.strip('/').split('/')
        resource=parts[0]; method=self.command
        body=json.loads(self.rfile.read(int(self.headers.get('Content-Length',0))) or '{}')
        if resource=='login':
            if body.get('clave')!='test123': return self.send_json(401,{'detail':'Credenciales incorrectas'})
            user=rows['usuarios'][0] if body.get('usuario')=='admin' else {'id':2,'nombre':'Empleado Demo','usuario':'empleado','rol':'empleado','activo':True}
            return self.send_json(200,{**user,'tipo':'admin'})
        if resource=='cotizacion':
            return self.send_json(200,{'subtotal':100,'impuesto':15,'total':115,'detalle':[{'descripcion':'Alquiler Toyota','cantidad':1,'precio':100,'importe':100}]})
        if resource not in rows: return self.send_json(404,{'detail':'No encontrado'})
        data=rows[resource]
        if len(parts)==3 and resource=='clientes': return self.send_json(200,rows[parts[2]])
        if len(parts)==1:
            if method=='GET': return self.send_json(200,{'impuesto':0.15,'extras':data} if resource=='extras' else data)
            if method=='POST':
                new={**body,'id':max([x['id'] for x in data],default=0)+1}; new.pop('clave',None) if resource in ('usuarios','clientes') else None
                if resource=='alquileres':
                    new.update(cliente='Cliente Demo',vehiculo='Toyota Corolla',dias=1,total=115,estado='activo',precio_dia=100)
                    fac={'id':1,'numero':'F-000001','fecha':'2026-11-30','cliente_id':1,'alquiler_id':new['id'],'subtotal':100,'impuesto':15,'total':115,'detalle':[{'descripcion':'Alquiler Toyota','cantidad':1,'precio':100,'importe':100}],'datos_cliente':rows['clientes'][0]}
                    rows['facturas'].append(fac); new['factura']=fac
                data.append(new); return self.send_json(201,new)
        if len(parts)==2:
            row=next((x for x in data if x['id']==int(parts[1])),None)
            if row is None: return self.send_json(404,{'detail':'No encontrado'})
            if method=='PUT': row.update(body); row.pop('clave',None) if resource in ('usuarios','clientes') else None
            if method=='DELETE': data.remove(row)
            return self.send_json(200,row)
        return self.send_json(405,{'detail':'Método no permitido'})
    do_GET=do_POST=do_PUT=do_DELETE=handle_request
if __name__=='__main__': HTTPServer(('127.0.0.1',int(sys.argv[1]) if len(sys.argv)>1 else 8765),Handler).serve_forever()
