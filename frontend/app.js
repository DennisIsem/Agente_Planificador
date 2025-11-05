const API_BASE_URL = 'http://localhost:5000/api';

// Elementos del DOM
const elementos = {
    lenguajeNatural: document.getElementById('inputLenguajeNatural'),
    materia: document.getElementById('inputMateria'),
    fechaExamen: document.getElementById('inputFechaExamen'),
    horaInicio: document.getElementById('inputHoraInicio'),
    dificultad: document.getElementById('selectDificultad'),
    energia: document.getElementById('selectEnergia'),
    tiempoDiario: document.getElementById('inputTiempoDiario'),
    listaTemas: document.getElementById('listaTemas'),
    razonamiento: document.getElementById('razonamientoAgente'),
    planGenerado: document.getElementById('planGenerado'),
    loading: document.getElementById('loadingOverlay'),
    kpisContainer: document.getElementById('kpisContainer'),
    kpiHoras: document.getElementById('kpiHoras'),
    kpiBloques: document.getElementById('kpiBloques'),
    kpiDias: document.getElementById('kpiDias'),
    kpiViabilidad: document.getElementById('kpiViabilidad'),
    contenidoRazonamiento: document.getElementById('contenidoRazonamiento'),
    contenidoHerramientas: document.getElementById('contenidoHerramientas')
};

// Variables globales
let planActual = null;
let temas = [];

// Inicialización
function inicializarApp() {
    // Establecer fecha mínima como hoy
    const hoy = new Date().toISOString().split('T')[0];
    elementos.fechaExamen.min = hoy;
    
    
    const enSieteDias = new Date();
    enSieteDias.setDate(enSieteDias.getDate() + 7);
    elementos.fechaExamen.value = enSieteDias.toISOString().split('T')[0];
    
    // Inicializar editor de temas
    inicializarEditorTemas();
    
    // Verificar estado de Gemini
    verificarEstadoGemini();
    
    console.log(' Agente Planificador inicializado');
}

// Verificar si Gemini está disponible
async function verificarEstadoGemini() {
    try {
        const response = await fetch(`${API_BASE_URL}/estado-gemini`);
        const data = await response.json();
        
        if (data.gemini_disponible) {
            console.log('✅ Gemini AI está disponible');
            
            mostrarBadgeGemini();
        } else {
            console.log(' Gemini no disponible - usando procesador básico');
        }
    } catch (error) {
        console.log('No se pudo verificar estado de Gemini');
    }
}


function mostrarBadgeGemini() {
    const badge = document.createElement('div');
    badge.innerHTML = `
        <div style="position: fixed; top: 10px; right: 10px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 8px 12px; border-radius: 20px; font-size: 12px; font-weight: bold; z-index: 1000; box-shadow: 0 2px 10px rgba(0,0,0,0.2);">
            🤖 Gemini AI Activado
        </div>
    `;
    document.body.appendChild(badge);
}

function mostrarLoading(mostrar) {
    elementos.loading.style.display = mostrar ? 'flex' : 'none';
}


function toggleReasoning() {
    const contenido = elementos.contenidoRazonamiento;
    const icono = elementos.contenidoRazonamiento.previousElementSibling.querySelector('.toggle-icon');
    
    if (contenido.style.display === 'none') {
        contenido.style.display = 'block';
        icono.style.transform = 'rotate(180deg)';
    } else {
        contenido.style.display = 'none';
        icono.style.transform = 'rotate(0deg)';
    }
}

function toggleTools() {
    const contenido = elementos.contenidoHerramientas;
    const icono = elementos.contenidoHerramientas.previousElementSibling.querySelector('.toggle-icon');
    
    if (contenido.style.display === 'none') {
        contenido.style.display = 'block';
        icono.style.transform = 'rotate(180deg)';
    } else {
        contenido.style.display = 'none';
        icono.style.transform = 'rotate(0deg)';
    }
}


