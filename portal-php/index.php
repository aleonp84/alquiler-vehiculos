<?php
declare(strict_types=1);
require __DIR__.'/includes/bootstrap.php';
require __DIR__.'/includes/formularios.php';
$m=is_string($_GET['m']??null)?$_GET['m']:'inicio';
$a=is_string($_GET['a']??null)?$_GET['a']:'listar';
$id=filter_var($_GET['id']??0,FILTER_VALIDATE_INT)?:0;
$error=''; $cotizacion=null; $values=[]; $item=null; $filas=[]; $historial=[];
if($_SERVER['REQUEST_METHOD']==='POST') {
    comprobarCsrf();
    if(valorPost('action')==='logout') { $_SESSION=[]; session_regenerate_id(true); ir('index.php'); }
    if(!sesion()) {
        try {
            if(valorPost('action')!=='login') throw new InvalidArgumentException('Acción inválida.');
            $usuario=trim(valorPost('usuario')); $clave=valorPost('clave');
            if($usuario===''||$clave==='') throw new InvalidArgumentException('Completa tus credenciales.');
            $cuenta=(new AuthService($api))->ingresar($usuario,$clave);
            session_regenerate_id(true); $_SESSION=['cuenta'=>$cuenta]; flash('success','Bienvenido al portal administrativo.'); ir(url());
        } catch(ApiException|InvalidArgumentException $ex) { $error=$ex->getMessage(); }
    }
}
if(!sesion()) { $titulo='Iniciar sesión'; require __DIR__.'/includes/header.php'; ?>
<section class="login-card"><div class="brand login-brand"><span class="mark">R</span><span>RentaCar<small>PORTAL ADMINISTRATIVO</small></span></div><h1>Inicia sesión</h1><p class="muted">Acceso para administradores y empleados.</p><form method="post" action="index.php"><?php token(); ?><input type="hidden" name="action" value="login"><div class="field"><label for="usuario">Usuario</label><input id="usuario" name="usuario" autocomplete="username" required value="<?= e(valorPost('usuario')) ?>"></div><div class="field"><label for="clave">Contraseña</label><input id="clave" name="clave" type="password" autocomplete="current-password" required></div><button class="btn primary wide">Ingresar</button></form><p class="login-foot">Sistema de alquiler de vehículos · FastAPI + PHP</p></section>
<?php require __DIR__.'/includes/footer.php'; exit; }
if($m!=='inicio'&&(!isset($modulos[$m])||!permitido($m))) { flash('error','No tienes acceso a ese módulo.'); ir(url()); }
if(!in_array($a,['listar','crear','editar','ver','eliminar'],true)) ir(url($m));
if($m==='inicio') {
    $titulo='Inicio'; $stats=[]; $recientes=[]; $avisos=[];
    foreach(['vehiculos','clientes','alquileres','pagos'] as $r) {
        try { $stats[$r]=servicio($r)->listar(); } catch(ApiException $ex) { $stats[$r]=null; $avisos[]=$modulos[$r]['title'].': '.$ex->getMessage(); }
    }
    $veh=$stats['vehiculos']; $alq=$stats['alquileres']; $pag=$stats['pagos']; $cli=$stats['clientes'];
    $cards=[['Vehículos registrados',$veh===null?'—':count($veh),'vehiculos','Modelos en catálogo'],['Unidades disponibles',$veh===null?'—':sumar(array_filter($veh,fn($x)=>$x->get('disponible',false)),'cantidad'),'vehiculos','Existencias activas'],['Alquileres activos',$alq===null?'—':contar($alq,fn($x)=>$x->get('estado')==='activo'),'alquileres','En curso'],['Clientes',$cli===null?'—':count($cli),'clientes','Cuentas registradas'],['Pagos aprobados',$pag===null?'—':dinero(sumar(array_filter($pag,fn($x)=>$x->get('estado')==='aprobado'),'monto')),'pagos','Importe acumulado']];
    if($alq!==null) { usort($alq,fn($a,$b)=>$b->id()<=>$a->id()); $recientes=array_slice($alq,0,6); }
    require __DIR__.'/includes/header.php'; ?>
    <div class="page-title"><div><p class="eyebrow">PANEL DE CONTROL</p><h1>Resumen de operaciones</h1><p>Consulta la actividad actual del negocio.</p></div><a class="btn primary" href="<?= e(url('alquileres','crear')) ?>">+ Nuevo alquiler</a></div>
    <?php if($avisos): ?><div class="alert error"><?= e(implode(' · ',$avisos)) ?></div><?php endif; ?>
    <div class="metrics"><?php foreach($cards as [$label,$value,$r,$desc]): ?><a class="metric" href="<?= e(url($r)) ?>"><span><?= e($label) ?></span><strong><?= e($value) ?></strong><small><?= e($desc) ?></small></a><?php endforeach; ?></div>
    <section class="card"><div class="section-head"><h2>Alquileres recientes</h2><a href="<?= e(url('alquileres')) ?>">Ver todos</a></div><?php if($recientes): ?><div class="table-wrap"><table><thead><tr><th>ID</th><th>Cliente</th><th>Vehículo</th><th>Estado</th><th>Total</th></tr></thead><tbody><?php foreach($recientes as $x): ?><tr><td><a href="<?= e(url('alquileres','ver',$x->id())) ?>">#<?= $x->id() ?></a></td><?php foreach(['cliente','vehiculo','estado','total'] as $c): ?><td><?= e(mostrar($c,$x->get($c))) ?></td><?php endforeach; ?></tr><?php endforeach; ?></tbody></table></div><?php else: ?><p class="empty"><?= $stats['alquileres']===null?'No se pudo consultar.':'No hay alquileres registrados.' ?></p><?php endif; ?></section>
    <?php require __DIR__.'/includes/footer.php'; exit;
}
$mod=$modulos[$m]; $svc=servicio($m); $titulo=$mod['title'];
if(in_array($a,['editar','ver','eliminar'],true)&&$id<=0) { flash('error','Identificador inválido.'); ir(url($m)); }
$fields=$a==='editar'?$mod['edit']:$mod['create'];
try {
    if($_SERVER['REQUEST_METHOD']==='POST') {
        if($a==='eliminar') { $svc->eliminar($id); flash('success','Registro eliminado.'); ir(url($m)); }
        if(in_array($a,['crear','editar'],true)) {
            $values=$_POST; unset($values['clave']);
            // La clave de un extra no es contraseña y puede recuperarse al validar.
            if($m==='extras') $values['clave']=valorPost('clave');
            $payload=datosFormulario($fields);
            if($m==='alquileres'&&$a==='crear'&&valorPost('action')==='cotizar') {
                $cotizacion=$api->request('POST','/cotizacion',array_intersect_key($payload,array_flip(['vehiculo_id','fecha_inicio','fecha_fin','extras'])));
            } else {
                if($a==='crear') { $nuevo=$svc->crear($payload); flash('success','Registro creado correctamente.'); $factura=$nuevo->get('factura'); if($m==='alquileres'&&is_array($factura)&&!empty($factura['id'])) ir(url('facturas','ver',(int)$factura['id'])); ir($nuevo->id()>0?url($m,'ver',$nuevo->id()):url($m)); }
                $svc->actualizar($id,$payload); flash('success','Registro actualizado.'); ir(url($m,'ver',$id));
            }
        }
    }
    if($a==='listar') {
        $f=[];
        if($m==='vehiculos') { if(is_string($_GET['marca']??null)&&trim($_GET['marca'])!=='') $f['marca']=trim($_GET['marca']); if(!empty($_GET['anio'])) { $year=filter_var($_GET['anio'],FILTER_VALIDATE_INT); if($year===false||$year<1990||$year>2100) throw new InvalidArgumentException('Año inválido.'); $f['anio']=$year; } if(($_GET['disponibles']??'')==='1') $f['disponibles']='true'; }
        if($m==='alquileres'&&in_array($_GET['estado']??'',['activo','finalizado','cancelado'],true)) $f['estado']=$_GET['estado'];
        $q=is_string($_GET['q']??null)?$_GET['q']:'';
        $filas=buscar($svc->listar($f),$q,$mod['cols']);
    } elseif($a==='ver'||$a==='editar') {
        $item=$svc->obtener($id);
        if($a==='editar'&&$_SERVER['REQUEST_METHOD']!=='POST') $values=$item->toArray();
        if($a==='ver'&&$m==='clientes') foreach(['alquileres','facturas'] as $r) $historial[$r]=$api->request('GET','/clientes/'.$id.'/'.$r);
    }
} catch(ApiException|InvalidArgumentException $ex) { $error=$ex->getMessage(); if($a==='eliminar') { flash('error',$error); ir(url($m)); } }
if($a==='eliminar') ir(url($m));
// Precargar las opciones antes de mostrar el formulario; si falla no se habilita guardar.
$formReady=true; $formHtml='';
if(in_array($a,['crear','editar'],true)) {
    if($a==='editar'&&!$item&&$_SERVER['REQUEST_METHOD']!=='POST') $formReady=false;
    else { ob_start(); try { foreach($fields as $k=>$spec) renderCampo($k,$spec,$values[$k]??($spec['default']??''),$m); } catch(ApiException $ex) { $error=$ex->getMessage(); $formReady=false; } $formHtml=ob_get_clean(); }
}
require __DIR__.'/includes/header.php'; ?>
<div class="page-title"><div><p class="eyebrow">GESTIÓN ADMINISTRATIVA</p><h1><?= e(match($a){'crear'=>'Nuevo / nueva '.$mod['singular'],'editar'=>'Editar '.$mod['singular'],'ver'=>'Detalle · '.$mod['singular'],default=>$titulo}) ?></h1><p><?= e($mod['desc']) ?></p></div><?php if($a==='listar'): ?><a class="btn primary" href="<?= e(url($m,'crear')) ?>">+ Crear registro</a><?php else: ?><a class="btn" href="<?= e(url($m)) ?>">← Volver al listado</a><?php endif; ?></div>
<?php if($a==='listar'): ?>
<section class="card"><form class="filters" method="get"><input type="hidden" name="m" value="<?= e($m) ?>"><div class="field grow"><label for="q">Buscar</label><input id="q" name="q" placeholder="Buscar en el listado" value="<?= e($_GET['q']??'') ?>"></div>
<?php if($m==='vehiculos'): ?><div class="field"><label for="marca">Marca</label><input id="marca" name="marca" value="<?= e($_GET['marca']??'') ?>"></div><div class="field"><label for="anio">Año</label><input id="anio" name="anio" type="number" min="1990" max="2100" value="<?= e($_GET['anio']??'') ?>"></div><label class="check-inline"><input name="disponibles" type="checkbox" value="1" <?= ($_GET['disponibles']??'')==='1'?'checked':'' ?>> Solo disponibles</label><?php endif; ?>
<?php if($m==='alquileres'): ?><div class="field"><label for="estado">Estado</label><select id="estado" name="estado"><option value="">Todos</option><?php foreach(['activo','finalizado','cancelado'] as $s): ?><option <?= ($_GET['estado']??'')===$s?'selected':'' ?>><?= e($s) ?></option><?php endforeach; ?></select></div><?php endif; ?><button class="btn">Filtrar</button><a class="btn" href="<?= e(url($m)) ?>">Limpiar</a></form>
<div class="section-head"><h2>Registros</h2><span class="muted"><?= $error?'Consulta no completada':count($filas).' encontrados' ?></span></div>
<?php if($filas): ?><div class="table-wrap"><table><thead><tr><?php foreach($mod['cols'] as $c): ?><th><?= e(etiqueta($c)) ?></th><?php endforeach; ?><th>Acciones</th></tr></thead><tbody><?php foreach($filas as $x): ?><tr><?php foreach($mod['cols'] as $c): $v=$x->get($c); ?><td><?php if(in_array($c,['estado','activo','disponible'],true)): ?><span class="status <?= in_array($v,[true,'activo','aprobado'],true)?'good':(in_array($v,[false,'cancelado','anulado'],true)?'bad':'neutral') ?>"><?= e(mostrar($c,$v)) ?></span><?php else: ?><?= e(mostrar($c,$v)) ?><?php endif; ?></td><?php endforeach; ?><td><div class="actions"><a class="btn btn-small" href="<?= e(url($m,'ver',$x->id())) ?>">Ver</a><a class="btn btn-small" href="<?= e(url($m,'editar',$x->id())) ?>">Editar</a><form method="post" action="<?= e(url($m,'eliminar',$x->id())) ?>" data-confirm="¿Eliminar este registro? La API puede afectar registros relacionados e inventario."><?php token(); ?><button class="btn btn-small danger">Eliminar</button></form></div></td></tr><?php endforeach; ?></tbody></table></div><?php else: ?><div class="empty"><?= $error?'No se pudo cargar la información.':'No hay registros que coincidan.' ?></div><?php endif; ?></section>
<?php elseif(in_array($a,['crear','editar'],true)): ?>
<section class="card form-card"><h2><?= $a==='crear'?'Datos del registro':'Actualizar datos' ?></h2><p class="muted form-note">Los campos marcados con * son obligatorios. Los cambios se envían a FastAPI.</p><?php if($formReady): ?><form method="post" action="<?= e(url($m,$a,$id)) ?>"><?php token(); ?><div class="form-grid"><?= $formHtml ?></div><?php if($m==='alquileres'&&$a==='crear'): ?><p class="muted">El backend genera la factura y el pago simulado, y descuenta una unidad del inventario.</p><?php endif; ?><div class="actions form-actions"><?php if($m==='alquileres'&&$a==='crear'): ?><button class="btn" name="action" value="cotizar">Consultar cotización</button><?php endif; ?><button class="btn primary" name="action" value="guardar">Guardar</button><a class="btn" href="<?= e(url($m)) ?>">Cancelar</a></div></form><?php else: ?><p>No se puede mostrar el formulario. Verifica la conexión.</p><?php endif; ?></section>
<?php if(is_array($cotizacion)): ?><section class="card"><h2>Cotización de FastAPI</h2><?php require __DIR__.'/includes/totales.php'; renderTotales($cotizacion); ?><p class="muted">Esta consulta no reserva el vehículo. El importe se recalcula al guardar.</p></section><?php endif; ?>
<?php elseif($a==='ver'&&$item): ?>
<section class="card"><div class="section-head"><h2><?= $m==='facturas'?e($item->get('numero')):'Registro #'.$id ?></h2><div class="actions"><a class="btn" href="<?= e(url($m,'editar',$id)) ?>">Editar</a><?php if($m==='facturas'): ?><button class="btn primary" data-print>Imprimir factura</button><?php endif; ?></div></div><dl class="details"><?php foreach(array_unique(array_merge($mod['cols'],$m==='alquileres'?['extras','precio_dia']:[])) as $c): ?><div><dt><?= e(etiqueta($c)) ?></dt><dd><?= e(mostrar($c,$item->get($c))) ?></dd></div><?php endforeach; ?></dl>
<?php if($m==='facturas'): $dc=$item->get('datos_cliente',[]); ?><h2>Datos del cliente</h2><dl class="details"><?php foreach(['nombre','identidad','telefono','correo'] as $c): ?><div><dt><?= e(etiqueta($c)) ?></dt><dd><?= e($dc[$c]??'—') ?></dd></div><?php endforeach; ?></dl><?php require __DIR__.'/includes/totales.php'; renderTotales($item->toArray()); ?><?php endif; ?></section>
<?php foreach($historial as $r=>$list): ?><section class="card"><h2><?= e($modulos[$r]['title']) ?> del cliente</h2><?php if(!$list): ?><p class="empty">Sin registros.</p><?php else: ?><div class="table-wrap"><table><thead><tr><th>ID</th><th><?= $r==='facturas'?'Número':'Vehículo' ?></th><th>Total</th><th>Detalle</th></tr></thead><tbody><?php foreach($list as $row): ?><tr><td><?= e($row['id']) ?></td><td><?= e($row[$r==='facturas'?'numero':'vehiculo']??'') ?></td><td><?= e(dinero($row['total']??0)) ?></td><td><a href="<?= e(url($r,'ver',(int)$row['id'])) ?>">Ver</a></td></tr><?php endforeach; ?></tbody></table></div><?php endif; ?></section><?php endforeach; ?>
<?php endif; require __DIR__.'/includes/footer.php'; ?>
