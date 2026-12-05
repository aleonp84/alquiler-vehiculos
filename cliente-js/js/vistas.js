const AUTO_SVG = '<svg viewBox="0 0 120 50" aria-hidden="true"><path d="M8 34c0-6 3-9 9-10l10-2 12-12c2-2 5-3 8-3h26c4 0 7 1 10 4l11 11 12 3c5 1 8 5 8 10v3c0 2-2 4-4 4h-8a11 11 0 0 0-22 0H50a11 11 0 0 0-22 0h-8c-6 0-12-2-12-8z" fill="currentColor"/><circle cx="39" cy="40" r="8" fill="#14213d"/><circle cx="91" cy="40" r="8" fill="#14213d"/><circle cx="39" cy="40" r="3.5" fill="#fff"/><circle cx="91" cy="40" r="3.5" fill="#fff"/><path d="M45 12h14v10H36zM64 12h11c2 0 4 1 5 2l8 8H64z" fill="#fff" opacity=".75"/></svg>';

const Vistas = Object.freeze({
    menu: sesion => sesion.activa
        ? '<a href="#catalogo">Vehículos</a><a href="#calculadora">Calculadora</a><a href="#reservas">Mis reservas</a><span class="saludo">' + escapar(sesion.cliente.nombre) + '</span><button class="boton" data-accion="salir">Salir</button>'
        : '<a href="#catalogo">Vehículos</a><a href="#calculadora">Calculadora</a><a href="#ingresar">Ingresar</a><a class="boton primario" href="#registro">Crear cuenta</a>',

    tarjeta: vehiculo =>
        '<article class="tarjeta vehiculo' + (vehiculo.disponible ? "" : " agotado") + '">'
        + '<div class="foto tipo-' + escapar(vehiculo.tipo.toLowerCase().replace(/[^a-z]/g, "")) + '">' + AUTO_SVG
        + '<span class="etiqueta ' + (vehiculo.disponible ? "verde" : "rojo") + '">' + (vehiculo.disponible ? "Disponible" : "No disponible") + "</span></div>"
        + '<div class="cuerpo"><small>' + escapar(vehiculo.tipo) + " · " + escapar(vehiculo.anio) + "</small>"
        + "<h3>" + escapar(vehiculo.marca + " " + vehiculo.modelo) + "</h3>"
        + '<p class="precio"><strong>' + lempiras(vehiculo.precio_dia) + "</strong> / día</p>"
        + (vehiculo.disponible
            ? '<small>' + vehiculo.cantidad + ' unidad(es) disponible(s)</small><div class="botones"><button class="boton primario" data-accion="reservar" data-id="' + vehiculo.id + '">Reservar</button><button class="boton" data-accion="calcular" data-id="' + vehiculo.id + '">Calcular costo</button></div>'
            : '<small class="motivo">' + escapar(vehiculo.motivoNoDisponible) + '</small><div class="botones"><button class="boton" disabled>No disponible</button></div>')
        + "</div></article>",

    rejilla: vehiculos => vehiculos.length
        ? unir(vehiculos, Vistas.tarjeta)
        : '<p class="vacio">No hay vehículos que coincidan con los filtros.</p>',

    catalogo: (vehiculos, filtros, visibles) =>
        '<section class="portada"><h1>Alquile el vehículo ideal para su viaje</h1><p>Elija, calcule el costo y reserve en minutos.</p>'
        + '<form class="filtros" data-vivo="filtros">'
        + '<label>Marca<select name="marca"><option value="">Todas</option>' + opciones(unicos("marca", vehiculos), filtros.marca) + "</select></label>"
        + '<label>Año<select name="anio"><option value="">Todos</option>' + opciones(unicos("anio", vehiculos), filtros.anio) + "</select></label>"
        + '<label class="casilla"><input type="checkbox" name="disponibles"' + (filtros.disponibles ? " checked" : "") + "> Solo disponibles</label>"
        + "</form></section>"
        + '<p class="conteo" id="conteo">' + Vistas.conteo(visibles) + "</p>"
        + '<section class="rejilla" id="rejilla">' + Vistas.rejilla(visibles) + "</section>",

    conteo: visibles => visibles.length + " vehículo(s) · " + visibles.filter(v => v.disponible).length + " disponible(s) para rentar",

    desglose: (costo, porcentaje) =>
        '<table><tr><th>Descripción</th><th class="derecha">Días</th><th class="derecha">Precio</th><th class="derecha">Importe</th></tr>'
        + unir(costo.detalle, l => "<tr><td>" + escapar(l.descripcion) + '</td><td class="derecha">' + l.cantidad + '</td><td class="derecha">' + lempiras(l.precio) + '</td><td class="derecha">' + lempiras(l.importe) + "</td></tr>")
        + '</table><div class="totales"><div><span>Subtotal</span><span>' + lempiras(costo.subtotal) + "</span></div>"
        + "<div><span>ISV " + porcentaje + "%</span><span>" + lempiras(costo.impuesto) + "</span></div>"
        + '<div class="total"><span>Total</span><span>' + lempiras(costo.total) + "</span></div></div>",

    casillasExtras: (extras, marcados = []) =>
        '<fieldset><legend>Extras opcionales</legend>'
        + unir(extras, extra => '<label class="casilla"><input type="checkbox" name="extras" value="' + escapar(extra.clave) + '"' + (marcados.includes(extra.clave) ? " checked" : "") + "> " + escapar(extra.etiqueta) + "</label>")
        + "</fieldset>",

    calculadora: (vehiculos, extras, seleccionado) =>
        '<section class="estrecho"><h1>Calculadora de gastos</h1><p>Estime cuánto costará su alquiler antes de reservar.</p>'
        + '<div class="dos-columnas"><form class="tarjeta" data-vivo="calculadora">'
        + '<label>Vehículo<select name="vehiculo_id">' + opciones(vehiculos.map(v => v.id), seleccionado, id => { const v = vehiculos.find(x => x.id === id); return v.nombre + " - " + lempiras(v.precio_dia) + "/día" + (v.disponible ? "" : " (no disponible)"); }) + "</select></label>"
        + '<label>Días de alquiler<input type="number" name="dias" min="1" max="365" value="3"></label>'
        + Vistas.casillasExtras(extras)
        + '</form><div class="tarjeta"><h2>Costo estimado</h2><div id="desglose"></div>'
        + '<button class="boton primario ancho" data-accion="reservar-calculado">Reservar este vehículo</button></div></div></section>',

    reserva: (vehiculo, extras, marcados, dias) =>
        '<form data-formulario="reserva" data-vivo="reserva"><h2>Reservar ' + escapar(vehiculo.nombre) + "</h2>"
        + '<input type="hidden" name="vehiculo_id" value="' + vehiculo.id + '">'
        + '<div class="par"><label>Fecha de inicio<input type="date" name="fecha_inicio" required min="' + hoyMas(0) + '" value="' + hoyMas(1) + '"></label>'
        + '<label>Fecha de devolución<input type="date" name="fecha_fin" required min="' + hoyMas(1) + '" value="' + hoyMas(1 + dias) + '"></label></div>'
        + Vistas.casillasExtras(extras, marcados)
        + '<label>Método de pago (simulado)<select name="metodo_pago"><option value="tarjeta">Tarjeta</option><option value="efectivo">Efectivo al retirar</option><option value="transferencia">Transferencia</option></select></label>'
        + '<div id="desglose-reserva"></div><p class="error" id="error-reserva"></p>'
        + '<div class="botones"><button class="boton primario">Confirmar reserva</button><button type="button" class="boton" data-accion="cerrar-dialogo">Cancelar</button></div></form>',

    ingresar: () =>
        '<section class="acceso tarjeta"><h1>Ingresar</h1><form data-formulario="ingresar">'
        + '<label>Correo<input type="email" name="correo" required autofocus></label>'
        + '<label>Clave<input type="password" name="clave" required></label>'
        + '<p class="error" id="error-formulario"></p><button class="boton primario ancho">Ingresar</button></form>'
        + '<p>¿No tiene cuenta? <a href="#registro">Créela aquí</a></p><small>Demo: cliente@demo.com / cliente123</small></section>',

    registro: () =>
        '<section class="acceso tarjeta"><h1>Crear cuenta</h1><form data-formulario="registro">'
        + '<label>Nombre completo<input name="nombre" required autofocus></label>'
        + '<label>Identidad<input name="identidad" required placeholder="0801-2000-00000"></label>'
        + '<label>Teléfono<input name="telefono" required placeholder="9999-9999"></label>'
        + '<label>Correo<input type="email" name="correo" required></label>'
        + '<label>Clave<input type="password" name="clave" required minlength="4"></label>'
        + '<p class="error" id="error-formulario"></p><button class="boton primario ancho">Registrarme</button></form>'
        + '<p>¿Ya tiene cuenta? <a href="#ingresar">Ingrese aquí</a></p></section>',

    reservas: (alquileres, facturas) =>
        '<section class="estrecho"><h1>Mis reservas</h1>'
        + (alquileres.length
            ? '<div class="tarjeta desplazable"><table><tr><th>N.º</th><th>Vehículo</th><th>Período</th><th>Días</th><th>Estado</th><th class="derecha">Total</th><th></th></tr>'
            + unir(alquileres, a => {
                const factura = facturas.find(f => f.alquilerId === a.id);
                return "<tr><td>#" + a.id + "</td><td>" + escapar(a.vehiculo) + "</td><td>" + escapar(a.fecha_inicio + " al " + a.fecha_fin) + "</td><td>" + a.dias + '</td><td><span class="etiqueta ' + (a.estado === "activo" ? "verde" : "gris") + '">' + escapar(a.estado) + '</span></td><td class="derecha">' + lempiras(a.total) + "</td><td>" + (factura ? '<a class="boton pequeno" href="#factura/' + factura.id + '">Ver factura</a>' : "") + "</td></tr>";
            })
            + '</table></div><p class="conteo">' + alquileres.length + " reserva(s) · total " + lempiras(sumar("total", alquileres)) + "</p>"
            : '<p class="vacio">Aún no tiene reservas. <a href="#catalogo">Vea los vehículos disponibles</a>.</p>')
        + "</section>",

    factura: (factura, porcentaje) =>
        '<section class="estrecho"><div class="encabezado no-imprimir"><h1>Factura ' + escapar(factura.numero) + '</h1><div class="botones"><button class="boton primario" data-accion="imprimir">Imprimir factura</button><a class="boton" href="#reservas">Mis reservas</a></div></div>'
        + '<article class="tarjeta factura"><div class="factura-cabecera"><div><span class="logo">RC</span><h2>RentaCar Honduras</h2><small>Alquiler de vehículos · Tegucigalpa, Honduras</small></div>'
        + '<div class="derecha"><h2>FACTURA</h2><strong>' + escapar(factura.numero) + "</strong><br><small>Fecha: " + escapar(factura.fecha) + "</small></div></div>"
        + '<div class="factura-cliente"><small>Cliente</small><strong>' + escapar(factura.datos_cliente.nombre) + "</strong><span>Identidad: " + escapar(factura.datos_cliente.identidad) + " · Tel.: " + escapar(factura.datos_cliente.telefono) + " · " + escapar(factura.datos_cliente.correo) + "</span></div>"
        + Vistas.desglose(factura, porcentaje) + "</article></section>",

    error: mensaje => '<section class="estrecho"><p class="vacio error">' + escapar(mensaje) + "</p></section>"
});
