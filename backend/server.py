from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from agente_planificador import AgentePlanificadorEstudio
from procesador_lenguaje import ProcesadorLenguajeNatural
import datetime
import json
import random
import os
import logging
import sys
from dotenv import load_dotenv


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('gemini_debug.log')
    ]
)


load_dotenv()


app = Flask(__name__, static_folder='../frontend')
CORS(app)  


agente = AgentePlanificadorEstudio()
procesador_lenguaje = ProcesadorLenguajeNatural()


try:
    from gemini_processor import GeminiProcessor
    from gemini_prompts import GeminiPrompts
    
    gemini_processor = GeminiProcessor()
    GEMINI_AVAILABLE = gemini_processor.available
    
    if GEMINI_AVAILABLE:
        print("✅ Gemini AI integrado y CONFIGURADO CORRECTAMENTE")
        print(f"   - Temperature: 0.2")
        print(f"   - Max tokens: 1024") 
        print(f"   - Safety settings: Activados")
        print(f"   - Prompts especializados: Cargados")
    else:
        print("⚠️ Gemini no disponible - usando procesador básico")
        
except ImportError as e:
    print(f" Error importando módulos Gemini: {e}")
    gemini_processor = None
    GEMINI_AVAILABLE = False
except Exception as e:
    print(f" Error inicializando Gemini: {e}")
    gemini_processor = None
    GEMINI_AVAILABLE = False


RECOMENDACIONES_VARIADAS = {
    "ejercicios": [
        "Resolver problemas tipo examen",
        "Practicar con ejercicios desafiantes",
        "Hacer simulacros con tiempo límite",
        "Revisar ejercicios de años anteriores",
        "Aplicar conceptos en casos prácticos",
        "Resolver problemas con diferentes enfoques",
        "Practicar con material complementario",
        "Hacer ejercicios de aplicación real",
        "Resolver problemas paso a paso",
        "Practicar con exámenes simulados",
        "Desarrollar problemas creativos",
        "Aplicar métodos de solución alternativos",
        "Practicar con problemas de alta complejidad",
        "Resolver casos de estudio prácticos"
    ],
    "repaso": [
        "Revisar apuntes y resúmenes",
        "Hacer mapas conceptuales",
        "Repasar fórmulas clave",
        "Revisar conceptos fundamentales",
        "Hacer resúmenes visuales",
        "Repasar teoría con ejemplos",
        "Revisar dudas anteriores",
        "Hacer flashcards de conceptos",
        "Repasar puntos débiles",
        "Consolidar aprendizaje previo",
        "Revisar errores comunes",
        "Repasar metodologías importantes",
        "Revisar conceptos clave del tema",
        "Repasar aplicaciones prácticas"
    ],
    "teoria": [
        "Estudiar conceptos teóricos",
        "Leer material de referencia",
        "Analizar casos de estudio",
        "Profundizar en fundamentos",
        "Revisar demostraciones",
        "Estudiar aplicaciones prácticas",
        "Analizar ejemplos detallados",
        "Revisar bibliografía recomendada",
        "Estudiar metodologías",
        "Analizar conceptos avanzados",
        "Estudiar marco teórico",
        "Revisar postulados clave",
        "Analizar teorías relacionadas",
        "Estudiar fundamentos conceptuales"
    ],
    "practica": [
        "Aplicar conceptos en ejercicios",
        "Practicar con casos reales",
        "Desarrollar proyectos prácticos",
        "Implementar soluciones",
        "Practicar habilidades específicas",
        "Resolver problemas complejos",
        "Aplicar metodologías aprendidas",
        "Desarrollar ejemplos prácticos",
        "Practicar técnicas avanzadas",
        "Implementar lo aprendido",
        "Realizar experimentos prácticos",
        "Aplicar en contextos reales",
        "Practicar con herramientas específicas",
        "Desarrollar aplicaciones prácticas"
    ]
}

def obtener_recomendacion_aleatoria(tipo_actividad):
 
    if tipo_actividad in RECOMENDACIONES_VARIADAS:
        return random.choice(RECOMENDACIONES_VARIADAS[tipo_actividad])
    return "Estudiar contenido del tema"

