"""
Sistema de Gestión de Estudiantes
Backend desarrollado con Flask
"""

from flask import Flask, render_template, request, jsonify
from datetime import datetime
import json
import os

app = Flask(__name__)

# Archivo para almacenar los datos (simulando una base de datos)
DATA_FILE = 'students_data.json'

# ============================================
# FUNCIONES AUXILIARES
# ============================================

def load_students():
    """Carga los estudiantes desde el archivo JSON"""
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_students(students):
    """Guarda los estudiantes en el archivo JSON"""
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(students, f, ensure_ascii=False, indent=2)

def calculate_average(grades):
    """Calcula el promedio de las notas"""
    if not grades:
        return 0
    return round(sum(grades) / len(grades), 2)

def get_status(average):
    """Determina el estado del estudiante según su promedio"""
    if average >= 90:
        return "Excelente"
    elif average >= 80:
        return "Muy Bueno"
    elif average >= 70:
        return "Bueno"
    elif average >= 60:
        return "Aprobado"
    else:
        return "Reprobado"

# ============================================
# RUTAS
# ============================================

@app.route('/')
def index():
    """Renderiza la página principal"""
    return render_template('index.html')

@app.route('/api/students', methods=['GET'])
def get_students():
    """Obtiene todos los estudiantes"""
    try:
        students = load_students()
        return jsonify({
            'success': True,
            'students': students,
            'total': len(students)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/students', methods=['POST'])
def add_student():
    """Agrega un nuevo estudiante"""
    try:
        data = request.get_json()
        
        # Validaciones
        if not data.get('name'):
            return jsonify({
                'success': False,
                'error': 'El nombre es obligatorio'
            }), 400
        
        if not data.get('email'):
            return jsonify({
                'success': False,
                'error': 'El email es obligatorio'
            }), 400
        
        students = load_students()
        
        # Verificar si el email ya existe
        if any(s['email'] == data['email'] for s in students):
            return jsonify({
                'success': False,
                'error': 'Ya existe un estudiante con ese email'
            }), 400
        
        # Crear nuevo estudiante
        new_student = {
            'id': len(students) + 1,
            'name': data['name'],
            'email': data['email'],
            'grades': [],
            'average': 0,
            'status': 'Sin calificar',
            'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        
        students.append(new_student)
        save_students(students)
        
        return jsonify({
            'success': True,
            'message': 'Estudiante agregado exitosamente',
            'student': new_student
        }), 201
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/students/<int:student_id>/grades', methods=['POST'])
def add_grade(student_id):
    """Agrega una nota a un estudiante"""
    try:
        data = request.get_json()
        grade = data.get('grade')
        
        # Validaciones
        if grade is None:
            return jsonify({
                'success': False,
                'error': 'La nota es obligatoria'
            }), 400
        
        try:
            grade = float(grade)
        except ValueError:
            return jsonify({
                'success': False,
                'error': 'La nota debe ser un número'
            }), 400
        
        if grade < 0 or grade > 100:
            return jsonify({
                'success': False,
                'error': 'La nota debe estar entre 0 y 100'
            }), 400
        
        students = load_students()
        
        # Buscar estudiante
        student = next((s for s in students if s['id'] == student_id), None)
        
        if not student:
            return jsonify({
                'success': False,
                'error': 'Estudiante no encontrado'
            }), 404
        
        # Agregar nota
        student['grades'].append(grade)
        
        # Recalcular promedio y estado
        student['average'] = calculate_average(student['grades'])
        student['status'] = get_status(student['average'])
        
        save_students(students)
        
        return jsonify({
            'success': True,
            'message': 'Nota agregada exitosamente',
            'student': student
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Elimina un estudiante"""
    try:
        students = load_students()
        
        # Filtrar estudiante
        students = [s for s in students if s['id'] != student_id]
        
        save_students(students)
        
        return jsonify({
            'success': True,
            'message': 'Estudiante eliminado exitosamente'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Obtiene estadísticas generales"""
    try:
        students = load_students()
        
        if not students:
            return jsonify({
                'success': True,
                'stats': {
                    'total': 0,
                    'average': 0,
                    'approved': 0,
                    'failed': 0
                }
            })
        
        averages = [s['average'] for s in students if s['average'] > 0]
        
        stats = {
            'total': len(students),
            'average': round(sum(averages) / len(averages), 2) if averages else 0,
            'approved': len([s for s in students if s['average'] >= 60]),
            'failed': len([s for s in students if 0 < s['average'] < 60])
        }
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

# ============================================
# EJECUTAR APLICACIÓN
# ============================================

if __name__ == '__main__':
    # Crear archivo de datos si no existe
    if not os.path.exists(DATA_FILE):
        save_students([])
    
    print("\n" + "="*50)
    print("🎓 SISTEMA DE GESTIÓN DE ESTUDIANTES")
    print("="*50)
    print("✅ Servidor iniciado correctamente")
    print("🌐 Abre tu navegador en: http://localhost:5000")
    print("⚠️  Presiona CTRL+C para detener el servidor")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)