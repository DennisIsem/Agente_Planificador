import re
import datetime
from typing import Dict, Any, List

class ProcesadorLenguajeNatural:
    def __init__(self):
        self.patrones = self._inicializar_patrones()
    
    def _inicializar_patrones(self) -> Dict[str, Any]:
        """Inicializa los patrones para extraer información del texto"""
        return {
            'materia': [
                r'estudiar\s+(\w+(?:\s+\w+)*)',
                r'materia\s+de\s+(\w+(?:\s+\w+)*)',
                r'(\w+(?:\s+\w+)*)\s+para',
                r'examen\s+de\s+(\w+(?:\s+\w+)*)',
                r'necesito\s+(\w+(?:\s+\w+)*)'
            ],
            'fecha': [
                r'(\d{1,2}\s+de\s+\w+\s+de\s+\d{4})',
                r'(\d{1,2}[/-]\d{1,2}[/-]\d{4})',
                r'examen\s+el\s+(\d{1,2}\s+de\s+\w+)',
                r'(\d{4}-\d{2}-\d{2})',
                r'(\d{1,2}\s+de\s+\w+)'
            ],
            'tiempo': [
                r'(\d+(?:\.\d+)?)\s*horas?\s+diarias?',
                r'(\d+(?:\.\d+)?)\s*h\s+al\s+día',
                r'tengo\s+(\d+(?:\.\d+)?)\s*horas?',
                r'(\d+(?:\.\d+)?)\s*horas?\s+por\s+día'
            ],
            'dificultad': [
                r'muy\s+difícil|complicado|complejo',
                r'difícil|complejidad',
                r'medio|intermedio|normal',
                r'fácil|sencillo|básico'
            ]
        }
    
    def procesar_texto(self, texto: str) -> Dict[str, Any]:
        """Procesa el texto en lenguaje natural y extrae información"""
        texto = texto.lower().strip()
        
        datos_extraidos = {
            'materia': self._extraer_materia(texto),
            'fecha_limite': self._extraer_fecha(texto),
            'tiempo_disponible_diario': self._extraer_tiempo(texto),
            'dificultad': self._extraer_dificultad(texto),
            'nivel_energia': self._estimar_energia(texto),
            'temas': self._extraer_temas(texto)
        }
        
        # Limpiar datos None
        datos_extraidos = {k: v for k, v in datos_extraidos.items() if v is not None}
        
        return datos_extraidos
    
    def _extraer_materia(self, texto: str) -> str:
        texto_lower = texto.lower()

        patrones_mejorados = [
            r'estudiar\s+(\w+(?:\s+\w+)*)',
            r'materia\s+de\s+(\w+(?:\s+\w+)*)',
            r'examen\s+de\s+(\w+(?:\s+\w+)*)',
            r'(\w+(?:\s+\w+)*)\s+para el examen',
            r'preparo\s+para\s+el\s+examen\s+de\s+(\w+(?:\s+\w+)*)',
            r'(\bBiología\b|\bMatemáticas\b|\bFísica\b|\bQuímica\b|\bHistoria\b|\bLiteratura\b)',
        ]
    
        for patron in patrones_mejorados:
            match = re.search(patron, texto_lower)
            if match:
                return match.group(1).title()
            
                palabras_no_deseadas = ['preparo', 'necesito', 'quiero', 'tengo', 'para', 'el', 'de']


                if materia not in [p.title() for p in palabras_no_deseadas]:
                    return materia
                
        examen_match = re.search(r'examen\s+de\s+(\w+(?:\s+\w+)*)', texto_lower)
        if examen_match:
            return examen_match.group(1).title()

        return None
            
    def _extraer_fecha(self, texto: str) -> str:
        for patron in self.patrones['fecha']:
          match = re.search(patron, texto)
          if match:
            fecha_str = match.group(1)
            try:
                # Obtener año actual
                año_actual = datetime.date.today().year
                
                if 'de' in fecha_str:
                    meses = {
                        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
                        'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
                        'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
                    }
                    partes = fecha_str.split(' de ')
                    if len(partes) >= 2:
                        dia = int(partes[0])
                        mes = meses.get(partes[1].lower(), 1)
                        
                        if len(partes) == 3:
                            año = int(partes[2])
                        else:
                            
                            fecha_propuesta = datetime.date(año_actual, mes, dia)
                            hoy = datetime.date.today()
                            
                            if fecha_propuesta < hoy:
                                año = año_actual + 1
                            else:
                                año = año_actual
                        
                        
                        fecha = datetime.date(año, mes, dia)
                        
                        
                        if fecha.year < año_actual - 2:
                            año = año_actual
                            fecha = datetime.date(año, mes, dia)
                            
                        return fecha.isoformat()
                
                else:
                    # Formatos numéricos
                    for fmt in ['%d/%m/%Y', '%d-%m-%Y', '%Y-%m-%d']:
                        try:
                            fecha = datetime.datetime.strptime(fecha_str, fmt).date()
                            
                            if fecha.year < año_actual - 1:
                                fecha = fecha.replace(year=año_actual)
                                
                            return fecha.isoformat()
                        except:
                            continue
                            
            except Exception as e:
                print(f"Error procesando fecha '{fecha_str}': {e}")
                continue
    
        fecha_por_defecto = datetime.date.today() + datetime.timedelta(days=7)
        return fecha_por_defecto.isoformat()
    
    def _extraer_tiempo(self, texto: str) -> float:
        
        for patron in self.patrones['tiempo']:
            match = re.search(patron, texto)
            if match:
                try:
                    tiempo = float(match.group(1))
                    return min(max(tiempo, 0.5), 8.0)  
                except:
                    continue
        return None
    
    def _extraer_dificultad(self, texto: str) -> int:
        """Extrae el nivel de dificultad"""
        texto = texto.lower()
        
        if any(palabra in texto for palabra in ['muy difícil', 'complicado', 'complejo']):
            return 3
        elif any(palabra in texto for palabra in ['difícil', 'complejidad']):
            return 3
        elif any(palabra in texto for palabra in ['medio', 'intermedio', 'normal']):
            return 2
        elif any(palabra in texto for palabra in ['fácil', 'sencillo', 'básico']):
            return 1
        
        return None
    
    def _estimar_energia(self, texto: str) -> int:
        """Estima el nivel de energía basado en el texto"""
        texto = texto.lower()
        
        if any(palabra in texto for palabra in ['cansado', 'fatiga', 'poca energía', 'agotado', 'tired']):
            return 1
        elif any(palabra in texto for palabra in ['mucha energía', 'energético', 'activo', 'fresh']):
            return 3
        
        return 2  # Por defecto
    
    def _extraer_temas(self, texto: str) -> List[str]:
        """Extrae temas específicos mencionados"""
        temas = []
        
        # Buscar después de palabras clave
        patrones_temas = [
            r'temas?\s*:\s*([^\.]+)',
            r'enfocarme\s+en\s+([^\.]+)',
            r'estudiar\s+([^\.]+?)(?:\s+para|\.)',
            r'contenidos?\s*:\s*([^\.]+)',
            r'temas?\s+específicos?\s*:\s*([^\.]+)'
        ]
        
        for patron in patrones_temas:
            match = re.search(patron, texto)
            if match:
                temas_texto = match.group(1)
                # Separar por comas o "y"
                temas.extend([t.strip().title() for t in re.split(r',|\sy\s', temas_texto) if t.strip()])
                break
        
        return temas if temas else None