function inicializarEditorTemas() {
    
    const temasGuardados = localStorage.getItem('temasEstudio');
    if (temasGuardados) {
        temas = JSON.parse(temasGuardados);
    } else {
        temas = [
            { nombre: 'Ecuaciones lineales', peso: 1 },
            { nombre: 'Sistemas de ecuaciones', peso: 1 }
        ];
    }
    actualizarListaTemas();
}

function actualizarListaTemas() {
    elementos.listaTemas.innerHTML = '';
    
    temas.forEach((tema, index) => {
        const temaElement = document.createElement('div');
        temaElement.className = 'topic-item';
        temaElement.innerHTML = `
            <input type="text" 
                   class="topic-input" 
                   value="${tema.nombre}" 
                   placeholder="Nombre del tema"
                   onchange="actualizarTema(${index}, 'nombre', this.value)">
            <input type="number" 
                   class="topic-input" 
                   value="${tema.peso}" 
                   min="1" max="3"
                   placeholder="Peso"
                   onchange="actualizarTema(${index}, 'peso', parseInt(this.value))">
            <button type="button" class="btn-small" onclick="eliminarTema(${index})">Eliminar</button>
        `;
        elementos.listaTemas.appendChild(temaElement);
    });
    
   
    localStorage.setItem('temasEstudio', JSON.stringify(temas));
}

function agregarTema() {
    temas.push({ nombre: '', peso: 1 });
    actualizarListaTemas();
}

function actualizarTema(index, campo, valor) {
    temas[index][campo] = valor;
    localStorage.setItem('temasEstudio', JSON.stringify(temas));
}

function eliminarTema(index) {
    temas.splice(index, 1);
    actualizarListaTemas();
}

function obtenerTemasFormulario() {
    return temas.filter(tema => tema.nombre.trim() !== '');
}

// Procesar lenguaje natural
async function procesarLenguajeNatural() {
    const texto = elementos.lenguajeNatural.value.trim();
    
    if (!texto) {
        alert('Por favor, describe tu necesidad de estudio');
        return;
    }
    
    mostrarLoading(true);
    
    try {
        const respuesta = await fetch(`${API_BASE_URL}/procesar-lenguaje`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ texto: texto })
        });
        
        const datos = await respuesta.json();
        
        if (datos.success) {
           
            if (datos.datosExtraidos) {
                actualizarFormulario(datos.datosExtraidos);
            }
            
            // Mostrar razonamiento con información de la fuente
            let razonamientoHTML = `
                <p><strong>📝 Texto procesado:</strong> "${texto}"</p>
                <p><strong>🤖 Análisis del agente:</strong> ${datos.razonamiento}</p>
            `;
            
            // Mostrar badge de fuente (Gemini vs Básico)
            if (datos.fuente === 'gemini_ia') {
                razonamientoHTML += `
                    <div style="margin-top: 10px; padding: 8px; background: linear-gradient(135deg, #667eea, #764ba2); color: white; border-radius: 6px; font-size: 12px; text-align: center;">
                        🚀 Procesado con Google Gemini AI
                    </div>
                `;
            } else {
                razonamientoHTML += `
                    <div style="margin-top: 10px; padding: 8px; background: #6b7280; color: white; border-radius: 6px; font-size: 12px; text-align: center;">
                        📝 Procesado con sistema básico
                    </div>
                `;
            }
            
            // Mostrar información extraída
            if (datos.datosExtraidos && Object.keys(datos.datosExtraidos).length > 0) {
                razonamientoHTML += `
                    <div style="margin-top: 10px; padding: 10px; background: #dcfce7; border-radius: 5px;">
                        <strong>✅ Información extraída:</strong><br>
                        ${Object.entries(datos.datosExtraidos).map(([key, value]) => 
                            `<strong>${key}:</strong> ${Array.isArray(value) ? value.join(', ') : value}`
                        ).join(' | ')}
                    </div>
                `;
            }
            
            elementos.razonamiento.innerHTML = razonamientoHTML;
            
            
            mostrarCaracteristicasAvanzadas(datos);
            
            // Mostrar KPIs si hay plan generado
            if (datos.planGenerado) {
                mostrarKPIs(datos.planGenerado);
                mostrarPlanGenerado(datos.planGenerado);
            } else {
                elementos.planGenerado.innerHTML = `
                    <p class="placeholder">✅ Información extraída correctamente. Usa el botón "Generar Plan desde Formulario" para crear tu plan.</p>
                `;
                elementos.kpisContainer.style.display = 'none';
            }
            
        } else {
            throw new Error(datos.error || 'Error al procesar el texto');
        }
        
    } catch (error) {
        console.error('Error:', error);
        elementos.razonamiento.innerHTML = `
            <p style="color: #dc2626;">❌ Error al procesar tu mensaje: ${error.message}</p>
            <p>Por favor, usa el formulario manual para generar tu plan.</p>
        `;
    } finally {
        mostrarLoading(false);
    }
}

