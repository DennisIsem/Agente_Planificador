import google.generativeai as genai
import os
import json
import re
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dotenv import load_dotenv


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

load_dotenv()

class GeminiProcessor:
    def __init__(self):
        self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                logger.info("Gemini API configurada")
                
                
                try:
                 
                    available_models = list(genai.list_models())
                    
                   
                    generation_models = []
                    for model in available_models:
                        model_name = model.name
                      
                        if ('gemini' in model_name.lower() and 
                            'embedding' not in model_name.lower() and
                            'imagen' not in model_name.lower() and
                            'veo' not in model_name.lower() and
                            'generate' not in model_name.lower() and
                            'audio' not in model_name.lower() and
                            'live' not in model_name.lower()):
                            generation_models.append(model_name)
                    
                    logger.info(f"Modelos de generación disponibles: {generation_models}")
                    
                   
                    preferred_models = [
                        'models/gemini-2.0-flash',
                        'models/gemini-2.0-flash-001', 
                        'models/gemini-pro-latest',
                        'models/gemini-2.5-flash',
                        'models/gemini-2.5-flash-lite',
                        'models/gemini-2.0-flash-lite',
                        'models/gemini-2.0-flash-lite-001'
                    ]
                    
                    self.model = None
                   
                    for model_name in preferred_models:
                        if model_name in generation_models:
                            try:
                                logger.info(f"Probando modelo: {model_name}")
                                self.model = genai.GenerativeModel(model_name)
                                # Test rápido
                                response = self.model.generate_content("Test")
                                if response.text:
                                    logger.info(f"Modelo seleccionado: {model_name}")
                                    break
                            except Exception:
                                continue
                    
                    # Si ningún modelo preferido funciona, usar el primer modelo de generación disponible
                    if self.model is None and generation_models:
                        first_gen_model = generation_models[0]
                        logger.info(f"Usando primer modelo de generación disponible: {first_gen_model}")
                        self.model = genai.GenerativeModel(first_gen_model)
                    elif self.model is None:
                        raise Exception("No hay modelos de generación disponibles")
                            
                except Exception as model_error:
                    logger.error(f"Error configurando modelo: {model_error}")
                    self.available = False
                    return
                
               
                self.generation_config = {
                    "temperature": 0.2,
                    "top_p": 0.8,
                    "top_k": 40,
                    "max_output_tokens": 1024,
                }
                
                self.safety_settings = [
                    {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                    {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                    {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                    {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                ]
                
               
                try:
                    response = self.model.generate_content(
                        "Responde 'OK' si estás funcionando.",
                        generation_config=self.generation_config,
                        safety_settings=self.safety_settings
                    )
                    self.available = "OK" in response.text
                    logger.info("Conexión a Gemini verificada")
                except Exception as e:
                    logger.warning(f"Test de conexión falló: {e}")
                    self.available = True  
                
            except Exception as e:
                logger.error(f"Error configurando Gemini: {e}")
                self.available = False
        else:
            logger.warning("GEMINI_API_KEY no encontrada en variables de entorno")
            self.available = False
    
    def procesar_texto_avanzado(self, texto: str) -> Dict[str, Any]:
        
        if not self.available:
            return None
        
        try:
            
            prompt = f"""
            ANALIZA este texto de un estudiante y extrae SOLO información educativa relevante:

            TEXTO: "{texto}"

            RESPUESTA EN FORMATO JSON con estos campos exactos:
            {{
                "materia": "string (ej: 'Biología', 'Matemáticas')",
                "fecha_limite": "YYYY-MM-DD o null",
                "tiempo_disponible_diario": número,
                "dificultad": 1, 2 o 3,
                "nivel_energia": 1, 2 o 3,
                "temas_especificos": ["tema1", "tema2"],
                "estado_animo": "string",
                "urgencia": "baja, media o alta",
                "estilo_aprendizaje": "visual, auditivo, kinestesico, lectura_escritura o mixto"
            }}

            INSTRUCCIONES:
            - Si no hay información clara para un campo, usa null
            - Para 'materia': extrae SOLO el nombre de la materia, no frases como "me preparo"
            - Para 'fecha': convierte fechas relativas a formato YYYY-MM-DD
            - Para 'dificultad': 1=fácil, 2=medio, 3=difícil
            - Para 'energía': 1=baja, 2=media, 3=alta

            Responde SOLO con el JSON válido, sin texto adicional.
            """
            
            logger.info("Enviando prompt a Gemini...")
            
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            respuesta_texto = response.text
            logger.info("Respuesta recibida de Gemini")
            
            # Procesar respuesta
            datos = self._procesar_respuesta_gemini(respuesta_texto)
            datos_validados = self._validar_y_completar_datos(datos)
            
            logger.info(f"Datos extraídos: {len(datos_validados)} campos")
            return datos_validados
            
        except Exception as e:
            logger.error(f"Error en procesar_texto_avanzado: {e}")
            return None
    
    def generar_recomendaciones_personalizadas(self, perfil_estudiante: Dict) -> List[str]:
        """Genera recomendaciones personalizadas"""
        if not self.available:
            return self._recomendaciones_por_defecto(perfil_estudiante)
        
        try:
            prompt = f"""
            Eres un tutor educativo. Genera 4 recomendaciones ESPECÍFICAS para este estudiante:

            PERFIL: {perfil_estudiante}

            REQUISITOS:
            - Máximo 15 palabras por recomendación
            - Basadas en pedagogía educativa
            - Adaptadas a su perfil específico
            - Prácticas y accionables

            Responde SOLO con las 4 recomendaciones, una por línea, sin numeración.
            """
            
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            recomendaciones = self._procesar_recomendaciones(response.text)
            return recomendaciones[:4]
            
        except Exception as e:
            logger.error(f"Error generando recomendaciones: {e}")
            return self._recomendaciones_por_defecto(perfil_estudiante)
    
    def analizar_estilo_aprendizaje(self, texto: str) -> str:
        """Analiza estilo de aprendizaje"""
        if not self.available:
            return "mixto"
        
        try:
            prompt = f"""
            Analiza el estilo de aprendizaje predominante en este texto: "{texto}"
            
            Opciones: visual, auditivo, kinestesico, lectura_escritura, mixto
            
            Responde con EXACTAMENTE UNA palabra.
            """
            
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            estilo = response.text.strip().lower()
            estilos_validos = ['visual', 'auditivo', 'kinestesico', 'lectura_escritura', 'mixto']
            return estilo if estilo in estilos_validos else 'mixto'
            
        except Exception as e:
            logger.error(f"Error analizando estilo aprendizaje: {e}")
            return "mixto"
    
    def _procesar_respuesta_gemini(self, texto: str) -> Dict[str, Any]:
        """Procesamiento robusto de respuestas"""
        try:
            # Limpiar respuesta
            texto_limpio = re.sub(r'```json\s*|\s*```', '', texto)
            texto_limpio = re.sub(r'^[^{]*', '', texto_limpio)
            texto_limpio = re.sub(r'[^}]*$', '', texto_limpio)
            texto_limpio = texto_limpio.strip()
            
            return json.loads(texto_limpio)
                
        except json.JSONDecodeError:
            logger.warning("JSON inválido de Gemini, usando fallback")
            return self._extraer_campos_fallback(texto)
        except Exception as e:
            logger.error(f"Error procesando respuesta: {e}")
            return {}
    
    def _extraer_campos_fallback(self, texto: str) -> Dict[str, Any]:
       
        campos = {}
        
        
        patrones_materia = [
            r'estudiar\s+([^\.\n,]+)',
            r'examen\s+de\s+([^\.\n,]+)',
            r'materia\s+de\s+([^\.\n,]+)',
            r'(\bBiología\b|\bMatemáticas\b|\bFísica\b|\bQuímica\b|\bHistoria\b)',
        ]
        
        for patron in patrones_materia:
            match = re.search(patron, texto, re.IGNORECASE)
            if match:
                materia = match.group(1).strip()
                # Filtrar palabras no deseadas
                palabras_no_deseadas = ['me preparo', 'necesito', 'quiero', 'tengo', 'para', 'el', 'de', 'la']
                if materia.lower() not in [p.lower() for p in palabras_no_deseadas]:
                    campos['materia'] = materia.title()
                    break
        
        return campos
    
    def _validar_y_completar_datos(self, datos: Dict) -> Dict:
        """Valida y completa datos"""
        defaults = {
            'materia': 'Estudio general',
            'fecha_limite': (datetime.now() + timedelta(days=7)).strftime('%Y-%m-%d'),
            'tiempo_disponible_diario': 2.0,
            'dificultad': 2,
            'nivel_energia': 2,
            'temas_especificos': [],
            'estado_animo': 'neutral',
            'urgencia': 'media',
            'estilo_aprendizaje': 'mixto'
        }
        
        resultado = defaults.copy()
        resultado.update({k: v for k, v in datos.items() if v is not None})
        
        return resultado
    
    def _recomendaciones_por_defecto(self, perfil: Dict) -> List[str]:
        """Recomendaciones por defecto"""
        materia = perfil.get('materia', 'la materia')
        return [
            f"Comienza con un repaso general de {materia}",
            "Haz pausas activas cada 45 minutos",
            "Practica con ejercicios de aplicación práctica",
            "Crea resúmenes de los conceptos clave"
        ]
    
    def _procesar_recomendaciones(self, texto: str) -> List[str]:
        """Procesa recomendaciones"""
        lineas = [line.strip() for line in texto.split('\n') if line.strip()]
        
        recomendaciones = []
        for linea in lineas:
            linea_limpia = re.sub(r'^[\d\-•*]\s*', '', linea)
            if len(linea_limpia) > 10 and not linea_limpia.startswith('```'):
                recomendaciones.append(linea_limpia)
        
        return recomendaciones