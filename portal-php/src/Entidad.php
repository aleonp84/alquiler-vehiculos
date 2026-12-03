<?php
declare(strict_types=1);
// Modelo encapsulado: representa una entidad REST sin persistencia local.
final class Entidad {
    private array $datos;
    public function __construct(array $datos) { $this->datos = $datos; }
    public function id(): int { return (int)($this->datos['id'] ?? 0); }
    public function get(string $campo, mixed $default = null): mixed { return $this->datos[$campo] ?? $default; }
    public function toArray(): array { return $this->datos; }
}