//Mostrar características avanzadas de Gemini
function mostrarCaracteristicasAvanzadas(datos) {
    
    if (datos.recomendacionesPersonalizadas && datos.recomendacionesPersonalizadas.length > 0) {
        let htmlRecomendaciones = `
            <div style="margin-top: 1rem; padding: 1rem; background: #e0f2fe; border-radius: 8px; border-left: 4px solid #0284c7;">
                <strong>🎯 Recomendaciones Personalizadas (IA):</strong>
                <ul style="margin-top: 0.5rem;">
        `;
        
        datos.recomendacionesPersonalizadas.forEach(rec => {
            htmlRecomendaciones += `<li>📌 ${rec}</li>`;
        });
        
        htmlRecomendaciones += `
                </ul>
            </div>
        `;
        
        elementos.razonamiento.innerHTML += htmlRecomendaciones;
    }
    
   
    if (datos.estiloAprendizaje && datos.estiloAprendizaje !== 'mixto') {
        const estiloMap = {
            'visual': '👁️ Visual - Aprendes mejor con imágenes, diagramas y colores',
            'auditivo': '👂 Auditivo - Aprendes mejor escuchando explicaciones y podcasts',
            'kinestesico': '🏃 Kinestésico - Aprendes mejor haciendo y practicando',
            'lectura_escritura': '📖 Lectura/Escritura - Aprendes mejor leyendo y tomando apuntes'
        };
        
        const descripcionEstilo = estiloMap[datos.estiloAprendizaje] || 'Estilo de aprendizaje personalizado';
        
        elementos.razonamiento.innerHTML += `
            <div style="margin-top: 1rem; padding: 1rem; background: #f3e5f5; border-radius: 8px; border-left: 4px solid #8b5cf6;">
                <strong>🧠 Estilo de Aprendizaje Detectado:</strong><br>
                ${descripcionEstilo}
            </div>
        `;
    }
}


function actualizarFormulario(datos) {
    if (datos.materia) elementos.materia.value = datos.materia;
    if (datos.fecha_limite) elementos.fechaExamen.value = datos.fecha_limite;
    if (datos.dificultad) elementos.dificultad.value = datos.dificultad;
    if (datos.nivel_energia) elementos.energia.value = datos.nivel_energia;
    if (datos.tiempo_disponible_diario) elementos.tiempoDiario.value = datos.tiempo_disponible_diario;
    
    
    if (datos.temas_especificos && datos.temas_especificos.length > 0) {
        temas = datos.temas_especificos.map(tema => ({ nombre: tema, peso: 1 }));
        actualizarListaTemas();
    }
}

// Generar plan desde formulario
async function generarPlanDesdeFormulario() {
    const datosFormulario = obtenerDatosFormulario();
    
    if (!validarFormulario(datosFormulario)) {
        return;
    }
    
    mostrarLoading(true);
    
    try {
        const respuesta = await fetch(`${API_BASE_URL}/generar-plan`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(datosFormulario)
        });
        
        const resultado = await respuesta.json();
        
        if (resultado.success) {
            mostrarResultados(resultado);
        } else {
            throw new Error(resultado.error || 'Error al generar el plan');
        }
        
    } catch (error) {
        console.error('Error:', error);
        elementos.razonamiento.innerHTML = `
            <p style="color: #dc2626;">❌ Error al generar el plan: ${error.message}</p>
        `;
    } finally {
        mostrarLoading(false);
    }
}

