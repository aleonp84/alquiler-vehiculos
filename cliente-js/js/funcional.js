const componer = (...funciones) => valor => funciones.reduce((acumulado, f) => f(acumulado), valor);

const redondear = numero => Math.round((numero + Number.EPSILON) * 100) / 100;

const lempiras = monto => "L " + Number(monto).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

const escapar = texto => String(texto ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const fechaIso = fecha => fecha.getFullYear() + "-" + String(fecha.getMonth() + 1).padStart(2, "0") + "-" + String(fecha.getDate()).padStart(2, "0");

const hoyMas = dias => fechaIso(new Date(Date.now() + dias * 86400000));

const diasEntre = (inicio, fin) => Math.max(1, Math.round((new Date(fin) - new Date(inicio)) / 86400000));

const sumar = (campo, lista) => redondear(lista.reduce((total, elemento) => total + elemento[campo], 0));

const unicos = (campo, lista) => [...new Set(lista.map(elemento => elemento[campo]))].sort();

const porMarca = marca => vehiculo => !marca || vehiculo.marca === marca;

const porAnio = anio => vehiculo => !anio || vehiculo.anio === Number(anio);

const porDisponibilidad = soloDisponibles => vehiculo => !soloDisponibles || vehiculo.disponible;

const cumpleTodos = (...criterios) => elemento => criterios.every(criterio => criterio(elemento));

const filtrarVehiculos = (vehiculos, { marca, anio, disponibles }) =>
    vehiculos.filter(cumpleTodos(porMarca(marca), porAnio(anio), porDisponibilidad(disponibles)));

const unir = (lista, plantilla) => lista.map(plantilla).join("");

const opciones = (valores, seleccionado, texto = v => v) =>
    unir(valores, v => '<option value="' + escapar(v) + '"' + (String(v) === String(seleccionado) ? " selected" : "") + ">" + escapar(texto(v)) + "</option>");
