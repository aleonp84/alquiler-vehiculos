class Entidad {
    constructor(datos) {
        Object.assign(this, datos);
    }
}

class Vehiculo extends Entidad {
    get nombre() {
        return this.marca + " " + this.modelo + " " + this.anio;
    }

    get motivoNoDisponible() {
        return this.disponible ? "" : (this.activo ? "Sin unidades por ahora" : "Fuera de servicio");
    }
}

class Extra extends Entidad {
    get etiqueta() {
        return this.nombre + " (" + lempiras(this.precio_dia) + "/día)";
    }
}

class Factura extends Entidad {
    get alquilerId() {
        return this.alquiler_id;
    }

    get porcentaje() {
        return this.subtotal ? Math.round(this.impuesto / this.subtotal * 100) : 0;
    }
}

class Calculadora {
    #tasa;
    #extras;

    constructor(tasa, extras) {
        this.#tasa = tasa;
        this.#extras = extras;
    }

    get extras() {
        return [...this.#extras];
    }

    get porcentaje() {
        return Math.round(this.#tasa * 100);
    }

    #linea(descripcion, cantidad, precio) {
        return { descripcion, cantidad, precio, importe: redondear(cantidad * precio) };
    }

    calcular(vehiculo, dias, claves = []) {
        const cantidad = Math.max(1, Number(dias) || 1);
        const adicionales = this.#extras
            .filter(extra => claves.includes(extra.clave))
            .map(extra => this.#linea(extra.nombre, cantidad, extra.precio_dia));
        const detalle = [this.#linea("Alquiler " + vehiculo.nombre, cantidad, vehiculo.precio_dia), ...adicionales];
        const subtotal = sumar("importe", detalle);
        const impuesto = redondear(subtotal * this.#tasa);
        return { dias: cantidad, detalle, subtotal, impuesto, total: redondear(subtotal + impuesto) };
    }
}

class Sesion {
    #clave;
    #cliente = null;

    constructor(clave) {
        this.#clave = clave;
        try {
            this.#cliente = JSON.parse(localStorage.getItem(clave));
        } catch (error) {
            this.#cliente = null;
        }
    }

    get cliente() {
        return this.#cliente;
    }

    get activa() {
        return this.#cliente !== null;
    }

    iniciar(cliente) {
        this.#cliente = cliente;
        try {
            localStorage.setItem(this.#clave, JSON.stringify(cliente));
        } catch (error) {
            return;
        }
    }

    cerrar() {
        this.#cliente = null;
        try {
            localStorage.removeItem(this.#clave);
        } catch (error) {
            return;
        }
    }
}
