<?php
declare(strict_types=1);
require_once __DIR__.'/../config.php';
require_once __DIR__.'/../src/ApiClient.php';
require_once __DIR__.'/../src/Entidad.php';
require_once __DIR__.'/../src/RecursoService.php';
require_once __DIR__.'/../src/funciones.php';
require_once __DIR__.'/modulos.php';
$api = new ApiClient(API_BASE_URL);
function url(string $m='inicio', string $a='listar', int $id=0): string { return 'index.php?'.http_build_query(['m'=>$m,'a'=>$a]+($id ? ['id'=>$id] : [])); }
function ir(string $url): never { header('Location: '.$url, true, 303); exit; }
function flash(string $type,string $message): void { $_SESSION['flash'] = [$type,$message]; }
function csrf(): string { return $_SESSION['csrf'] ??= bin2hex(random_bytes(32)); }
function token(): void { echo '<input type="hidden" name="csrf" value="'.e(csrf()).'">'; }
function comprobarCsrf(): void { if (!is_string($_POST['csrf'] ?? null) || !hash_equals(csrf(),$_POST['csrf'])) { http_response_code(403); exit('Solicitud inválida. Recarga la página.'); } }
function sesion(): ?array { return $_SESSION['cuenta'] ?? null; }
function permitido(string $m): bool { return sesion() !== null && ($m !== 'usuarios' || sesion()['rol'] === 'admin'); }
function servicio(string $r): RecursoService { global $api; return new RecursoService($api,$r); }
function valorPost(string $k): string { return is_string($_POST[$k] ?? null) ? $_POST[$k] : ''; }
