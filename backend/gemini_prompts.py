class GeminiPrompts:
    @staticmethod
    def get_extraction_prompt(texto: str) -> str:
     año_actual = datetime.now().year
     return f"""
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

    INSTRUCCIONES ESPECÍFICAS PARA FECHAS:
    - AÑO ACTUAL: {año_actual}
    - Para fechas sin año: Si la fecha ya pasó en {año_actual}, usar {año_actual + 1}
    - Para fechas futuras: Usar {año_actual} o {año_actual + 1} según corresponda
    - Ejemplo: "15 de diciembre" -> Si hoy es después del 15/12/{año_actual}, usar "2025-12-15", sino "2025-12-15"

    
    """


    @staticmethod
    def get_recommendation_prompt(perfil: dict) -> str:
        return f"""
        Eres un tutor pedagógico experto. Genera recomendaciones ESPECÍFICAS para este perfil:

        PERFIL DEL ESTUDIANTE:
        - Materia: {perfil.get('materia', 'No especificada')}
        - Dificultad: {['Fácil', 'Media', 'Difícil'][perfil.get('dificultad', 2)-1]}
        - Tiempo diario: {perfil.get('tiempo_disponible_diario', 2)} horas
        - Días restantes: {perfil.get('dias_restantes', 7)}
        - Estado de ánimo: {perfil.get('estado_animo', 'neutral')}
        - Estilo aprendizaje: {perfil.get('estilo_aprendizaje', 'mixto')}
        - Temas: {', '.join(perfil.get('temas_especificos', []))}
        - Preferencias: {', '.join(perfil.get('preferencias_estudio', []))}

        GENERA 4-6 recomendaciones que sean:
        ✅ CONCRETAS y ACCIONABLES
        ✅ BASADAS en pedagogía comprobada  
        ✅ ADAPTADAS a su estilo de aprendizaje
        ✅ ENFOCADAS en sus metas específicas
        ✅ REALISTAS para su tiempo disponible

        Formato: Lista simple, cada recomendación en una línea, máximo 15 palabras.
        """