def generar_sesiones_dia(dia, plan_diario, hora_inicio="18:00"):
    
    sesiones = []
    hora_actual = hora_inicio
    
   
    for i in range(plan_diario['bloques_con_descanso']):
        inicio = hora_actual
        
        
        hora_dt = datetime.datetime.strptime(hora_actual, '%H:%M')
        fin_dt = hora_dt + datetime.timedelta(minutes=plan_diario['duracion_estudio'])
        fin = fin_dt.strftime('%H:%M')
        
       
        tipo_actividad = ["ejercicios", "repaso", "teoria", "practica"][i % 4]
        actividad = tipo_actividad.capitalize()
        
        
        notas = obtener_recomendacion_aleatoria(tipo_actividad)
        
        sesiones.append({
            'fecha': dia['fecha'],
            'inicio': inicio,
            'fin': fin,
            'actividad': actividad,
            'tema': dia.get('tema_principal', dia['enfoque']),
            'notas': notas,
            'tipo': 'con_descanso'
        })
        
       
        if i < plan_diario['bloques_con_descanso'] - 1:
            hora_actual_dt = fin_dt + datetime.timedelta(minutes=plan_diario['duracion_descanso'])
            hora_actual = hora_actual_dt.strftime('%H:%M')
        else:
            hora_actual = fin
    
    
    for i in range(plan_diario['bloques_extra']):
        inicio = hora_actual
        
        hora_dt = datetime.datetime.strptime(hora_actual, '%H:%M')
        fin_dt = hora_dt + datetime.timedelta(minutes=plan_diario['duracion_estudio'])
        fin = fin_dt.strftime('%H:%M')
        
       
        tipo_actividad = ["practica", "ejercicios", "repaso"][i % 3]
        actividad = f"{tipo_actividad.capitalize()} (Extra)"
        
        notas = obtener_recomendacion_aleatoria(tipo_actividad)
        
        sesiones.append({
            'fecha': dia['fecha'],
            'inicio': inicio,
            'fin': fin,
            'actividad': actividad,
            'tema': dia.get('tema_principal', dia['enfoque']),
            'notas': notas,
            'tipo': 'extra'
        })
        
        hora_actual = fin
        
    return sesiones


@app.route('/')
def serve_frontend():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static_files(path):
    return send_from_directory(app.static_folder, path)