// Obtener datos del formulario
function obtenerDatosFormulario() {
    const temasFormulario = obtenerTemasFormulario();
    
    return {
        materia: elementos.materia.value.trim(),
        fecha_limite: elementos.fechaExamen.value,
        hora_inicio: elementos.horaInicio.value,
        dificultad: parseInt(elementos.dificultad.value),
        nivel_energia: parseInt(elementos.energia.value),
        tiempo_disponible_diario: parseFloat(elementos.tiempoDiario.value),
        temas_especificos: temasFormulario.map(t => t.nombre),
        pesos_temas: temasFormulario.map(t => t.peso)
    };
}

// Validar formulario
function validarFormulario(datos) {
    if (!datos.materia) {
        alert('Por favor ingresa la materia o tema de estudio');
        return false;
    }
    
    if (!datos.fecha_limite) {
        alert('Por favor selecciona la fecha del examen');
        return false;
    }
    
    if (datos.tiempo_disponible_diario < 0.5) {
        alert('El tiempo diario debe ser al menos 0.5 horas');
        return false;
    }
    
    return true;
}

// Mostrar resultados
function mostrarResultados(resultado) {
    planActual = resultado.plan;
    
    // Mostrar razonamiento
    let razonamientoHTML = `
        <p><strong>🤖 Análisis del agente:</strong></p>
        <p>${resultado.razonamiento || 'El agente ha analizado tu situación y generado un plan personalizado.'}</p>
        <div style="margin-top: 10px; padding: 10px; background: #dcfce7; border-radius: 5px;">
            <strong>📊 Resumen:</strong> ${resultado.plan.plan_general.dias_estudio} días de estudio | 
            Estrategia: ${resultado.plan.plan_general.estrategia} | 
            Eficiencia: ${resultado.plan.plan_general.eficiencia_tiempo}% del tiempo utilizado
        </div>
    `;
    
    // Mostrar recomendaciones personalizadas si están disponibles
    if (resultado.recomendacionesPersonalizadas && resultado.recomendacionesPersonalizadas.length > 0) {
        razonamientoHTML += `
            <div style="margin-top: 1rem; padding: 1rem; background: #e0f2fe; border-radius: 8px; border-left: 4px solid #0284c7;">
                <strong>🎯 Recomendaciones Personalizadas (IA):</strong>
                <ul style="margin-top: 0.5rem;">
        `;
        
        resultado.recomendacionesPersonalizadas.forEach(rec => {
            razonamientoHTML += `<li>📌 ${rec}</li>`;
        });
        
        razonamientoHTML += `
                </ul>
            </div>
        `;
    }
    
    elementos.razonamiento.innerHTML = razonamientoHTML;
    
    // Mostrar KPIs
    mostrarKPIs(resultado.plan);
    
    // Mostrar plan generado
    mostrarPlanGenerado(resultado.plan);
}

// Mostrar KPIs
function mostrarKPIs(plan) {
    const totalHoras = plan.metricas?.total_horas || 
        plan.calendario_completo.reduce((sum, dia) => sum + dia.total_horas, 0);
    
    const totalBloques = plan.metricas?.total_bloques || 
        plan.calendario_completo.reduce((sum, dia) => sum + dia.bloques, 0);
    
    const viabilidad = plan.alertas && plan.alertas.length > 0 ? '⚠️' : '✅';
    
    elementos.kpiHoras.textContent = totalHoras.toFixed(1);
    elementos.kpiBloques.textContent = totalBloques;
    elementos.kpiDias.textContent = plan.plan_general.dias_estudio;
    elementos.kpiViabilidad.textContent = viabilidad;
    
    elementos.kpisContainer.style.display = 'grid';
}

// Mostrar plan generado
function mostrarPlanGenerado(plan) {
    elementos.planGenerado.innerHTML = generarHTMLPlan(plan);
}

