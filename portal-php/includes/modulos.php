<?php
// Especificaciones de formulario según app/esquemas.py del backend.
function campo(string $label, string $type='text', array $opts=[]): array { return ['label'=>$label,'type'=>$type]+$opts; }
$txt = fn($label,$min=1) => campo($label,'text',['minlength'=>$min]);
$int = fn($label,$min=1,$max=null) => campo($label,'number',['integer'=>true,'min'=>$min,'max'=>$max]);
$num = fn($label,$min=0) => campo($label,'number',['min'=>$min,'step'=>'0.01']);
$sel = fn($label,$choices,$default=null) => campo($label,'select',['choices'=>array_combine($choices,$choices),'default'=>$default]);
$ref = fn($label,$resource,$optional=false) => campo($label,'ref',['resource'=>$resource,'optional'=>$optional]);
$bool = campo('Activo','bool',['default'=>true]);
$pass = campo('Contraseña','password',['minlength'=>4]);
$roles = $sel('Rol',['admin','empleado'],'empleado');
$metodo = $sel('Método de pago',['efectivo','tarjeta','transferencia'],'efectivo');
$estado = $sel('Estado',['activo','finalizado','cancelado'],'activo');
$estadoPago = $sel('Estado',['aprobado','pendiente','anulado'],'aprobado');
$fecha = campo('Fecha','date');
$u=['nombre'=>$txt('Nombre',2),'usuario'=>$txt('Usuario',3),'clave'=>$pass,'rol'=>$roles,'activo'=>$bool];
$c=['nombre'=>$txt('Nombre',2),'identidad'=>$txt('Identidad',5),'telefono'=>$txt('Teléfono',4),'correo'=>campo('Correo','email'),'clave'=>$pass];
$v=['marca'=>$txt('Marca'),'modelo'=>$txt('Modelo'),'anio'=>$int('Año',1990,2100),'tipo'=>$txt('Tipo'),'precio_dia'=>$num('Precio por día',0.01),'cantidad'=>$int('Unidades',0)+['default'=>0],'activo'=>$bool];
$x=['clave'=>$txt('Clave del extra'),'nombre'=>$txt('Nombre'),'precio_dia'=>$num('Precio por día')];
$p=['alquiler_id'=>$ref('Alquiler','alquileres'),'factura_id'=>$ref('Factura','facturas',true),'monto'=>$num('Monto',0.01),'metodo'=>$metodo,'estado'=>$estadoPago];
$b=['vehiculo_id'=>$ref('Vehículo','vehiculos'),'cantidad'=>$int('Unidades'),'costo_unitario'=>$num('Costo unitario'),'proveedor'=>$txt('Proveedor'),'fecha'=>campo('Fecha','date',['optional'=>true,'default'=>date('Y-m-d')])];
$modulos=[
 'usuarios'=>['title'=>'Usuarios','singular'=>'usuario','desc'=>'Cuentas del personal y permisos de acceso.','cols'=>['id','nombre','usuario','rol','activo'],'create'=>$u,'edit'=>array_replace($u,['clave'=>$pass+['optional'=>true]])],
 'clientes'=>['title'=>'Clientes','singular'=>'cliente','desc'=>'Registro y seguimiento de clientes.','cols'=>['id','nombre','identidad','telefono','correo','activo'],'create'=>$c,'edit'=>array_replace($c,['clave'=>$pass+['optional'=>true],'activo'=>$bool])],
 'vehiculos'=>['title'=>'Flota vehicular','singular'=>'vehículo','desc'=>'Catálogo, tarifas y disponibilidad de unidades.','cols'=>['id','marca','modelo','anio','tipo','precio_dia','cantidad','activo','disponible'],'create'=>$v,'edit'=>$v],
 'alquileres'=>['title'=>'Alquileres','singular'=>'alquiler','desc'=>'Reservas, devoluciones y cancelaciones.','cols'=>['id','cliente','vehiculo','fecha_inicio','fecha_fin','dias','total','estado'],'create'=>['cliente_id'=>$ref('Cliente','clientes'),'vehiculo_id'=>$ref('Vehículo disponible','vehiculos'),'fecha_inicio'=>campo('Fecha de retiro','date'),'fecha_fin'=>campo('Fecha de devolución','date'),'extras'=>campo('Servicios adicionales','extras',['optional'=>true]),'metodo_pago'=>$metodo],'edit'=>['estado'=>$estado]],
 'facturas'=>['title'=>'Facturas','singular'=>'factura','desc'=>'Documentos emitidos por FastAPI.','cols'=>['id','numero','fecha','cliente_id','alquiler_id','subtotal','impuesto','total'],'create'=>['alquiler_id'=>$ref('Alquiler sin factura','alquileres')],'edit'=>['fecha'=>$fecha]],
 'pagos'=>['title'=>'Pagos','singular'=>'pago','desc'=>'Registro de pagos simulados.','cols'=>['id','alquiler_id','factura_id','monto','metodo','estado'],'create'=>$p,'edit'=>array_intersect_key($p,array_flip(['monto','metodo','estado']))],
 'compras'=>['title'=>'Compras e inventario','singular'=>'compra','desc'=>'Adquisición de unidades y movimiento de existencias.','cols'=>['id','vehiculo','cantidad','costo_unitario','proveedor','fecha','total'],'create'=>$b,'edit'=>array_intersect_key($b,array_flip(['costo_unitario','proveedor','fecha']))],
 'extras'=>['title'=>'Servicios adicionales','singular'=>'extra','desc'=>'Complementos y sus tarifas diarias.','cols'=>['id','clave','nombre','precio_dia'],'create'=>$x,'edit'=>$x],
];
$labels=['id'=>'ID','anio'=>'Año','precio_dia'=>'Precio/día','fecha_inicio'=>'Retiro','fecha_fin'=>'Devolución','dias'=>'Días','telefono'=>'Teléfono','numero'=>'Número','cliente_id'=>'ID cliente','alquiler_id'=>'ID alquiler','factura_id'=>'ID factura','vehiculo_id'=>'ID vehículo','vehiculo'=>'Vehículo','costo_unitario'=>'Costo unitario','metodo'=>'Método','impuesto'=>'ISV','clave'=>'Clave'];
function etiqueta(string $c): string { global $labels; return $labels[$c] ?? ucfirst(str_replace('_',' ',$c)); }
