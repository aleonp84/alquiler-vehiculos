<?php
function opciones(array $spec,string $modulo): array {
    if ($spec['type'] === 'select') return $spec['choices'];
    $r = $spec['resource'];
    $f = $modulo === 'alquileres' && $r === 'vehiculos' ? ['disponibles'=>'true'] : [];
    $items = servicio($r)->listar($f);
    if ($modulo === 'alquileres' && $r === 'clientes') $items = array_filter($items,fn($x)=>$x->get('activo',true));
    if ($modulo === 'facturas' && $r === 'alquileres') {
        $ocupados = array_map(fn($x)=>(int)$x->get('alquiler_id'),servicio('facturas')->listar());
        $items = array_filter($items,fn($x)=>!in_array($x->id(),$ocupados,true));
    }
    $out=[];
    foreach($items as $x) $out[$x->id()] = '#'.$x->id().' · '.match($r) {
        'vehiculos'=> $x->get('marca').' '.$x->get('modelo').' '.$x->get('anio').' ('.$x->get('cantidad').' unidades)',
        'clientes'=> $x->get('nombre').' — '.$x->get('identidad'),
        'alquileres'=> $x->get('cliente').' / '.$x->get('vehiculo'),
        'facturas'=> $x->get('numero').' — alquiler #'.$x->get('alquiler_id'),
        default=> $x->get('nombre','')};
    return $out;
}
function datosFormulario(array $fields): array {
    $out=[];
    foreach ($fields as $k=>$s) {
        $t=$s['type']; $label=$s['label'];
        if ($t==='extras') { $a=$_POST[$k]??[]; if (!is_array($a)||count(array_filter($a,'is_string'))!==count($a)) throw new InvalidArgumentException('Extras inválidos.'); $out[$k]=array_values(array_unique($a)); continue; }
        $raw=valorPost($k); $v=$t==='password' ? $raw : trim($raw);
        if ($v==='') { if ($s['optional']??false) continue; throw new InvalidArgumentException($label.' es obligatorio.'); }
        if (isset($s['minlength']) && strlen($v)<$s['minlength']) throw new InvalidArgumentException($label.' es demasiado corto.');
        if ($t==='email' && !filter_var($v,FILTER_VALIDATE_EMAIL)) throw new InvalidArgumentException('Correo inválido.');
        if ($t==='date' && !fechaValida($v)) throw new InvalidArgumentException($label.' no es válida.');
        if ($t==='select' && !array_key_exists($v,$s['choices'])) throw new InvalidArgumentException($label.' inválido.');
        if ($t==='bool') { if (!in_array($v,['0','1'],true)) throw new InvalidArgumentException($label.' inválido.'); $v=$v==='1'; }
        if ($t==='ref'||$t==='number') {
            if ($t==='ref'||($s['integer']??false)) { $v=filter_var($v,FILTER_VALIDATE_INT); if ($v===false) throw new InvalidArgumentException($label.' debe ser entero.'); }
            else { if(!is_numeric($v)||!is_finite((float)$v)) throw new InvalidArgumentException($label.' debe ser numérico.'); $v=(float)$v; }
            if ($v<($s['min']??($t==='ref'?1:0)) || (isset($s['max']) && $v>$s['max'])) throw new InvalidArgumentException($label.' fuera de rango.');
        }
        $out[$k]=$v;
    }
    if(isset($out['fecha_inicio'],$out['fecha_fin'])&&$out['fecha_fin']<$out['fecha_inicio']) throw new InvalidArgumentException('La devolución no puede ser anterior al retiro.');
    return $out;
}
function renderCampo(string $k,array $s,mixed $v,string $m): void {
    $t=$s['type']; $required=empty($s['optional'])?' required':''; $id='f_'.$k;
    echo '<div class="field"><label for="'.e($id).'">'.e($s['label']).($required?' *':'').'</label>';
    if ($t==='extras') {
        echo '<div class="checks">'; foreach(servicio('extras')->listar() as $x) { $key=(string)$x->get('clave'); echo '<label><input type="checkbox" name="extras[]" value="'.e($key).'" '.(in_array($key,is_array($v)?$v:[],true)?'checked':'').'> '.e($x->get('nombre')).' · '.e(dinero($x->get('precio_dia'))).'/día</label>'; } echo '</div>';
    } elseif(in_array($t,['bool','select','ref'],true)) {
        $opts=$t==='bool'?[1=>'Sí',0=>'No']:opciones($s,$m); $val=is_bool($v)?(string)(int)$v:(string)$v;
        echo '<select id="'.e($id).'" name="'.e($k).'"'.$required.'><option value="">'.($required?'Seleccionar…':'Sin asignar').'</option>';
        foreach($opts as $key=>$label) echo '<option value="'.e($key).'" '.((string)$key===$val?'selected':'').'>'.e($label).'</option>'; echo '</select>';
        if(!$opts) echo '<small>No hay registros disponibles para seleccionar.</small>';
    } else {
        echo '<input id="'.e($id).'" name="'.e($k).'" type="'.e($t).'" value="'.e($t==='password'?'':$v).'"'.$required;
        foreach(['min','max','step','minlength'] as $attr) if(isset($s[$attr])) echo ' '.$attr.'="'.e($s[$attr]).'"';
        if($t==='password') echo ' autocomplete="new-password"'; echo '>';
        if($t==='password' && !$required) echo '<small>Dejar vacío para conservar la contraseña.</small>';
    } echo '</div>';
}