@app.route('/api/procesar-lenguaje', methods=['POST'])
def procesar_lenguaje_natural():
    
    try:
        data = request.get_json()
        texto = data.get('texto', '').strip()
        
        if not texto:
            return jsonify({
                'success': False,
                'error': 'No se proporcionó texto'
            }), 400
        
        logging.info(f" Procesando texto: {texto}")
        
        datos_extraidos = {}
        fuente = "basico"
        razonamiento = ""
        recomendaciones_personalizadas = []
        estilo_aprendizaje = "mixto"
        estado_animo = "neutral"
        urgencia = "media"
        
        # INTENTAR CON GEMINI PRIMERO (si está disponible)
        if GEMINI_AVAILABLE:
            logging.info(" Intentando procesar con Gemini...")
            try:
                datos_gemini = gemini_processor.procesar_texto_avanzado(texto)
                
                if datos_gemini and datos_gemini.get('materia'):  
                    datos_extraidos = datos_gemini
                    fuente = "gemini_ia"
                    razonamiento = "✅ Analicé tu situación con IA avanzada de Google Gemini"
                    
                    # Enriquecer con análisis de estilo de aprendizaje
                    estilo_aprendizaje = gemini_processor.analizar_estilo_aprendizaje(texto)
                    datos_extraidos['estilo_aprendizaje'] = estilo_aprendizaje
                    razonamiento += f". Detecté que tu estilo de aprendizaje es {estilo_aprendizaje}."
                    
                    # Generar recomendaciones personalizadas
                    perfil_completo = {
                        **datos_extraidos,
                        'dias_restantes': 7
                    }
                    recomendaciones_personalizadas = gemini_processor.generar_recomendaciones_personalizadas(perfil_completo)
                    if recomendaciones_personalizadas:
                        razonamiento += " Generé recomendaciones personalizadas basadas en tu perfil."
                
                else:
                    logging.warning("⚠️ Gemini no devolvió datos válidos, usando procesador básico")
                    fuente = "basico"
                    
            except Exception as e:
                logging.error(f" Error con Gemini: {e}")
                fuente = "basico"
                razonamiento = f"⚠️ Gemini encontró un error, usando procesador básico"
        
        # FALLBACK a procesador básico si Gemini no está disponible o falló
        if not datos_extraidos or fuente == "basico":
            logging.info(" Usando procesador básico...")
            datos_basicos = procesador_lenguaje.procesar_texto(texto)
            if datos_basicos and any(datos_basicos.values()):  # Solo usar si el procesador básico extrajo algo
                datos_extraidos = datos_basicos
                fuente = "procesador_basico"
                if not razonamiento:  # Solo agregar si no hay mensaje de error previo
                    razonamiento = " Analicé tu texto con reglas básicas."
            else:
                # Si ningún procesador extrajo datos, crear estructura vacía
                datos_extraidos = {}
                if not razonamiento:  # Solo agregar si no hay mensaje de error previo
                    razonamiento = " No pude extraer información específica. Por favor, usa el formulario manual."
        
        # Mostrar qué datos se extrajeron
        if datos_extraidos:
            info_extraida = []
            if datos_extraidos.get('materia'):
                info_extraida.append(f"materia: {datos_extraidos['materia']}")
            if datos_extraidos.get('fecha_limite'):
                info_extraida.append(f"fecha: {datos_extraidos['fecha_limite']}")
            if datos_extraidos.get('tiempo_disponible_diario'):
                info_extraida.append(f"tiempo: {datos_extraidos['tiempo_disponible_diario']}h")
            if datos_extraidos.get('dificultad'):
                info_extraida.append(f"dificultad: {datos_extraidos['dificultad']}/3")
            if datos_extraidos.get('temas_especificos'):
                info_extraida.append(f"temas: {', '.join(datos_extraidos['temas_especificos'])}")
            
            if info_extraida:
                razonamiento += f" Extraje: {', '.join(info_extraida)}"
        
        # Intentar generar plan si tenemos datos mínimos
        plan_generado = None
        if datos_extraidos.get('materia') and datos_extraidos.get('fecha_limite'):
            try:
                
                datos_completos = {
                    'materia': datos_extraidos['materia'],
                    'fecha_limite': datos_extraidos['fecha_limite'],
                    'tiempo_disponible_diario': datos_extraidos.get('tiempo_disponible_diario', 2),
                    'dificultad': datos_extraidos.get('dificultad', 2),
                    'nivel_energia': datos_extraidos.get('nivel_energia', 2),
                    'hora_inicio': '18:00',
                    'temas_especificos': datos_extraidos.get('temas_especificos', [])
                }
                
                resultado = agente.ejecutar(datos_completos)
                plan_generado = resultado
                razonamiento += f"\n\n✅ Plan generado automáticamente para {datos_extraidos['materia']} con {resultado['plan_general']['dias_estudio']} días de estudio."
                
            except Exception as e:
                razonamiento += f"\n\n⚠️ Se extrajo la información pero hubo un error generando el plan: {str(e)}"
        
        # Preparar respuesta final
        respuesta = {
            'success': True,
            'datosExtraidos': datos_extraidos,
            'planGenerado': plan_generado,
            'razonamiento': razonamiento,
            'fuente': fuente,
            'recomendacionesPersonalizadas': recomendaciones_personalizadas,
            'estiloAprendizaje': estilo_aprendizaje,
            'estadoAnimo': estado_animo,
            'urgencia': urgencia,
            'geminiDisponible': GEMINI_AVAILABLE
        }
        
        logging.info(f" Procesamiento completado. Fuente: {fuente}, Datos extraídos: {len(datos_extraidos)} campos")
        return jsonify(respuesta)
        
    except Exception as e:
        logging.error(f" Error en procesar_lenguaje_natural: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Error procesando el texto: {str(e)}'
        }), 500

@app.route('/api/generar-plan', methods=['POST'])
def generar_plan_desde_formulario():
    """Endpoint para generar plan desde formulario"""
    try:
        data = request.get_json()
        
        # Validar datos requeridos
        if not data.get('materia'):
            return jsonify({
                'success': False,
                'error': 'La materia es requerida'
            }), 400
        
        if not data.get('fecha_limite'):
            return jsonify({
                'success': False,
                'error': 'La fecha límite es requerida'
            }), 400
        
        logging.info(f" Generando plan para: {data['materia']} - {data['fecha_limite']}")
        
        # Ejecutar el agente
        resultado = agente.ejecutar(data)
        
        # Generar recomendaciones personalizadas con Gemini si está disponible
        recomendaciones_personalizadas = []
        if GEMINI_AVAILABLE:
            try:
                perfil_estudiante = {
                    'materia': data['materia'],
                    'dificultad': data.get('dificultad', 2),
                    'tiempo_disponible_diario': data.get('tiempo_disponible_diario', 2),
                    'dias_restantes': resultado['plan_general']['dias_estudio'],
                    'temas_especificos': data.get('temas_especificos', []),
                    'nivel_energia': data.get('nivel_energia', 2)
                }
                recomendaciones_personalizadas = gemini_processor.generar_recomendaciones_personalizadas(perfil_estudiante)
                logging.info(f"✅ Recomendaciones generadas: {len(recomendaciones_personalizadas)}")
            except Exception as e:
                logging.error(f" Error generando recomendaciones: {e}")
                # Continuar sin recomendaciones personalizadas
        
        respuesta = {
            'success': True,
            'plan': resultado,
            'razonamiento': resultado.get('razonamiento_texto', 'Plan generado exitosamente'),
            'geminiDisponible': GEMINI_AVAILABLE
        }
        
        if recomendaciones_personalizadas:
            respuesta['recomendacionesPersonalizadas'] = recomendaciones_personalizadas
        
        logging.info(f"✅ Plan generado exitosamente para {data['materia']}")
        return jsonify(respuesta)
        
    except Exception as e:
        logging.error(f" Error en generar_plan_desde_formulario: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Error generando el plan: {str(e)}'
        }), 500

