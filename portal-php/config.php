<?php
declare(strict_types=1);
define('API_BASE_URL', rtrim(getenv('API_BASE_URL') ?: 'http://127.0.0.1:8000', '/'));
define('APP_NAME', 'RentaCar');
date_default_timezone_set('America/Tegucigalpa');
ini_set('session.use_strict_mode', '1');
session_set_cookie_params(['httponly'=>true,'samesite'=>'Lax','secure'=>!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off']);
session_start();
