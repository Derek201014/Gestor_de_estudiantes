"""
Gestor de Estudiantes - Backend Flask
Aplicación web para gestionar estudiantes y sus notas
"""

from flask import Flask, render_template, request, jsonify
from datetime import datetime

# Inicializar la aplicación Flask
app = Flask(__name__)

# Base de datos simulada en memoria (se reinicia al cerrar el servidor)
estudiantes_db = {}
contador_id = 1

# ============================================
# RUTAS DE LA APLICACIÓN
# ============================================

@app.route('/')
def index():
    """
    Ruta principal que renderiza la página HTML
    """
    return render_template('index.html')


@app.route('/api/estudiantes', methods=['GET'])
def obtener_estudiantes():
    """
    Obtiene todos los estudiantes registrados
    Retorna: JSON con la lista de estudiantes
    """
    # Convertir el diccionario a lista para el frontend
    lista_estudiantes = []
    
    for id_estudiante, datos in estudiantes_db.items():
        estudiante = {
            'id': id_estudiante,
            'nombre': datos['nombre'],
            'apellido': datos['apellido'],
            'edad': datos['edad'],
            'notas': datos['notas'],
            'promedio': datos['promedio'],
            'fecha_registro': datos['fecha_registro']
        }
        lista_estudiantes.append(estudiante)
    
    return jsonify({
        'success': True,
        'estudiantes': lista_estudiantes,
        'total': len(lista_estudiantes)
    })


@app.route('/api/estudiantes', methods=['POST'])
def agregar_estudiante():
    """
    Agrega un nuevo estudiante al sistema
    Espera: JSON con nombre, apellido y edad
    Retorna: JSON con el estudiante creado
    """
    global contador_id
    
    try:
        # Obtener datos del formulario
        datos = request.get_json()
        
        nombre = datos.get('nombre', '').strip()
        apellido = datos.get('apellido', '').strip()
        edad = datos.get('edad')
        
        # Validaciones
        if not nombre or not apellido:
            return jsonify({
                'success': False,
                'mensaje': 'El nombre y apellido son obligatorios'
            }), 400
        
        if not edad or int(edad) < 5 or int(edad) > 100:
            return jsonify({
                'success': False,
                'mensaje': 'La edad debe estar entre 5 y 100 años'
            }), 400
        
        # Crear nuevo estudiante
        nuevo_estudiante = {
            'nombre': nombre.title(),
            'apellido': apellido.title(),
            'edad': int(edad),
            'notas': [],
            'promedio': 0.0,
            'fecha_registro': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        # Guardar en la base de datos
        estudiantes_db[contador_id] = nuevo_estudiante
        nuevo_estudiante['id'] = contador_id
        contador_id += 1
        
        return jsonify({
            'success': True,
            'mensaje': 'Estudiante agregado correctamente',
            'estudiante': nuevo_estudiante
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'mensaje': f'Error al agregar estudiante: {str(e)}'
        }), 500


@app.route('/api/estudiantes/<int:id_estudiante>/notas', methods=['POST'])
def agregar_nota(id_estudiante):
    """
    Agrega una nota a un estudiante específico
    Espera: JSON con la nota (0-100)
    Retorna: JSON con el estudiante actualizado
    """
    try:
        # Verificar si el estudiante existe
        if id_estudiante not in estudiantes_db:
            return jsonify({
                'success': False,
                'mensaje': 'Estudiante no encontrado'
            }), 404
        
        # Obtener la nota del request
        datos = request.get_json()
        nota = datos.get('nota')
        
        # Validar la nota
        if nota is None or float(nota) < 0 or float(nota) > 100:
            return jsonify({
                'success': False,
                'mensaje': 'La nota debe estar entre 0 y 100'
            }), 400
        
        # Agregar la nota al estudiante
        estudiantes_db[id_estudiante]['notas'].append(float(nota))
        
        # Calcular el nuevo promedio
        notas = estudiantes_db[id_estudiante]['notas']
        promedio = sum(notas) / len(notas) if notas else 0.0
        estudiantes_db[id_estudiante]['promedio'] = round(promedio, 2)
        
        # Preparar respuesta
        estudiante_actualizado = {
            'id': id_estudiante,
            **estudiantes_db[id_estudiante]
        }
        
        return jsonify({
            'success': True,
            'mensaje': 'Nota agregada correctamente',
            'estudiante': estudiante_actualizado
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'mensaje': f'Error al agregar nota: {str(e)}'
        }), 500


@app.route('/api/estudiantes/<int:id_estudiante>', methods=['DELETE'])
def eliminar_estudiante(id_estudiante):
    """
    Elimina un estudiante del sistema
    Retorna: JSON con mensaje de confirmación
    """
    try:
        # Verificar si el estudiante existe
        if id_estudiante not in estudiantes_db:
            return jsonify({
                'success': False,
                'mensaje': 'Estudiante no encontrado'
            }), 404
        
        # Eliminar el estudiante
        nombre_completo = f"{estudiantes_db[id_estudiante]['nombre']} {estudiantes_db[id_estudiante]['apellido']}"
        del estudiantes_db[id_estudiante]
        
        return jsonify({
            'success': True,
            'mensaje': f'Estudiante {nombre_completo} eliminado correctamente'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'mensaje': f'Error al eliminar estudiante: {str(e)}'
        }), 500


@app.route('/api/estadisticas', methods=['GET'])
def obtener_estadisticas():
    """
    Obtiene estadísticas generales del sistema
    Retorna: JSON con estadísticas
    """
    try:
        total_estudiantes = len(estudiantes_db)
        total_notas = sum(len(e['notas']) for e in estudiantes_db.values())
        
        promedios = [e['promedio'] for e in estudiantes_db.values() if e['promedio'] > 0]
        promedio_general = round(sum(promedios) / len(promedios), 2) if promedios else 0.0
        
        return jsonify({
            'success': True,
            'estadisticas': {
                'total_estudiantes': total_estudiantes,
                'total_notas': total_notas,
                'promedio_general': promedio_general
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'mensaje': f'Error al obtener estadísticas: {str(e)}'
        }), 500


# ============================================
# MANEJO DE ERRORES
# ============================================

@app.errorhandler(404)
def no_encontrado(error):
    """Maneja errores 404"""
    return jsonify({
        'success': False,
        'mensaje': 'Recurso no encontrado'
    }), 404


@app.errorhandler(500)
def error_servidor(error):
    """Maneja errores 500"""
    return jsonify({
        'success': False,
        'mensaje': 'Error interno del servidor'
    }), 500


# ============================================
# PUNTO DE ENTRADA
# ============================================

if __name__ == '__main__':
    print("=" * 50)
    print("🎓 GESTOR DE ESTUDIANTES")
    print("=" * 50)
    print("📍 Servidor iniciado en: http://localhost:5000")
    print("🔄 Presiona CTRL+C para detener el servidor")
    print("=" * 50)
    
    # Ejecutar la aplicación en modo debug
    app.run(debug=True, host='0.0.0.0', port=5000)