@app.route('/api/estado-gemini', methods=['GET'])
def estado_gemini():
    """Endpoint para verificar el estado de Gemini"""
    estado_detallado = {
        'gemini_disponible': GEMINI_AVAILABLE,
        'mensaje': 'Gemini AI está disponible y configurado' if GEMINI_AVAILABLE else 'Gemini AI no está disponible',
        'configuracion': {
            'temperature': 0.2,
            'max_tokens': 1024,
            'safety_settings': 'activados'
        } if GEMINI_AVAILABLE else {}
    }
    return jsonify(estado_detallado)

@app.route('/api/debug-gemini', methods=['POST'])
def debug_gemini():
    """Endpoint de diagnóstico para Gemini"""
    try:
        data = request.get_json()
        texto = data.get('texto', '')
        
        debug_info = {
            'gemini_available': GEMINI_AVAILABLE,
            'texto_entrada': texto,
            'api_key_set': bool(os.getenv('GEMINI_API_KEY')),
            'gemini_processor_type': str(type(gemini_processor)) if gemini_processor else None
        }
        
        
        if GEMINI_AVAILABLE and gemini_processor:
            try:
                test_result = gemini_processor.procesar_texto_avanzado(texto)
                debug_info['gemini_test_result'] = test_result
                debug_info['gemini_test_success'] = bool(test_result and test_result.get('materia'))
            except Exception as e:
                debug_info['gemini_error'] = str(e)
        
        
        basic_result = procesador_lenguaje.procesar_texto(texto)
        debug_info['basic_processor_result'] = basic_result
        
        return jsonify({
            'success': True,
            'debug_info': debug_info
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

def exportar_csv(plan):
    
    csv_data = "Fecha,Inicio,Fin,Actividad,Tema,Notas,Tipo\n"
    for dia in plan['calendario_completo']:
        sesiones = generar_sesiones_dia(dia, plan['plan_diario'])
        for sesion in sesiones:
            csv_data += f"{sesion['fecha']},{sesion['inicio']},{sesion['fin']},{sesion['actividad']},{sesion['tema']},{sesion['notas']},{sesion['tipo']}\n"
    return csv_data

def exportar_ics(plan):
    
    ics_content = """BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Agente Planificador de Estudio//ES
CALSCALE:GREGORIAN
METHOD:PUBLISH\n"""
    
    for dia in plan['calendario_completo']:
        sesiones = generar_sesiones_dia(dia, plan['plan_diario'])
        for i, sesion in enumerate(sesiones):
            # Formatear fechas para ICS
            fecha = sesion['fecha'].replace('-', '')
            inicio = sesion['inicio'].replace(':', '') + '00'
            fin = sesion['fin'].replace(':', '') + '00'
            
            ics_content += f"""BEGIN:VEVENT
UID:{fecha}-{i}@agente-planificador
DTSTAMP:{datetime.datetime.now().strftime('%Y%m%dT%H%M%SZ')}
DTSTART:{fecha}T{inicio}
DTEND:{fecha}T{fin}
SUMMARY:Estudio {plan['plan_general']['materia']} - {sesion['actividad']}
DESCRIPTION:{sesion['notas']} - Tema: {sesion['tema']}
LOCATION:Estudio
END:VEVENT\n"""
    
    ics_content += "END:VCALENDAR"
    return ics_content

def exportar_texto(plan):
   
    texto = f"PLAN DE ESTUDIO - {plan['plan_general']['materia'].upper()}\n"
    texto += "=" * 50 + "\n\n"
    
    texto += f"Materia: {plan['plan_general']['materia']}\n"
    texto += f"Días de estudio: {plan['plan_general']['dias_estudio']}\n"
    texto += f"Estrategia: {plan['plan_general']['estrategia']}\n"
    texto += f"Acción inmediata: {plan['plan_general']['accion_inmediata']}\n"
    texto += f"Eficiencia de tiempo: {plan['plan_general']['eficiencia_tiempo']:.1f}%\n\n"
    
    texto += "DETALLES DIARIOS:\n"
    texto += "-" * 30 + "\n"
    texto += f"• Bloques con descanso: {plan['plan_diario']['bloques_con_descanso']} sesiones\n"
    texto += f"• Bloques extra: {plan['plan_diario']['bloques_extra']} sesiones\n"
    texto += f"• Duración por bloque: {plan['plan_diario']['duracion_estudio']}min\n"
    texto += f"• Descanso: {plan['plan_diario']['duracion_descanso']}min\n\n"
    
    texto += "CALENDARIO DE ESTUDIO:\n"
    texto += "-" * 30 + "\n"
    
    for dia in plan['calendario_completo']:
        texto += f"\n{dia['fecha']} - {dia['enfoque']}\n"
        sesiones = generar_sesiones_dia(dia, plan['plan_diario'])
        for sesion in sesiones:
            texto += f"  {sesion['inicio']}-{sesion['fin']}: {sesion['actividad']} - {sesion['tema']}\n"
            texto += f"    Notas: {sesion['notas']}\n"
    
    if plan['alertas']:
        texto += "\nALERTAS:\n"
        for alerta in plan['alertas']:
            texto += f"⚠️ {alerta}\n"
    
    return texto

@app.route('/api/exportar-plan', methods=['POST'])
def exportar_plan():
    
    try:
        data = request.get_json()
        formato = data.get('formato', 'txt')
        plan = data.get('plan', {})
        
        if formato == 'csv':
            contenido = exportar_csv(plan)
            mimetype = 'text/csv'
            filename = f"plan_estudio_{plan['plan_general']['materia']}.csv"
        
        elif formato == 'ics':
            contenido = exportar_ics(plan)
            mimetype = 'text/calendar'
            filename = f"plan_estudio_{plan['plan_general']['materia']}.ics"
        
        elif formato == 'json':
            contenido = json.dumps(plan, indent=2, ensure_ascii=False)
            mimetype = 'application/json'
            filename = f"plan_estudio_{plan['plan_general']['materia']}.json"
        
        else:  # txt
            contenido = exportar_texto(plan)
            mimetype = 'text/plain'
            filename = f"plan_estudio_{plan['plan_general']['materia']}.txt"
        
        return jsonify({
            'success': True,
            'contenido': contenido,
            'mimetype': mimetype,
            'filename': filename
        })
        
    except Exception as e:
        logging.error(f" Error exportando plan: {str(e)}")
        return jsonify({
            'success': False,
            'error': f'Error exportando el plan: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🚀 Iniciando Agente Planificador de Estudio CON GEMINI MEJORADO...")
    print(f"🤖 Gemini AI: {'✅ DISPONIBLE Y CONFIGURADO' if GEMINI_AVAILABLE else '❌ NO DISPONIBLE'}")
    print("🌐 Servidor FULLSTACK corriendo en: http://localhost:5000")
    print("📱 Abre tu navegador y ve a la URL de arriba")
    print("⏹️  Presiona Ctrl+C para detener el servidor")
    print(f"📝 Logs detallados en: gemini_debug.log")
    
    if GEMINI_AVAILABLE:
        print("\n✨ Características Gemini Activadas:")
        print("   - Prompts especializados para educación")
        print("   - Análisis de estilo de aprendizaje")
        print("   - Recomendaciones personalizadas")
        print("   - Manejo robusto de errores")
        print("   - Endpoint de diagnóstico: /api/debug-gemini")
    else:
        print("\n💡 Para activar Gemini AI:")
        print("1. Obtén una API key gratis en: https://makersuite.google.com/app/apikey")
        print("2. Crea un archivo .env con: GEMINI_API_KEY=AIzaSyDAMrq9Mi2kj3tLARFfix74pShzOhSdJJs")
        print("3. Asegúrate de tener gemini_prompts.py en la misma carpeta")
        print("4. Reinicia el servidor")
    
    app.run(debug=True, host='0.0.0.0', port=5000)