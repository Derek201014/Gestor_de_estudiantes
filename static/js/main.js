/**
 * GESTOR DE ESTUDIANTES - JavaScript Frontend
 * Maneja toda la interacción con el backend y actualización de la interfaz
 */

// ============================================
// VARIABLES GLOBALES
// ============================================

let estudiantesData = [];
let estudiantesFiltrados = [];

// ============================================
// INICIALIZACIÓN
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('🎓 Gestor de Estudiantes iniciado');
    
    // Cargar estudiantes al iniciar
    cargarEstudiantes();
    
    // Configurar eventos
    configurarEventos();
    
    // Actualizar estadísticas
    actualizarEstadisticas();
});

// ============================================
// CONFIGURACIÓN DE EVENTOS
// ============================================

function configurarEventos() {
    // Formulario de agregar estudiante
    const formEstudiante = document.getElementById('formEstudiante');
    formEstudiante.addEventListener('submit', agregarEstudiante);
    
    // Formulario de agregar nota
    const formNota = document.getElementById('formNota');
    formNota.addEventListener('submit', agregarNota);
    
    // Buscador de estudiantes
    const buscarInput = document.getElementById('buscarEstudiante');
    buscarInput.addEventListener('input', filtrarEstudiantes);
    
    // Cerrar modal
    const cerrarModal = document.querySelector('.cerrar');
    cerrarModal.addEventListener('click', cerrarModalNota);
    
    // Cerrar modal al hacer clic fuera
    window.addEventListener('click', function(event) {
        const modal = document.getElementById('modalNota');
        if (event.target === modal) {
            cerrarModalNota();
        }
    });
}

// ============================================
// FUNCIONES DE API
// ============================================

/**
 * Carga todos los estudiantes desde el backend
 */
async function cargarEstudiantes() {
    try {
        mostrarCargando();
        
        const response = await fetch('/api/estudiantes');
        const data = await response.json();
        
        if (data.success) {
            estudiantesData = data.estudiantes;
            estudiantesFiltrados = [...estudiantesData];
            renderizarTabla();
            actualizarEstadisticas();
            
            console.log(`✅ ${data.total} estudiantes cargados`);
        } else {
            mostrarNotificacion('Error al cargar estudiantes', 'error');
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarNotificacion('Error de conexión con el servidor', 'error');
    }
}

/**
 * Agrega un nuevo estudiante
 */
async function agregarEstudiante(event) {
    event.preventDefault();
    
    // Obtener datos del formulario
    const nombre = document.getElementById('nombre').value.trim();
    const apellido = document.getElementById('apellido').value.trim();
    const edad = document.getElementById('edad').value;
    
    try {
        const response = await fetch('/api/estudiantes', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ nombre, apellido, edad })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarNotificacion(data.mensaje, 'exito');
            document.getElementById('formEstudiante').reset();
            cargarEstudiantes();
        } else {
            mostrarNotificacion(data.mensaje, 'error');
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarNotificacion('Error al agregar estudiante', 'error');
    }
}

/**
 * Abre el modal para agregar una nota
 */
function abrirModalNota(idEstudiante) {
    const estudiante = estudiantesData.find(e => e.id === idEstudiante);
    
    if (estudiante) {
        document.getElementById('idEstudianteNota').value = idEstudiante;
        document.getElementById('nombreEstudianteModal').textContent = 
            `Estudiante: ${estudiante.nombre} ${estudiante.apellido}`;
        document.getElementById('modalNota').style.display = 'block';
        document.getElementById('nota').focus();
    }
}

/**
 * Cierra el modal de agregar nota
 */
function cerrarModalNota() {
    document.getElementById('modalNota').style.display = 'none';
    document.getElementById('formNota').reset();
}

/**
 * Agrega una nota a un estudiante
 */
async function agregarNota(event) {
    event.preventDefault();
    
    const idEstudiante = parseInt(document.getElementById('idEstudianteNota').value);
    const nota = document.getElementById('nota').value;
    
    try {
        const response = await fetch(`/api/estudiantes/${idEstudiante}/notas`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ nota: parseFloat(nota) })
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarNotificacion(data.mensaje, 'exito');
            cerrarModalNota();
            cargarEstudiantes();
        } else {
            mostrarNotificacion(data.mensaje, 'error');
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarNotificacion('Error al agregar nota', 'error');
    }
}

/**
 * Elimina un estudiante
 */
