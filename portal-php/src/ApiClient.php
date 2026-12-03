<?php
declare(strict_types=1);
class ApiException extends RuntimeException {}
final class ApiClient {
    public function __construct(private string $baseUrl) {}
    public function request(string $method, string $path, ?array $body = null): mixed {
        $headers = ['Accept: application/json', 'Connection: close'];
        $options = ['method'=>$method,'timeout'=>8,'ignore_errors'=>true,'follow_location'=>0];
        if ($body !== null) {
            $headers[] = 'Content-Type: application/json';
            $options['content'] = json_encode($body, JSON_THROW_ON_ERROR | JSON_UNESCAPED_UNICODE);
        }
        $options['header'] = implode("\r\n", $headers);
        $raw = @file_get_contents($this->baseUrl . $path, false, stream_context_create(['http'=>$options]));
        if ($raw === false) throw new ApiException('No se pudo conectar con FastAPI. Comprueba la URL y que uvicorn esté en ejecución.');
        $status = 0;
        foreach ($http_response_header ?? [] as $line) if (preg_match('~^HTTP/\S+\s+(\d{3})~', $line, $m)) $status = (int)$m[1];
        $data = $raw === '' ? null : json_decode($raw, true);
        if ($status < 200 || $status >= 300) {
            $detail = $data['detail'] ?? 'Respuesta inesperada del servidor';
            throw new ApiException(is_string($detail) ? $detail : json_encode($detail, JSON_UNESCAPED_UNICODE), $status);
        }
        if ($raw !== '' && json_last_error() !== JSON_ERROR_NONE) throw new ApiException('La API no devolvió JSON válido.');
        return $data;
    }
}
