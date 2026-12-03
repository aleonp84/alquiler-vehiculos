<?php
declare(strict_types=1);
// Composición: el servicio delega el transporte al cliente HTTP.
final class RecursoService {
    public function __construct(private ApiClient $api, private string $recurso) {}
    public function listar(array $filtros = []): array {
        $data = $this->api->request('GET', '/'.$this->recurso.($filtros ? '?'.http_build_query($filtros) : ''));
        if ($this->recurso === 'extras') $data = $data['extras'] ?? null;
        if (!is_array($data) || !array_is_list($data)) throw new ApiException('Formato de listado inesperado.');
        return array_map(fn(array $fila): Entidad => new Entidad($fila), $data);
    }
    public function obtener(int $id): Entidad { return new Entidad($this->api->request('GET', '/'.$this->recurso.'/'.$id)); }
    public function crear(array $datos): Entidad { return new Entidad($this->api->request('POST', '/'.$this->recurso, $datos)); }
    public function actualizar(int $id, array $datos): void { $this->api->request('PUT', '/'.$this->recurso.'/'.$id, $datos); }
    public function eliminar(int $id): void { $this->api->request('DELETE', '/'.$this->recurso.'/'.$id); }
}
final class AuthService {
    public function __construct(private ApiClient $api) {}
    public function ingresar(string $usuario, string $clave): array {
        $data = $this->api->request('POST','/login',['usuario'=>$usuario,'clave'=>$clave,'tipo'=>'admin']);
        if (!is_array($data) || ($data['tipo'] ?? '') !== 'admin' || !in_array($data['rol'] ?? '', ['admin','empleado'], true) || ($data['activo'] ?? true) !== true) throw new ApiException('La cuenta no tiene acceso administrativo.');
        return array_intersect_key($data, array_flip(['id','nombre','usuario','rol']));
    }
}