async function eliminarEstudiante(idEstudiante) {
    const estudiante = estudiantesData.find(e => e.id === idEstudiante);
    
    if (!estudiante) return;
    
    const confirmar = confirm(
        `¿Estás seguro de eliminar a ${estudiante.nombre} ${estudiante.apellido}?\n\n` +
        `Esta acción no se puede deshacer.`
    );
    
    if (!confirmar) return;
    
    try {
        const response = await fetch(`/api/estudiantes/${idEstudiante}`, {
            method: 'DELETE'
        });
        
        const data = await response.json();
        
        if (data.success) {
            mostrarNotificacion(data.mensaje, 'exito');
            cargarEstudiantes();
        } else {
            mostrarNotificacion(data.mensaje, 'error');
        }
        
    } catch (error) {
        console.error('Error:', error);
        mostrarNotificacion('Error al eliminar estudiante', 'error');
    }
}

/**
 * Actualiza las estadísticas del dashboard
 */
async function actualizarEstadisticas() {
    try {
        const response = await fetch('/api/estadisticas');
        const data = await response.json();
        
        if (data.success) {
            const stats = data.estadisticas;
            document.getElementById('totalEstudiantes').textContent = stats.total_estudiantes;
            document.getElementById('totalNotas').textContent = stats.total_notas;
            document.getElementById('promedioGeneral').textContent = stats.promedio_general.toFixed(2);
        }
        
    } catch (error) {
        console.error('Error al cargar estadísticas:', error);
    }
}

// ============================================
// FUNCIONES DE INTERFAZ
// ============================================

/**
 * Renderiza la tabla de estudiantes
 */
function renderizarTabla() {
    const cuerpoTabla = document.getElementById('cuerpoTabla');
    
    if (estudiantesFiltrados.length === 0) {
        cuerpoTabla.innerHTML = `
            <tr>
                <td colspan="6" class="sin-datos">
                    ${estudiantesData.length === 0 
                        ? 'No hay estudiantes registrados' 
                        : 'No se encontraron estudiantes con ese criterio'}
                </td>
            </tr>
        `;
        return;
    }
    
    // Generar HTML de la tabla
    const html = estudiantesFiltrados.map(estudiante => {
        // Crear badges de notas
        const notasHTML = estudiante.notas.length > 0
            ? estudiante.notas.map(nota => 
                `<span class="nota-badge">${nota.toFixed(1)}</span>`
              ).join('')
            : '<span class="nota-badge">Sin notas</span>';
        
        // Determinar color del promedio
        let clasePromedio = '';
        if (estudiante.promedio >= 70) clasePromedio = 'promedio-alto';
        else if (estudiante.promedio >= 50) clasePromedio = 'promedio-medio';
        else if (estudiante.promedio > 0) clasePromedio = 'promedio-bajo';
        
        return `
            <tr>
                <td>${estudiante.id}</td>
                <td>${estudiante.nombre} ${estudiante.apellido}</td>
                <td>${estudiante.edad} años</td>
                <td>
                    <div class="notas-lista">
                        ${notasHTML}
                    </div>
                </td>
                <td>
                    <span class="${clasePromedio}">
                        ${estudiante.promedio > 0 ? estudiante.promedio.toFixed(2) : 'N/A'}
                    </span>
                </td>
                <td>
                    <div class="acciones">
                        <button onclick="abrirModalNota(${estudiante.id})" class="btn btn-success">
                            📝 Nota
                        </button>
                        <button onclick="eliminarEstudiante(${estudiante.id})" class="btn btn-danger">
                            🗑️ Eliminar
                        </button>
                    </div>
                </td>
            </tr>
        `;
    }).join('');
    
    cuerpoTabla.innerHTML = html;
}

/**
 * Filtra estudiantes por nombre o apellido
 */
function filtrarEstudiantes(event) {
    const termino = event.target.value.toLowerCase().trim();
    
    if (termino === '') {
        estudiantesFiltrados = [...estudiantesData];
    } else {
        estudiantesFiltrados = estudiantesData.filter(estudiante => {
            const nombreCompleto = `${estudiante.nombre} ${estudiante.apellido}`.toLowerCase();
            return nombreCompleto.includes(termino);
        });
    }
    
    renderizarTabla();
}

/**
 * Muestra una notificación en pantalla
 */
function mostrarNotificacion(mensaje, tipo = 'info') {
    const contenedor = document.getElementById('notificaciones');
    
    const notificacion = document.createElement('div');
    notificacion.className = `notificacion ${tipo}`;
    notificacion.textContent = mensaje;
    
    contenedor.appendChild(notificacion);
    
    // Eliminar después de 4 segundos
    setTimeout(() => {
        notificacion.style.animation = 'slideInRight 0.3s ease reverse';
        setTimeout(() => notificacion.remove(), 300);
    }, 4000);
}

/**
 * Muestra indicador de carga
 */
function mostrarCargando() {
    const cuerpoTabla = document.getElementById('cuerpoTabla');
    cuerpoTabla.innerHTML = `
        <tr>
            <td colspan="6" class="sin-datos">
                ⏳ Cargando estudiantes...
            </td>
        </tr>
    `;
}