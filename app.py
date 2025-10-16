from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import json
import re
from difflib import get_close_matches
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Base de conocimiento extraída del manual de convivencia
KNOWLEDGE_BASE = {
    "derechos_estudiantes": {
        "keywords": ["mantenimiento", "derecho", "estudiante", "estudiantes", "tengo derecho"],
        "response": """**Como hacer mantenimiento de Hardware** 🎓

Los estudiantes de la I.E. Atanasio Girardot deben hacer mantenimiento de la siguiente manera:

• Apaga el equipo y desconectalo de la corriente electrica
• Si es un portátil, retira la batería (si es removible).
• Usa una pulsera antiestática o toca una superficie metálica antes de manipular componentes para evitar descargas eléctricas.
• Carcasa y teclado: pásales un paño suave ligeramente húmedo con alcohol isopropílico
• Pantalla: usa un paño de microfibra con líquido especial para pantallas (o agua destilada con vinagre en partes iguales).
• Puertos (USB, HDMI, etc.): sopla aire comprimido para eliminar polvo.
• Abre la torre o tapa inferior (si es portátil).
• Con aire comprimido retira el polvo de:Ventiladores, fuente de poder, Placa base (mainboard),Tarjetas de video/memoria
• Si el equipo lleva varios años en uso o notas sobrecalentamiento:Retira el disipador del procesador, Limpia la pasta térmica vieja con alcohol isopropílico, Aplica una capa fina y uniforme de pasta térmica nueva
• Revisa que las memorias RAM y las tarjetas estén bien insertadas en sus ranuras
• Asegúrate de que discos duros o SSD estén firmes y sin ruidos extraños
• Verifica cables internos (SATA, alimentación, etc.) que no estén flojos.


¿Te gustaría conocer más sobre el mantenimiento de hardware?"""
    },
    
    "deberes_estudiantes": {
        "keywords": ["deberes", "deber", "obligaciones", "responsabilidades", "que debo hacer"],
        "response": """**Deberes de los Estudiantes** 📋

Son deberes de los estudiantes:

• Acatar las disposiciones del manual de convivencia y PEI
• Respetar a las demás personas sin importar sus diferencias
• Seguir el conducto regular y debido proceso
• Evitar la violencia para solucionar conflictos
• Cuidar el medio ambiente y recursos institucionales
• Esforzarse por alcanzar la excelencia académica
• Presentar justificaciones oportunas por permisos o ausencias
• Entregar información institucional a padres o acudientes
• Asumir un comportamiento ético en todas sus actuaciones

¿Necesitas información sobre algún deber específico?"""
    },
    
    "uniformes": {
        "keywords": ["uniforme", "uniformes", "vestimenta", "ropa", "presentacion personal"],
        "response": """**Herramientas** 

**Herramientas para hacer un buen mantenimiento**
• Destornilladores de precisión (estrella y plano, en varios tamaños)
• Llaves Torx (algunos equipos usan tornillos especiales)
• Pinzas pequeñas (para sujetar o retirar conectores)
• Pulsera antiestática (evita descargas eléctricas dañinas)
• Extractor de chips / palancas plásticas (para RAM, discos o partes delicadas)
• Aire comprimido (para sacar polvo de ventiladores y ranuras)
• Brochas antiestáticas (nunca usar cepillos comunes que generen estática)
• Paños de microfibra (para pantallas y carcasas)
• Alcohol isopropílico (99%) (para limpiar componentes y pasta térmica vieja)
• Bastoncillos de algodón (para limpiar espacios pequeños)
• Gel limpiador para teclado (opcional, ayuda a sacar suciedad)
• Pasta térmica de buena calidad (para CPU y GPU)
• Espátula plástica (para aplicar pasta térmica)
• Multímetro digital (para comprobar voltajes de fuente y continuidad de cables)
• Juego de cables SATA y de corriente extra (por si alguno falla)
• Linterna pequeña o lámpara LED (para ver dentro de la torre)
• Organizadores / bandejas magnéticas (para tornillos y piezas pequeñas)




¿Necesitas más detalles sobre alguna herramienta?"""
    },
    
    "situaciones_tipo_1": {
        "keywords": ["situacion tipo 1", "tipo i", "falta leve", "conflicto", "problemas menores"],
        "response": """**Situaciones Tipo I** ⚠️

Corresponden a conflictos manejados inadecuadamente y situaciones esporádicas que afectan negativamente el clima escolar, sin generar daños al cuerpo o salud.

**Ejemplos:**
• Llegar tarde al aula de clase
• Interrumpir el desarrollo normal de las clases
• No atender orientaciones del docente
• Consumir alimentos en espacios no permitidos
• Usar aparatos electrónicos sin autorización
• Descuido en presentación personal

**Medidas Pedagógicas:**
• Diálogo con personas implicadas
• Registro en observador del alumno
• Actividades reflexivas
• Acciones de servicio social
• Presentar excusas a personas ofendidas
• Compromiso escrito de no reincidir

¿Te interesa conocer sobre situaciones Tipo II o III?"""
    },
    
    "situaciones_tipo_2": {
        "keywords": ["situacion tipo 2", "tipo ii", "falta grave", "agresion", "acoso", "bullying"],
        "response": """**Situaciones Tipo II** 🚨

Son situaciones de agresión escolar, acoso escolar (bullying) y ciberacoso que no constituyen delito pero que:
• Se presentan de manera repetida o sistemática
• Causan daños al cuerpo o salud sin generar incapacidad

**Ejemplos:**
• Intimidación o degradación con tecnologías
• Agresión verbal sistemática
• Acoso o provocación sexual
• Deteriorar bienes institucionales
• Comercializar trabajos académicos

**Medidas Pedagógicas:**
• Reporte al comité de convivencia
• Citación a padres de familia
• Trabajos reflexivos con orientación
• Suspensión entre 3 a 5 días hábiles
• Reparación de daños causados
• Posible temporalización asistida

¿Quieres información sobre el protocolo específico?"""
    },
    
    "situaciones_tipo_3": {
        "keywords": ["situacion tipo 3", "tipo iii", "delito", "grave", "violencia sexual", "armas"],
        "response": """**Situaciones Tipo III** 🆘

Situaciones de agresión escolar constitutivas de presuntos delitos contra la libertad, integridad y formación sexual, o cualquier otro delito del código penal.

**Ejemplos:**
• Portar armas de cualquier tipo
• Violencia sexual
• Tráfico de sustancias psicoactivas
• Amenazas graves
• Lesiones personales

**Protocolo Inmediato:**
• Atención en salud física y mental
• Información inmediata a padres/acudientes
• Reporte a Policía Nacional
• Medidas de protección a víctimas
• Reporte al Sistema de Información Unificado
• Posible cancelación de matrícula

**IMPORTANTE:** Estas situaciones requieren intervención de autoridades competentes.

¿Necesitas información sobre el debido proceso?"""
    },
    
    "Porque es importante el mantenimiento de hardware": {
        "keywords": ["importancia", "consejo directivo", "consejo academico", "personero", "representante"],
        "response": """**importancia del mantenimiento** 

El mantenimiento del hardware es fundamental para asegurar el buen funcionamiento, la durabilidad y la eficiencia de los equipos informáticos. A continuación, te explico su importancia:

**1. Previene fallos y averías**
• El mantenimiento regular permite detectar y corregir problemas antes de que causen fallos graves.
• Evita interrupciones en el trabajo o pérdida de información importante.


**2. Prolonga la vida útil del equipo**
• La limpieza y el cuidado de componentes (como ventiladores, discos duros, memorias, etc.) ayudan a que funcionen por más tiempo.
• Reduce la necesidad de reemplazar equipos con frecuencia.


**3. Mejora el rendimiento**
• Equipos bien mantenidos trabajan más rápido y con mayor eficiencia.
• Se evitan sobrecalentamientos, lentitud o bloqueos innecesarios.


¿Te interesa conocer la importancia?"""
    },
    
    "debido_proceso": {
        "keywords": ["importancia", "proceso disciplinario", "como se investiga", "procedimiento"],
        "response": """**Debido Proceso** ⚖️

Etapas del proceso disciplinario:

**1. Queja o Conocimiento de Oficio**
• Presentación formal de la situación
• Documentación de hechos

**2. Indagación Preliminar**
• Verificación de hechos
• Identificación de involucrados

**3. Mediación (si aplica)**
• Búsqueda de acuerdos amigables
• Justicia restaurativa

**4. Apertura del Proceso**
• Resolución rectoral
• Notificación al estudiante

**5. Pruebas y Descargos**
• Recolección de evidencias
• Derecho a defensa

**6. Decisión Primera Instancia**
• Resolución rectoral con sanción

**7. Recursos**
• Apelación y reposición
• 3 días hábiles para presentar

**8. Segunda Instancia**
• Revisión por Jefe de Núcleo

¿Quieres detalles sobre alguna etapa específica?"""
    },
    
    "servicios": {
        "keywords": ["servicios", "biblioteca", "restaurante", "laboratorio", "orientacion"],
        "response": """**Servicios** 

La I.E. Atanasio Girardot ofrece:

**Limpieza física interna y externa:**
• Eliminación de polvo y suciedad de componentes y carcasa.

**Revisión y diagnóstico de componentes:**
• Verificación del estado de disco duro, RAM, CPU, fuente, etc.

**Revisión de conexiones:**
• Comprobación de cables, puertos y conectores.

**Control de temperatura y ventilación:**
• Evaluación de ventiladores y aplicación de pasta térmica si es necesario.


¿Te interesa información detallada sobre algún servicio?"""
    },

    "servicio_social": {
        "keywords": ["servicio social", "horas sociales", "comunidad", "grado 10", "grado 11"],
        "response": """**Servicio Social Estudiantil** 🤝

**Requisitos:**
• Estudiantes de grados 10° y 11°
• Mínimo 80 horas
• En horario contrario a clases
• Actividades sin ánimo de lucro

**Instituciones Participantes:**
• Alcaldía Municipal
• Hospital y Cruz Roja
• Bibliotecas
• Hogares Infantiles
• Casa de la Cultura
• INDER
• Bomberos
• Organizaciones comunitarias

**Responsabilidades:**
• Dedicar mínimo 2 horas diarias
• Ser respetuoso y discreto
• Cuidar recursos asignados
• Cumplir horarios establecidos

**Coordinación:**
• Un coordinador institucional
• Seguimiento y evaluación
• Certificación de cumplimiento

¿Necesitas información sobre instituciones específicas?"""
    },

    "contacto_ayuda": {
        "keywords": ["ayuda", "contacto", "quien me ayuda", "donde acudir", "apoyo"],
        "response": """**¿Necesitas Ayuda?** 🆘

**Conducto Regular Académico:**
1. Docente de la asignatura
2. Padre de familia/acudiente
3. Director de grupo
4. Coordinación
5. Rectoría
6. Consejo Directivo

**Conducto Regular Convivencial:**
1. Docente
2. Director de grupo
3. Coordinación
4. Rectoría
5. Comité Escolar de Convivencia
6. Consejo Directivo

**Apoyo Especializado:**
• Docente Orientador
• Personero Estudiantil
• Jueces de Paz Escolar
• Representante Estudiantil

**Recuerda:** Siempre puedes solicitar acompañamiento del personero estudiantil para garantizar tus derechos.

¿Te puedo ayudar con algo más específico?"""
    }
}

