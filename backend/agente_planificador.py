import datetime
import json
from typing import Dict, List, Any
import random

class AgentePlanificadorEstudio:
    def __init__(self):
        self.reglas_decision = self._inicializar_reglas()
        self.plan_generado = None
        self.historial_planes = []
        self.recomendaciones = self._inicializar_recomendaciones()
    
    def _inicializar_reglas(self) -> Dict[str, Any]:
        
        return {
            "tiempo_minimo_por_dificultad": {
                1: 2,  # horas mínimas para dificultad fácil
                2: 4,  # horas mínimas para dificultad media  
                3: 6   # horas mínimas para dificultad alta
            },
            "bloques_estudio": {
                1: {"estudio": 25, "descanso": 5},   # energía baja
                2: {"estudio": 45, "descanso": 15},  # energía media (60 min total)
                3: {"estudio": 50, "descanso": 10}   # energía alta
            },
            "porcentaje_ejercicios_dificiles": {
                "urgente": 0.7,  
                "normal": 0.5  
            }
        }
    
    def _inicializar_recomendaciones(self) -> Dict[str, List[str]]:
        
        return {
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
    
    def observar(self, entrada_usuario: Dict[str, Any]) -> Dict[str, Any]:
       
        datos_validados = {}
        
        
        datos_validados["materia"] = entrada_usuario.get("materia", "Sin especificar").strip()
        if not datos_validados["materia"]:
            datos_validados["materia"] = "Estudio general"
        
        
        fecha_limite_str = entrada_usuario.get("fecha_limite")
        try:
            if isinstance(fecha_limite_str, str):
                datos_validados["fecha_limite"] = datetime.datetime.strptime(fecha_limite_str, "%Y-%m-%d").date()
            else:
                datos_validados["fecha_limite"] = fecha_limite_str
        except:
            
            datos_validados["fecha_limite"] = datetime.date.today() + datetime.timedelta(days=7)
        
        
        tiempo_disponible = entrada_usuario.get("tiempo_disponible_diario", 2)
        datos_validados["tiempo_disponible_diario"] = max(1, min(8, tiempo_disponible))
        
       
        dificultad = entrada_usuario.get("dificultad", 2)
        datos_validados["dificultad"] = max(1, min(3, dificultad))
        
       
        energia = entrada_usuario.get("nivel_energia", 2)
        datos_validados["nivel_energia"] = max(1, min(3, energia))
        
       
        datos_validados["hora_inicio"] = entrada_usuario.get("hora_inicio", "18:00")
        
       
        temas_especificos = entrada_usuario.get("temas_especificos", [])
        pesos_temas = entrada_usuario.get("pesos_temas", [1] * len(temas_especificos))
        
       
        datos_validados["temas_con_pesos"] = []
        for i, tema in enumerate(temas_especificos):
            peso = pesos_temas[i] if i < len(pesos_temas) else 1
            datos_validados["temas_con_pesos"].append({
                "nombre": tema,
                "peso": max(1, min(3, peso))  
            })
        
        return datos_validados
    
    def razonar(self, datos_observados: Dict[str, Any]) -> Dict[str, Any]:
      
        hoy = datetime.date.today()
        dias_restantes = (datos_observados["fecha_limite"] - hoy).days
        dias_restantes = max(1, dias_restantes)
        
       
        tiempo_total_disponible = dias_restantes * datos_observados["tiempo_disponible_diario"]
        tiempo_minimo_requerido = self.reglas_decision["tiempo_minimo_por_dificultad"][datos_observados["dificultad"]]
        
        
        alerta_tiempo_insuficiente = tiempo_total_disponible < tiempo_minimo_requerido
        
        
        if dias_restantes <= 3 and datos_observados["dificultad"] >= 2:
            estrategia = "intensiva"
            porcentaje_ejercicios = self.reglas_decision["porcentaje_ejercicios_dificiles"]["urgente"]
        else:
            estrategia = "normal"
            porcentaje_ejercicios = self.reglas_decision["porcentaje_ejercicios_dificiles"]["normal"]
        
        
        bloques_config = self.reglas_decision["bloques_estudio"][datos_observados["nivel_energia"]]
        
        
        tiempo_total_minutos = datos_observados["tiempo_disponible_diario"] * 60
        duracion_bloque_completo = bloques_config["estudio"] + bloques_config["descanso"]
        bloques_posibles = tiempo_total_minutos // duracion_bloque_completo
        
      
        tiempo_utilizado = bloques_posibles * duracion_bloque_completo
        tiempo_restante = tiempo_total_minutos - tiempo_utilizado
        
        
        bloques_extra = 0
        while tiempo_restante >= bloques_config["estudio"]:
            bloques_extra += 1
            tiempo_utilizado += bloques_config["estudio"]
            tiempo_restante -= bloques_config["estudio"]
        
        bloques_totales = bloques_posibles + bloques_extra
        
       
        eficiencia_tiempo = (tiempo_utilizado / tiempo_total_minutos) * 100
        
       
        if datos_observados["dificultad"] <= 2 and dias_restantes >= 5:
            accion_inmediata = "Hacer resumen general y repaso guiado"
        elif datos_observados["dificultad"] == 3 and dias_restantes <= 2:
            accion_inmediata = "Enfocarse en ejercicios difíciles y práctica intensiva"
        else:
            accion_inmediata = "Estudio balanceado entre teoría y práctica"
        
        # Generar razonamiento textual
        razonamiento = f"""
        Analizando tu situación:
        • Tienes {dias_restantes} días hasta el examen de {datos_observados['materia']}
        • Dificultad: {'Fácil' if datos_observados['dificultad'] == 1 else 'Media' if datos_observados['dificultad'] == 2 else 'Difícil'}
        • Energía: {'Baja' if datos_observados['nivel_energia'] == 1 else 'Media' if datos_observados['nivel_energia'] == 2 else 'Alta'}
        • Tiempo diario: {datos_observados['tiempo_disponible_diario']} horas
        • Bloques: {bloques_totales} sesiones ({bloques_posibles} con descanso + {bloques_extra} extra)
        • Sesiones: {bloques_config['estudio']}min estudio + {bloques_config['descanso']}min descanso
        • Eficiencia: {eficiencia_tiempo:.1f}% del tiempo utilizado
        • Estrategia recomendada: {estrategia.upper()}
        """
        
        if alerta_tiempo_insuficiente:
            razonamiento += f"\n\n⚠️ ALERTA: El tiempo disponible ({tiempo_total_disponible}h) es menor al recomendado ({tiempo_minimo_requerido}h)"
        
        return {
            "dias_restantes": dias_restantes,
            "tiempo_total_disponible": tiempo_total_disponible,
            "tiempo_minimo_requerido": tiempo_minimo_requerido,
            "alerta_tiempo_insuficiente": alerta_tiempo_insuficiente,
            "estrategia": estrategia,
            "porcentaje_ejercicios_dificiles": porcentaje_ejercicios,
            "bloques_config": bloques_config,
            "bloques_posibles": int(bloques_posibles),
            "bloques_extra": int(bloques_extra),
            "bloques_totales": int(bloques_totales),
            "accion_inmediata": accion_inmediata,
            "razonamiento_texto": razonamiento.strip(),
            "tiempo_utilizado_minutos": tiempo_utilizado,
            "eficiencia_tiempo": eficiencia_tiempo
        }
    
    def actuar(self, datos_observados: Dict[str, Any], analisis: Dict[str, Any]) -> Dict[str, Any]:
        
        plan_diario = self._generar_plan_diario(datos_observados, analisis)
        plan_completo = self._generar_calendario_completo(datos_observados, analisis, plan_diario)
        
        
        total_bloques = sum(dia['bloques'] for dia in plan_completo)
        total_horas = (analisis['tiempo_utilizado_minutos'] * analisis['dias_restantes']) / 60
        
        resultado = {
            "plan_general": {
                "materia": datos_observados["materia"],
                "dias_estudio": analisis["dias_restantes"],
                "estrategia": analisis["estrategia"],
                "accion_inmediata": analisis["accion_inmediata"],
                "eficiencia_tiempo": analisis["eficiencia_tiempo"]
            },
            "plan_diario": plan_diario,
            "calendario_completo": plan_completo,
            "alertas": self._generar_alertas(analisis),
            "metricas": {
                "total_bloques": total_bloques,
                "total_horas": round(total_horas, 1),
                "tiempo_utilizado_porcentaje": analisis["eficiencia_tiempo"],
                "bloques_con_descanso": analisis["bloques_posibles"],
                "bloques_extra": analisis["bloques_extra"]
            }
        }
        
        self.plan_generado = resultado
        return resultado
    
    def _generar_plan_diario(self, datos: Dict[str, Any], analisis: Dict[str, Any]) -> Dict[str, Any]:
        """Genera el plan de estudio para un día típico"""
        tiempo_diario = datos["tiempo_disponible_diario"]
        bloques_config = analisis["bloques_config"]
        
        # Distribuir tiempo entre teoría y ejercicios
        tiempo_ejercicios = tiempo_diario * analisis["porcentaje_ejercicios_dificiles"]
        tiempo_teoria = tiempo_diario - tiempo_ejercicios
        
        plan = {
            "bloques_estudio": analisis["bloques_totales"],
            "bloques_con_descanso": analisis["bloques_posibles"],
            "bloques_extra": analisis["bloques_extra"],
            "duracion_estudio": bloques_config["estudio"],
            "duracion_descanso": bloques_config["descanso"],
            "distribucion": {
                "teoria": round(tiempo_teoria, 1),
                "ejercicios_practica": round(tiempo_ejercicios, 1)
            },
            "recomendaciones": self._generar_recomendaciones_diarias(datos, analisis),
            "eficiencia": analisis["eficiencia_tiempo"]
        }
        
        return plan
    
    def _generar_calendario_completo(self, datos: Dict[str, Any], analisis: Dict[str, Any], plan_diario: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Genera el calendario completo hasta la fecha límite"""
        calendario = []
        hoy = datetime.date.today()
        
        # Organizar temas por prioridad
        temas_priorizados = self._priorizar_temas(datos.get("temas_con_pesos", []))
        
        for i in range(analisis["dias_restantes"]):
            fecha = hoy + datetime.timedelta(days=i)
            
            # Asignar tema basado en prioridad y día
            tema_asignado = self._asignar_tema_por_dia(i, temas_priorizados, analisis["dias_restantes"])
            
            # Determinar enfoque del día
            if i == 0:
                enfoque = f"Inicio: {analisis['accion_inmediata']}"
            elif i == analisis["dias_restantes"] - 1:
                enfoque = "Repaso final y ejercicios de consolidación"
            else:
                enfoque = f"Estudio: {tema_asignado}"
            
            dia_plan = {
                "dia": i + 1,
                "fecha": fecha.strftime("%Y-%m-%d"),
                "bloques": plan_diario["bloques_estudio"],
                "enfoque": enfoque,
                "total_horas": datos["tiempo_disponible_diario"],
                "tema_principal": tema_asignado,
                "bloques_con_descanso": plan_diario["bloques_con_descanso"],
                "bloques_extra": plan_diario["bloques_extra"]
            }
            
            calendario.append(dia_plan)
        
        return calendario
    
    def _priorizar_temas(self, temas_con_pesos: List[Dict]) -> List[Dict]:
        
        if not temas_con_pesos:
            return [{"nombre": "Conceptos principales", "peso": 1}]
        
       
        temas_ordenados = sorted(temas_con_pesos, key=lambda x: x["peso"], reverse=True)
        return temas_ordenados
    
    def _asignar_tema_por_dia(self, dia_actual: int, temas_priorizados: List[Dict], total_dias: int) -> str:
      
        if not temas_priorizados:
            return f"Tema {dia_actual + 1}"
        
        
        repeticiones_por_tema = []
        for tema in temas_priorizados:
            repeticiones = tema["peso"]  
            repeticiones_por_tema.extend([tema["nombre"]] * repeticiones)
        
        # Si no hay suficientes repeticiones, repetir la lista
        while len(repeticiones_por_tema) < total_dias:
            repeticiones_por_tema.extend(repeticiones_por_tema)
        
        # Asignar tema del día
        tema_index = dia_actual % len(repeticiones_por_tema)
        return repeticiones_por_tema[tema_index]
    
    def _generar_recomendaciones_diarias(self, datos: Dict[str, Any], analisis: Dict[str, Any]) -> List[str]:
        
        recomendaciones = []
        
        if datos["nivel_energia"] == 1:
            recomendaciones.extend([
                "Toma descansos frecuentes para mantener la concentración",
                "Comienza con los temas más fáciles para ganar confianza",
                "Hidrátate bien durante las sesiones de estudio"
            ])
        elif datos["nivel_energia"] == 3:
            recomendaciones.extend([
                "Aprovecha tu alta energía para temas complejos",
                "Considera sesiones más largas con pausas estratégicas",
                "Repasa al final del día para consolidar el aprendizaje"
            ])
        
        if analisis["estrategia"] == "intensiva":
            recomendaciones.extend([
                "Enfócate en ejercicios prácticos y resolución de problemas",
                "Prioriza los temas que tienen mayor peso en el examen",
                "Realiza simulacros bajo condiciones de tiempo"
            ])
        else:
            recomendaciones.extend([
                "Mantén un ritmo constante de estudio",
                "Combina teoría y práctica en cada sesión",
                "Dedica tiempo a comprender conceptos fundamentales"
            ])
        
        return recomendaciones
    
    def _generar_alertas(self, analisis: Dict[str, Any]) -> List[str]:
       
        alertas = []
        
        if analisis["alerta_tiempo_insuficiente"]:
            alertas.append(
                f"⚠️ ALERTA: Tiempo disponible insuficiente. "
                f"Necesitas al menos {analisis['tiempo_minimo_requerido']} horas totales, "
                f"pero solo tienes {analisis['tiempo_total_disponible']} horas. "
                f"Considera aumentar el tiempo diario o comenzar antes."
            )
        
        if analisis["dias_restantes"] <= 2:
            alertas.append("🕒 Últimos días: Enfócate en repaso y práctica intensiva")
        
        if analisis["eficiencia_tiempo"] < 90:
            alertas.append(f"💡 Sugerencia: Estás utilizando {analisis['eficiencia_tiempo']:.1f}% del tiempo disponible")
        
        return alertas
    
    def _obtener_recomendacion_aleatoria(self, tipo: str) -> str:
        
        if tipo in self.recomendaciones and self.recomendaciones[tipo]:
            return random.choice(self.recomendaciones[tipo])
        return "Estudiar contenido del tema"
    
    def ejecutar(self, entrada_usuario: Dict[str, Any]) -> Dict[str, Any]:
        """Ejecuta el ciclo completo del agente: observar, razonar, actuar"""
        # Fase 1: Observar
        datos_observados = self.observar(entrada_usuario)
        
        # Fase 2: Razonar
        analisis = self.razonar(datos_observados)
        
        # Fase 3: Actuar
        resultado = self.actuar(datos_observados, analisis)
        
        return resultado