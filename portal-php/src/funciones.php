<?php
declare(strict_types=1);
function buscar(array $filas, string $q, array $campos): array {
    $q = strtolower(trim($q));
    return array_values(array_filter($filas, fn(Entidad $e): bool => $q === '' || str_contains(strtolower(implode(' ', array_map(fn($c) => (string)$e->get($c,''), $campos))), $q)));
}
function sumar(array $filas, string $campo): float { return array_reduce($filas, fn(float $s, Entidad $e): float => $s + (float)$e->get($campo,0), 0.0); }
function contar(array $filas, callable $predicado): int { return count(array_filter($filas,$predicado)); }
function fechaValida(string $s): bool { $d = DateTimeImmutable::createFromFormat('!Y-m-d',$s); return $d !== false && $d->format('Y-m-d') === $s; }
function e(mixed $v): string { return htmlspecialchars(is_scalar($v) ? (string)$v : '', ENT_QUOTES | ENT_SUBSTITUTE, 'UTF-8'); }
function dinero(mixed $v): string { return number_format((float)$v,2,'.',','); }
function mostrar(string $campo, mixed $v): string {
    if ($v === null) return '—';
    if (is_bool($v)) return $v ? 'Sí' : 'No';
    if (in_array($campo,['precio_dia','total','monto','costo_unitario','subtotal','impuesto','precio','importe'],true)) return dinero($v);
    if (is_array($v)) return implode(', ',array_map(fn($x) => is_array($x) ? ($x['nombre'] ?? '') : (string)$x,$v));
    return (string)$v;
}