def find_best_match(user_input):
    user_input = user_input.lower()
    best_match = None
    best_score = 0
    
    for topic, data in KNOWLEDGE_BASE.items():
        for keyword in data["keywords"]:
            if keyword in user_input:
                # Simple scoring based on keyword presence
                score = len(keyword) / len(user_input) + (user_input.count(keyword) * 0.1)
                if score > best_score:
                    best_score = score
                    best_match = topic
    
    return best_match if best_score > 0.1 else None

@app.route('/')
def home():
    return render_template('chatbot.html')

@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.json
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'response': "Por favor, escribe tu pregunta sobre el Manual de Convivencia.",
                'timestamp': datetime.now().strftime("%H:%M")
            })
        
        # Saludos
        if any(greeting in user_message.lower() for greeting in ['hola', 'buenos días', 'buenas tardes', 'buenas noches', 'hey']):
            return jsonify({
                'response': """¡Hola! Soy el asistente virtual de la I.E. Atanasio Girardot 🏫

Estoy aquí para ayudarte con información sobre nuestro Manual de Convivencia. Puedo ayudarte con:

• **Derechos y deberes** de los estudiantes
• **Uniformes** institucionales  
• **Situaciones disciplinarias** (Tipos I, II, III)
• **Gobierno escolar** y representación
• **Servicios** institucionales
• **Debido proceso**
• **Servicio social estudiantil**

¿Sobre qué te gustaría saber más?""",
                'timestamp': datetime.now().strftime("%H:%M")
            })
        
        # Despedidas
        if any(farewell in user_message.lower() for farewell in ['adiós', 'bye', 'hasta luego', 'gracias', 'chao']):
            return jsonify({
                'response': "¡Hasta pronto! Recuerda que siempre puedes consultarme sobre el Manual de Convivencia. ¡Que tengas un excelente día! 👋",
                'timestamp': datetime.now().strftime("%H:%M")
            })
        
        # Buscar respuesta en la base de conocimiento
        best_match = find_best_match(user_message)
        
        if best_match:
            response = KNOWLEDGE_BASE[best_match]["response"]
        else:
            # Respuesta por defecto con sugerencias
            response = """No encontré información específica sobre tu consulta. 🤔

Puedes preguntarme sobre:

• **"¿Cuáles son mis derechos como estudiante?"**
• **"¿Qué uniforme debo usar?"**
• **"¿Qué es una situación tipo II?"**
• **"¿Cómo funciona el gobierno escolar?"**
• **"¿Qué servicios ofrece el colegio?"**
• **"¿Cómo es el debido proceso?"**

¿Podrías reformular tu pregunta con alguno de estos temas?"""
        
        return jsonify({
            'response': response,
            'timestamp': datetime.now().strftime("%H:%M")
        })
        
    except Exception as e:
        return jsonify({
            'response': "Disculpa, hubo un error procesando tu consulta. Por favor intenta nuevamente.",
            'timestamp': datetime.now().strftime("%H:%M")
        }), 500

@app.route('/health')
def health():
    return jsonify({'status': 'OK', 'service': 'Chatbot Atanasio Girardot'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)