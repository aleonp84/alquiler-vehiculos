class App {
    #api;
    #sesion;
    #vista;
    #menu;
    #dialogo;
    #aviso;
    #vehiculos = [];
    #calculadora = null;
    #filtros = { marca: "", anio: "", disponibles: true };
    #pendiente = null;

    constructor(api, sesion) {
        this.#api = api;
        this.#sesion = sesion;
        this.#vista = document.getElementById("vista");
        this.#menu = document.getElementById("menu");
        this.#dialogo = document.getElementById("dialogo");
        this.#aviso = document.getElementById("aviso");
    }

    get #rutas() {
        return {
            catalogo: () => this.#verCatalogo(),
            calculadora: parametro => this.#verCalculadora(parametro),
            ingresar: () => this.#pintar(Vistas.ingresar()),
            registro: () => this.#pintar(Vistas.registro()),
            reservas: () => this.#verReservas(),
            factura: parametro => this.#verFactura(parametro)
        };
    }

    get #acciones() {
        return {
            salir: () => { this.#sesion.cerrar(); this.#avisar("Sesión cerrada"); this.#ir("catalogo"); },
            reservar: datos => this.#abrirReserva(Number(datos.id), [], 3),
            calcular: datos => this.#ir("calculadora/" + datos.id),
            "reservar-calculado": () => {
                const datos = this.#leer(this.#vista.querySelector('[data-vivo="calculadora"]'));
                this.#abrirReserva(Number(datos.vehiculo_id), datos.extras, Number(datos.dias) || 1);
            },
            "cerrar-dialogo": () => this.#dialogo.close(),
            imprimir: () => window.print()
        };
    }

    get #formularios() {
        return {
            ingresar: async datos => {
                this.#sesion.iniciar(await this.#api.ingresar(datos.correo, datos.clave));
                this.#avisar("Bienvenido, " + this.#sesion.cliente.nombre);
                this.#despuesDeIngresar();
            },
            registro: async datos => {
                await this.#api.registrar(datos);
                this.#sesion.iniciar(await this.#api.ingresar(datos.correo, datos.clave));
                this.#avisar("Cuenta creada. Bienvenido, " + this.#sesion.cliente.nombre);
                this.#despuesDeIngresar();
            },
            reserva: async datos => {
                const factura = await this.#api.reservar({
                    cliente_id: this.#sesion.cliente.id,
                    vehiculo_id: Number(datos.vehiculo_id),
                    fecha_inicio: datos.fecha_inicio,
                    fecha_fin: datos.fecha_fin,
                    extras: datos.extras,
                    metodo_pago: datos.metodo_pago
                });
                this.#dialogo.close();
                this.#avisar("Reserva confirmada: " + factura.numero);
                this.#ir("factura/" + factura.id);
            }
        };
    }

    get #vivos() {
        return {
            filtros: datos => {
                this.#filtros = { marca: datos.marca, anio: datos.anio, disponibles: datos.disponibles === "on" };
                const visibles = filtrarVehiculos(this.#vehiculos, this.#filtros);
                document.getElementById("rejilla").innerHTML = Vistas.rejilla(visibles);
                document.getElementById("conteo").textContent = Vistas.conteo(visibles);
            },
            calculadora: datos => {
                const costo = this.#calculadora.calcular(this.#buscar(datos.vehiculo_id), datos.dias, datos.extras);
                document.getElementById("desglose").innerHTML = Vistas.desglose(costo, this.#calculadora.porcentaje);
            },
            reserva: datos => {
                const valido = datos.fecha_inicio && datos.fecha_fin && datos.fecha_fin >= datos.fecha_inicio;
                document.getElementById("error-reserva").textContent = valido ? "" : "La fecha de devolución no puede ser anterior a la de inicio";
                document.getElementById("desglose-reserva").innerHTML = valido
                    ? Vistas.desglose(this.#calculadora.calcular(this.#buscar(datos.vehiculo_id), diasEntre(datos.fecha_inicio, datos.fecha_fin), datos.extras), this.#calculadora.porcentaje)
                    : "";
            }
        };
    }

    #leer(formulario) {
        const datos = new FormData(formulario);
        return { ...Object.fromEntries(datos), extras: datos.getAll("extras") };
    }

    #buscar(id) {
        return this.#vehiculos.find(vehiculo => vehiculo.id === Number(id));
    }

    #ir(ruta) {
        if (location.hash === "#" + ruta) {
            this.mostrar();
        } else {
            location.hash = ruta;
        }
    }

    #pintar(html) {
        this.#vista.innerHTML = html;
        this.#menu.innerHTML = Vistas.menu(this.#sesion);
        window.scrollTo(0, 0);
    }

    #avisar(texto) {
        this.#aviso.textContent = texto;
        this.#aviso.classList.add("visible");
        clearTimeout(this.temporizador);
        this.temporizador = setTimeout(() => this.#aviso.classList.remove("visible"), 3500);
    }

    #despuesDeIngresar() {
        const pendiente = this.#pendiente;
        this.#pendiente = null;
        this.#ir("catalogo");
        if (pendiente) {
            this.#abrirReserva(...pendiente);
        }
    }

    async #cargarVehiculos() {
        this.#vehiculos = await this.#api.vehiculos();
    }

    async #verCatalogo() {
        await this.#cargarVehiculos();
        this.#pintar(Vistas.catalogo(this.#vehiculos, this.#filtros, filtrarVehiculos(this.#vehiculos, this.#filtros)));
    }

    async #verCalculadora(id) {
        await this.#cargarVehiculos();
        const seleccionado = this.#buscar(id) ?? this.#vehiculos[0];
        if (!seleccionado) {
            return this.#pintar(Vistas.error("No hay vehículos registrados todavía"));
        }
        this.#pintar(Vistas.calculadora(this.#vehiculos, this.#calculadora.extras, seleccionado.id));
        this.#vivos.calculadora(this.#leer(this.#vista.querySelector('[data-vivo="calculadora"]')));
    }

    async #verReservas() {
        if (!this.#sesion.activa) {
            return this.#ir("ingresar");
        }
        const [alquileres, facturas] = await Promise.all([
            this.#api.alquileresDe(this.#sesion.cliente.id),
            this.#api.facturasDe(this.#sesion.cliente.id)
        ]);
        this.#pintar(Vistas.reservas([...alquileres].reverse(), facturas));
    }

    async #verFactura(id) {
        if (!this.#sesion.activa) {
            return this.#ir("ingresar");
        }
        const factura = await this.#api.factura(id);
        if (factura.cliente_id !== this.#sesion.cliente.id) {
            throw new ErrorApi("Esta factura pertenece a otro cliente");
        }
        this.#pintar(Vistas.factura(factura, factura.porcentaje));
    }

    #abrirReserva(id, extras, dias) {
        const vehiculo = this.#buscar(id);
        if (!vehiculo || !vehiculo.disponible) {
            return this.#avisar("Este vehículo no está disponible para alquiler");
        }
        if (!this.#sesion.activa) {
            this.#pendiente = [id, extras, dias];
            this.#avisar("Ingrese o cree una cuenta para reservar");
            return this.#ir("ingresar");
        }
        this.#dialogo.innerHTML = Vistas.reserva(vehiculo, this.#calculadora.extras, extras, dias);
        this.#dialogo.showModal();
        this.#vivos.reserva(this.#leer(this.#dialogo.querySelector("form")));
    }

    async mostrar() {
        const [ruta, parametro] = location.hash.slice(1).split("/");
        try {
            this.#calculadora = this.#calculadora ?? await this.#api.calculadora();
            await (this.#rutas[ruta] ?? this.#rutas.catalogo)(parametro);
        } catch (error) {
            this.#pintar(Vistas.error(error.message));
        }
    }

    iniciar() {
        window.addEventListener("hashchange", () => this.mostrar());

        document.addEventListener("click", evento => {
            const elemento = evento.target.closest("[data-accion]");
            if (elemento) {
                this.#acciones[elemento.dataset.accion]?.(elemento.dataset);
            }
        });

        document.addEventListener("input", evento => {
            const formulario = evento.target.closest("[data-vivo]");
            if (formulario) {
                this.#vivos[formulario.dataset.vivo]?.(this.#leer(formulario));
            }
        });

        document.addEventListener("submit", async evento => {
            evento.preventDefault();
            const formulario = evento.target.closest("[data-formulario]");
            if (!formulario) {
                return;
            }
            const error = formulario.querySelector(".error");
            const boton = formulario.querySelector("button:not([type=button])");
            if (boton?.disabled) {
                return;
            }
            boton && (boton.disabled = true);
            try {
                await this.#formularios[formulario.dataset.formulario](this.#leer(formulario));
            } catch (fallo) {
                error && (error.textContent = fallo.message);
            } finally {
                boton && (boton.disabled = false);
            }
        });

        return this.mostrar();
    }
}

new App(new ApiCliente(CONFIG.API_URL), new Sesion(CONFIG.CLAVE_SESION)).iniciar();
