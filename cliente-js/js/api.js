class ErrorApi extends Error {}

class ApiCliente {
    #base;

    constructor(base) {
        this.#base = base.replace(/\/$/, "");
    }

    async #solicitar(metodo, ruta, datos) {
        const opciones = { method: metodo, headers: { "Content-Type": "application/json" } };
        const respuesta = await fetch(this.#base + ruta, datos ? { ...opciones, body: JSON.stringify(datos) } : opciones)
            .catch(() => { throw new ErrorApi("No se pudo conectar con el servidor. Verifique que la API esté encendida."); });
        const cuerpo = await respuesta.json().catch(() => ({}));
        if (!respuesta.ok) {
            throw new ErrorApi(typeof cuerpo.detail === "string" ? cuerpo.detail : "Error " + respuesta.status);
        }
        return cuerpo;
    }

    ingresar(correo, clave) {
        return this.#solicitar("POST", "/login", { usuario: correo, clave, tipo: "cliente" });
    }

    registrar(datos) {
        return this.#solicitar("POST", "/clientes", datos);
    }

    async vehiculos() {
        return (await this.#solicitar("GET", "/vehiculos")).map(datos => new Vehiculo(datos));
    }

    async calculadora() {
        const { impuesto, extras } = await this.#solicitar("GET", "/extras");
        return new Calculadora(impuesto, extras.map(datos => new Extra(datos)));
    }

    async reservar(datos) {
        return new Factura(await this.#solicitar("POST", "/reservas", datos));
    }

    async factura(id) {
        return new Factura(await this.#solicitar("GET", "/facturas/" + id));
    }

    async facturasDe(clienteId) {
        return (await this.#solicitar("GET", "/clientes/" + clienteId + "/facturas")).map(datos => new Factura(datos));
    }

    alquileresDe(clienteId) {
        return this.#solicitar("GET", "/clientes/" + clienteId + "/alquileres");
    }
}