// Función para recomendaciones aleatorias
function obtenerRecomendacionAleatoria(tipo) {
    const recomendaciones = {
        ejercicios: [
            "Resolver problemas tipo examen",
            "Practicar con ejercicios desafiantes",
            "Hacer simulacros con tiempo límite",
            "Revisar ejercicios de años anteriores",
            "Aplicar conceptos en casos prácticos",
            "Resolver problemas con diferentes enfoques",
            "Practicar con material complementario",
            "Hacer ejercicios de aplicación real",
            "Resolver problemas paso a paso",
            "Practicar con exámenes simulados"
        ],
        repaso: [
            "Revisar apuntes y resúmenes",
            "Hacer mapas conceptuales",
            "Repasar fórmulas clave",
            "Revisar conceptos fundamentales",
            "Hacer resúmenes visuales",
            "Repasar teoría con ejemplos",
            "Revisar dudas anteriores",
            "Hacer flashcards de conceptos",
            "Repasar puntos débiles",
            "Consolidar aprendizaje previo"
        ],
        teoria: [
            "Estudiar conceptos teóricos",
            "Leer material de referencia",
            "Analizar casos de estudio",
            "Profundizar en fundamentos",
            "Revisar demostraciones",
            "Estudiar aplicaciones prácticas",
            "Analizar ejemplos detallados",
            "Revisar bibliografía recomendada",
            "Estudiar metodologías",
            "Analizar conceptos avanzados"
        ],
        practica: [
            "Aplicar conceptos en ejercicios",
            "Practicar con casos reales",
            "Desarrollar proyectos prácticos",
            "Implementar soluciones",
            "Practicar habilidades específicas",
            "Resolver problemas complejos",
            "Aplicar metodologías aprendidas",
            "Desarrollar ejemplos prácticos",
            "Practicar técnicas avanzadas",
            "Implementar lo aprendido"
        ]
    };
    
    const lista = recomendaciones[tipo] || ["Estudiar contenido del tema"];
    return lista[Math.floor(Math.random() * lista.length)];
}


function generarSesionesDia(dia, planDiario) {
    const sesiones = [];
    let horaActual = elementos.horaInicio.value || '18:00';
    
    // Bloques con descanso
    for (let i = 0; i < planDiario.bloques_con_descanso; i++) {
        const inicio = horaActual;
        const fin = sumarMinutos(horaActual, planDiario.duracion_estudio);
        
        // Rotar entre tipos de actividad
        const tipos = ["ejercicios", "repaso", "teoria", "practica"];
        const tipo = tipos[i % tipos.length];
        const actividad = tipo.charAt(0).toUpperCase() + tipo.slice(1);
        
        const notas = obtenerRecomendacionAleatoria(tipo);
        
        sesiones.push({
            fecha: dia.fecha,
            inicio: inicio,
            fin: fin,
            actividad: actividad,
            tema: dia.tema_principal || dia.enfoque,
            notas: notas,
            tipo: 'con_descanso'
        });
        
        // Añadir descanso solo si no es el último bloque con descanso
        if (i < planDiario.bloques_con_descanso - 1) {
            horaActual = sumarMinutos(fin, planDiario.duracion_descanso);
        } else {
            horaActual = fin;
        }
    }
    
    // Bloques extra (sin descanso entre ellos)
    for (let i = 0; i < planDiario.bloques_extra; i++) {
        const inicio = horaActual;
        const fin = sumarMinutos(horaActual, planDiario.duracion_estudio);
        
        const tiposExtra = ["practica", "ejercicios", "repaso"];
        const tipo = tiposExtra[i % tiposExtra.length];
        const actividad = `${tipo.charAt(0).toUpperCase() + tipo.slice(1)} (Extra)`;
        
        const notas = obtenerRecomendacionAleatoria(tipo);
        
        sesiones.push({
            fecha: dia.fecha,
            inicio: inicio,
            fin: fin,
            actividad: actividad,
            tema: dia.tema_principal || dia.enfoque,
            notas: notas,
            tipo: 'extra'
        });
        
        horaActual = fin;
    }
    
    return sesiones;
}

