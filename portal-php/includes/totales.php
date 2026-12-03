<?php
function renderTotales(array $data): void { ?>
<div class="table-wrap"><table><thead><tr><th>Descripción</th><th>Cantidad</th><th>Precio</th><th>Importe</th></tr></thead><tbody><?php foreach($data['detalle']??[] as $row): ?><tr><td><?= e($row['descripcion']??'') ?></td><td><?= e($row['cantidad']??'') ?></td><td><?= e(dinero($row['precio']??0)) ?></td><td><?= e(dinero($row['importe']??0)) ?></td></tr><?php endforeach; ?></tbody></table></div><dl class="totals"><?php foreach(['subtotal'=>'Subtotal','impuesto'=>'ISV','total'=>'Total'] as $k=>$v): ?><div><dt><?= e($v) ?></dt><dd><?= e(dinero($data[$k]??0)) ?></dd></div><?php endforeach; ?></dl>
<?php }