// Utilidad: sumar minutos a una hora
function sumarMinutos(hora, minutos) {
    const [horas, mins] = hora.split(':').map(Number);
    const totalMinutos = horas * 60 + mins + minutos;
    
    const nuevasHoras = Math.floor(totalMinutos / 60) % 24;
    const nuevosMinutos = totalMinutos % 60;
    
    return `${nuevasHoras.toString().padStart(2, '0')}:${nuevosMinutos.toString().padStart(2, '0')}`;
}


function generarHTMLPlan(plan) {
    if (!plan.calendario_completo || plan.calendario_completo.length === 0) {
        return '<p class="placeholder">No se pudo generar el plan</p>';
    }
    
    let html = `
        <div class="plan-info">
            <h4>${plan.plan_general.materia}</h4>
            <p><strong>Duración:</strong> ${plan.plan_general.dias_estudio} días | 
            <strong>Horas diarias:</strong> ${plan.calendario_completo[0]?.total_horas || 0}h</p>
            <p><strong>Bloques con descanso:</strong> ${plan.plan_diario.bloques_con_descanso} sesiones de ${plan.plan_diario.duracion_estudio}min + ${plan.plan_diario.duracion_descanso}min descanso</p>
            <p><strong>Bloques extra:</strong> ${plan.plan_diario.bloques_extra} sesiones de ${plan.plan_diario.duracion_estudio}min</p>
            <p><strong>Eficiencia:</strong> ${plan.plan_general.eficiencia_tiempo}% del tiempo utilizado</p>
        </div>
        <table class="plan-table">
            <thead>
                <tr>
                    <th>Fecha</th>
                    <th>Inicio</th>
                    <th>Fin</th>
                    <th>Actividad</th>
                    <th>Tema</th>
                    <th>Notas</th>
                    <th>Tipo</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    plan.calendario_completo.forEach(dia => {
        const sesiones = generarSesionesDia(dia, plan.plan_diario);
        
        sesiones.forEach(sesion => {
            const tipoBadge = sesion.tipo === 'con_descanso' ? '🔄' : '⚡';
            const tipoTexto = sesion.tipo === 'con_descanso' ? 'Con descanso' : 'Extra';
            html += `
                <tr>
                    <td>${sesion.fecha}</td>
                    <td>${sesion.inicio}</td>
                    <td>${sesion.fin}</td>
                    <td>${sesion.actividad}</td>
                    <td>${sesion.tema}</td>
                    <td>${sesion.notas}</td>
                    <td title="${tipoTexto}">${tipoBadge}</td>
                </tr>
            `;
        });
    });
    
    html += `
            </tbody>
        </table>
    `;
    
    // Alertas
    if (plan.alertas && plan.alertas.length > 0) {
        html += `
            <div class="alertas">
                <strong>⚠️ Alertas:</strong>
                <ul style="margin-top: 0.5rem;">
                    ${plan.alertas.map(alerta => `<li>${alerta}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    // Recomendaciones
    if (plan.plan_diario.recomendaciones && plan.plan_diario.recomendaciones.length > 0) {
        html += `
            <div style="margin-top: 1rem; padding: 1rem; background: #f0f9ff; border-radius: 8px;">
                <strong>💡 Recomendaciones:</strong>
                <ul style="margin-top: 0.5rem;">
                    ${plan.plan_diario.recomendaciones.map(rec => `<li>${rec}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    return html;
}

async function exportarPlan(formato) {
    if (!planActual) {
        alert('Primero genera un plan para exportar');
        return;
    }
    
    mostrarLoading(true);
    
    try {
        const response = await fetch(`${API_BASE_URL}/exportar-plan`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                formato: formato,
                plan: planActual
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
          
            const blob = new Blob([data.contenido], { type: data.mimetype });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = data.filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            
            alert(`✅ Plan exportado como ${data.filename}`);
        } else {
            throw new Error(data.error || 'Error al exportar');
        }
        
    } catch (error) {
        console.error('Error exportando:', error);
        alert('❌ Error al exportar el plan: ' + error.message);
    } finally {
        mostrarLoading(false);
    }
}

// Inicializar la aplicación cuando se carga la página
document.addEventListener('DOMContentLoaded', inicializarApp);