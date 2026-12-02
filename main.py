import os
import json
import re
import requests
import datetime
import pytz
import threading
import uuid
import resend
import calendar
from datetime import date, datetime, timedelta
from flask import Flask, request, jsonify, render_template, redirect, url_for, session
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from supabase import create_client
from werkzeug.security import generate_password_hash, check_password_hash
from itsdangerous import URLSafeTimedSerializer as Serializer


app = Flask(__name__)

# --- CONFIGURACIÓN ---
TELEFONO_ID_META = "1120833397777315"
META_TOKEN = "EAAXdEhil3gMBR0uiujuuAvK5nqaj8A9boQQ7Yd59u0Xa8GF86XVtJl2k7EWLecDPk74CCtBbu0VH2cOIL8DW9zd4h3Mbv3sdbmReK473770t9TDfyDZCqJhomFBbxc0kSu5zgpZAy4cWMNnssZAyZB81Gb6c9dfmwfrzTYGjy6oOIc7d7Px8vTATQ9cwHKROmwZDZD"
VERIFY_TOKEN = "TOKEN_SECRETO_META"
SCOPES = ['https://www.googleapis.com/auth/calendar']

app.secret_key = 'tu_clave_secreta'
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
supabase = create_client(SUPABASE_URL, SUPABASE_KEY) if SUPABASE_URL and SUPABASE_KEY else None
resend.api_key = os.environ.get("RESEND_API_KEY")

FRASES_PROFESIONALES = [
    "La constancia en los procesos construye resultados que la improvisación no sostiene.",
    "Ordenar tu agenda hoy protege la calidad de tu práctica mañana.",
    "Crecer con estructura te permite avanzar sin quemarte en el camino.",
    "Las buenas decisiones diarias pesan más que los golpes de suerte.",
    "Liderar tu propio proyecto empieza por cuidar tu foco y tu energía.",
    "La claridad en tus prioridades ahorra horas de desgaste innecesario.",
    "Cada sistema que automatizas hoy te devuelve tiempo real mañana.",
    "La disciplina silenciosa sostiene lo que el entusiasmo inicial empieza.",
    "Escuchar al mercado y a quienes confían en ti afina tu brújula.",
    "Un negocio sano no corre a ciegas; mide, ajusta y avanza.",
    "Tu criterio profesional es tu activo más valioso: protégelo con descanso.",
    "Resolver lo importante antes que lo urgente cambia el ritmo del día.",
    "La reputación se construye en los detalles cuando nadie está mirando.",
    "Delegar lo repetitivo libera tu mente para lo estratégico.",
    "Cada obstáculo bien resuelto eleva el piso de tu operación.",
    "La paciencia estratégica vale más que la reacción impulsiva.",
    "Definir límites claros también es una forma de liderazgo.",
    "El orden operativo da calma para tomar mejores decisiones.",
    "No necesitas hacerlo todo hoy; necesitas avanzar con intención hoy.",
    "La mejora continua, aunque sea pequeña, se acumula a tu favor.",
    "Cuidar tu salud mental y física sostiene toda tu estructura.",
    "Los buenos hábitos de seguimiento convierten intenciones en resultados.",
    "La simplicidad bien ejecutada supera a la complejidad a medias.",
    "Revisar el rumbo a tiempo evita recorrer kilómetros en falso.",
    "La confianza se gana cumpliendo lo que se promete, sin adornos.",
    "Un buen cierre de jornada prepara un mejor inicio mañana.",
    "El crecimiento sostenible respeta los tiempos reales del proceso.",
    "Pensar a largo plazo te ayuda a no engancharte con el ruido del día.",
    "Cada conversación honesta fortalece la base de lo que construyes.",
    "La precisión en los pequeños pasos evita grandes correcciones.",
    "Tener un método claro reduce la fricción de cada día laboral.",
    "La madurez profesional se nota en cómo respondes bajo presión.",
    "Construir algo propio exige firmeza en el criterio y flexibilidad en el cómo.",
    "El enfoque en una sola cosa a la vez multiplica tu avance.",
    "Lo que hoy parece un ajuste menor mañana será un pilar firme.",
    "Respetar tus tiempos de pausa mantiene afilado tu juicio.",
    "Una estructura sólida permite crecer sin perder la esencia.",
    "La coherencia entre lo que dices y lo que haces genera autoridad.",
    "Cada día de trabajo es una oportunidad para pulir tu oficio.",
    "La visión da dirección; la ejecución diaria da realidad.",
    "No subestimes el poder de hacer bien lo básico todos los días.",
    "Mantener la calma en medio del movimiento es ventaja competitiva.",
    "La claridad financiera y operativa da libertad de decisión.",
    "Aprender de cada tropiezo convierte errores en experiencia útil.",
    "Tu ritmo de avance importa más que compararte con otros.",
    "La organización previa convierte días pesados en jornadas manejables.",
    "El compromiso con la calidad se nota desde el primer contacto.",
    "Soltar lo que no aporta foco abre espacio a lo que sí importa.",
    "La constancia convierte una buena idea en una práctica sólida.",
    "Cada decisión tomada con calma ahorra energía futura.",
    "Un equipo o sistema bien alineado multiplica tu capacidad real.",
    "La sobriedad y la firmeza suelen sostener más que las promesas vacías.",
    "Hoy es buen día para afinar un proceso que te quite peso.",
    "La constancia diaria vence a la intensidad esporádica.",
    "Tener metas claras facilita decir no a lo que distrae.",
    "El respeto por el tiempo propio enseña a valorar el tiempo de todos.",
    "Construir a pulso enseña a cuidar cada paso del camino.",
    "La atención al detalle distingue una práctica común de una excelente.",
    "Cada jornada cerrada con orden es un paso más en tu trayectoria.",
    "La adaptabilidad permite seguir avanzando cuando cambian las reglas.",
    "Un buen criterio vale más que correr sin dirección.",
    "La constancia es el puente entre lo que planeas y lo que logras.",
    "Cuidar los fundamentos evita grietas cuando el volumen crece.",
    "La serenidad al decidir es fruto de la preparación.",
    "Cada día aporta una lección si sabes observarla sin prisa.",
    "La eficiencia real consiste en hacer lo necesario sin desperdiciar energía.",
    "Sostener el rumbo en días grises define a quien construye en serio.",
    "El valor de tu trabajo se refleja en el orden con que lo entregas.",
    "Dar espacio al análisis evita apagar fuegos todo el día.",
    "La constancia paciente es una de las fuerzas más firmes que existen.",
    "Un paso firme hoy pesa más que diez impulsos sin rumbo.",
    "La claridad en las reglas del juego facilita la cooperación.",
    "Cada ajuste inteligente hace más ligero el funcionamiento diario.",
    "El liderazgo empieza por gobernarte a ti mismo con honestidad.",
    "La perseverancia tranquila construye trayectorias que perduran.",
    "Cuidar la experiencia de quien llega a ti es invertir en permanencia.",
    "La humildad para aprender mantiene vigente tu práctica.",
    "Un sistema claro permite que el trabajo fluya sin depender del azar.",
    "La firmeza en lo esencial te da libertad en lo secundario.",
    "Cada jornada es un lienzo limpio para actuar con mayor criterio.",
    "La constancia sin estridencias es marca de oficio maduro.",
    "Evaluar qué funciona y qué no es parte natural de crecer.",
    "El enfoque sostenido transforma tareas sueltas en proyectos reales.",
    "La integridad en el hacer sostiene la confianza a largo plazo.",
    "Pequeñas mejoras sostenidas cambian el panorama en pocos meses.",
    "La calma operativa ayuda a ver soluciones donde otros ven bloqueos.",
    "Cada día bien aprovechado suma solidez a tu proyecto.",
    "La constancia convierte el esfuerzo cotidiano en resultado tangible.",
    "Tener criterio propio te protege de modas pasajeras.",
    "La disciplina es la forma más práctica de cuidar tus metas.",
    "Avanzar con paso firme es mejor que detenerse por buscar perfección.",
    "La claridad de propósito ordena hasta los días más ocupados.",
    "Cada proceso bien documentado es tranquilidad para el futuro.",
    "La constancia hace que lo difícil se vuelva familiar con el tiempo.",
    "Actuar con medida y constancia sostiene el crecimiento real.",
    "Un buen diagnóstico siempre precede a una buena decisión.",
    "La constancia diaria es el combustible quieto de todo avance.",
    "Cuidar el ritmo de trabajo evita el desgaste acumulado.",
    "Cada día de práctica suma oficio y perspectiva.",
    "Seguimos construyendo con paso firme y mente clara."
]

FRASES_PACIENTES = [
    "No hay camino demasiado largo cuando se avanza a tu propio ritmo.",
    "Un paso a la vez también es avanzar.",
    "Cuidar de ti es una de las decisiones más valiosas del día.",
    "Darte este espacio hoy es una forma concreta de cuidarte.",
    "Cada día trae una oportunidad nueva para avanzar con calma.",
    "Escucharte a tiempo es un acto de cuidado.",
    "No tienes que resolverlo todo hoy; basta con dar el siguiente paso.",
    "La calma también se entrena y se construye día a día.",
    "Cuidar tu bienestar hoy es sembrar tranquilidad para mañana.",
    "Avanzar despacio sigue siendo avanzar.",
    "Tu bienestar merece atención, paciencia y constancia.",
    "Respirar hondo y ordenar lo que sientes ya es un buen comienzo.",
    "Cada proceso tiene su propio tiempo; respeta el tuyo.",
    "Pedir o sostener un espacio para ti es una señal de fortaleza.",
    "Hoy es un buen día para tratarte con mayor amabilidad.",
    "Pequeños cambios sostenidos construyen cambios duraderos.",
    "Darle lugar a lo que importa trae mayor claridad.",
    "No se trata de hacerlo perfecto, sino de seguir cuidándote.",
    "Un respiro a tiempo ayuda a mirar las cosas con más calma.",
    "Tu historia sigue escribiéndose con cada decisión que tomas hoy.",
    "Cuidarte hoy también es cuidar a quienes te rodean.",
    "Cada jornada ofrece una nueva posibilidad de equilibrio.",
    "La constancia sencilla pesa más que la exigencia excesiva.",
    "Ir con calma permite escuchar mejor lo que necesitas.",
    "Hoy vale la pena detenerse un momento y reconocerte el avance.",
    "El bienestar se construye con pasos reales y cotidianos.",
    "No estás solo en el proceso de cuidar de ti.",
    "La claridad llega poco a poco cuando te das espacio.",
    "Cada día es una nueva página para actuar con mayor serenidad.",
    "Cuidar tu mente y tu descanso es parte esencial de tu salud.",
    "A veces avanzar es simplemente sostener lo que ya has logrado.",
    "Darte este tiempo hoy habla de tu compromiso contigo.",
    "La paciencia contigo mismo abre puertas que la prisa cierra.",
    "Hoy es buen momento para soltar cargas innecesarias.",
    "Cada paso consciente suma bienestar a tu día.",
    "La serenidad no es ausencia de retos, sino mejor forma de afrontarlos.",
    "Regalarte este espacio hoy es una inversión en tu tranquilidad.",
    "Todo avance, por pequeño que parezca, cuenta.",
    "Escuchar tus límites es cuidar tu equilibrio.",
    "Hoy puedes elegir avanzar con un poco más de calma.",
    "El cuidado propio constante transforma la vida diaria.",
    "Cada día brinda una nueva oportunidad para reconectar contigo.",
    "La confianza se fortalece cuando cumples contigo mismo.",
    "Avanzar con paso firme y sereno hace el camino más llevadero.",
    "Hoy es un buen día para cuidar lo que te hace bien.",
    "La tranquilidad también se cultiva en los pequeños hábitos.",
    "No apresures un proceso que está madurando a su tiempo.",
    "Darte atención hoy es honrar tu bienestar.",
    "Cada jornada es un nuevo comienzo posible.",
    "Cuidarte sin culpa es un aprendizaje valioso.",
    "Un poco más de calma hoy puede cambiar el tono de tu semana.",
    "Sigue adelante con confianza y a tu propio paso.",
    "El bienestar cotidiano nace de decisiones sencillas.",
    "Hoy es buen día para escuchar lo que tu cuerpo y tu mente piden.",
    "Cada paso que das hacia tu bienestar tiene valor.",
    "La calma interior se fortalece con constancia.",
    "Date permiso de avanzar sin exigirte de más.",
    "Hoy es un buen día para cuidar tu paz mental.",
    "Lo importante es seguir caminando con dirección y calma.",
    "Cuidar de ti hoy es un regalo para tu presente.",
    "Cada día trae nuevas fuerzas si sabes darles espacio.",
    "La constancia amable sostiene mejor que la presión.",
    "Hoy es una buena oportunidad para elegir bienestar.",
    "Avanzar poco a poco también construye seguridad.",
    "Tu bienestar es una prioridad que vale la pena sostener.",
    "Cada día ofrece un nuevo margen para mejorar con calma.",
    "Cuidarte hoy es darle lugar a lo que realmente importa.",
    "La paz mental se construye paso a paso.",
    "Hoy es buen momento para avanzar con serenidad.",
    "Cada jornada trae algo valioso si la miras con calma.",
    "Cuidar tu equilibrio diario es cuidar tu futuro.",
    "Sigue avanzando; cada paso cuenta en tu proceso.",
    "Hoy es un buen día para darte un respiro consciente.",
    "La claridad se abre camino cuando bajas el ritmo.",
    "Cuidar de ti es siempre un buen punto de partida.",
    "Hoy es un buen día para avanzar con confianza y calma.",
    "Cada día es una oportunidad para cuidarte mejor.",
    "La serenidad diaria se construye con pequeños gestos.",
    "Hoy vale la pena avanzar con un paso firme y tranquilo.",
    "Gracias por darte este espacio para cuidar de ti."
]


def obtener_frase_paciente_hoy() -> str:
    zona_mexico = pytz.timezone('America/Mexico_City')
    dia_del_anio = datetime.now(zona_mexico).timetuple().tm_yday
    return FRASES_PACIENTES[dia_del_anio % len(FRASES_PACIENTES)]


def obtener_frase_profesional(indice_actual: int) -> tuple[str, int]:
    idx = (indice_actual or 0) % len(FRASES_PROFESIONALES)
    frase = FRASES_PROFESIONALES[idx]
    siguiente_idx = (idx + 1) % len(FRASES_PROFESIONALES)
    return frase, siguiente_idx

# Permitir HTTP local para pruebas si es necesario (quitar en producción estricta con HTTPS)
# os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'

def get_serializer():
    return Serializer(app.secret_key)

def log(msg):
    print(f"DEBUG: {msg}", flush=True)

def obtener_servicio_calendar_por_doctor(calendar_id):
    try:
        res = supabase.table("Doctores").select("google_token_json").eq("calendar_id", calendar_id).execute()
        if res.data and res.data[0].get("google_token_json"):
            token_info = json.loads(res.data[0].get("google_token_json"))
            creds = Credentials.from_authorized_user_info(token_info, SCOPES)
            return build('calendar', 'v3', credentials=creds)
    except Exception as e:
        log(f"Error cargando calendario OAuth para {calendar_id}: {e}")
    return None

def limpiar_telefono(tel):
    return "".join(filter(str.isdigit, str(tel)))[-10:]

def verificar_candado_permite_envio(calendar_id):
    # 1. Consultar el plan seleccionado del doctor en Supabase
    res_doc = supabase.table('Doctores').select('plan').eq('calendar_id', calendar_id).execute()
    if not res_doc.data:
        return False, "Doctor no encontrado"
    
    doc_info = res_doc.data[0]
    plan = doc_info.get('plan', 'comisionista')
    
    # El plan Comisionista NO tiene candado de bloqueo (pago por uso libre)
    if plan == 'comisionista':
        return True, "Permitido"

    # Definir los topes estrictos para los planes fijos
    limites = {
        'profesional': 60,   # Hasta 60 citas
        'v_plus': 125        # Hasta 125 citas
    }
    limite_maximo = limites.get(plan, 60)

    # 2. Contar los mensajes facturables en el mes actual desde metricas_y_registros
    mes_actual = datetime.now().strftime('%Y-%m') # Formato 'YYYY-MM'
    
    res_historial = supabase.table('metricas_y_registros') \
        .select('*', count='exact') \
        .eq('calendar_id', calendar_id) \
        .in_('estado_accion', ['mensaje_enviado', 'encuesta_calificacion']) \
        .gte('created_at', f"{mes_actual}-01") \
        .execute()
    
    citas_enviadas_mes = res_historial.count or 0

    # 3. Aplicar el candado si se alcanzó el tope del plan
    if citas_enviadas_mes >= limite_maximo:
        return False, f"Candado activado: Has alcanzado el límite de {limite_maximo} citas de tu plan este mes. El asistente se ha pausado."
    
    return True, "Permitido"

def extraer_nombre_limpio(titulo):
    titulo_limpio = titulo.replace(' ✅', '').replace(' ❌', '').replace('✅', '').replace('❌', '').strip()
    palabras = [p for p in titulo_limpio.split() if not p.isdigit()]
    nombre = " ".join(palabras).strip()
    return nombre if nombre else "Paciente"

def enviar_mensaje(telefono, tipo, contenido=None, template_params=None, template_name="confirmacion_cita"):
    headers = {"Authorization": f"Bearer {META_TOKEN}", "Content-Type": "application/json"}
    url = f"https://graph.facebook.com/v17.0/{TELEFONO_ID_META}/messages"
    
    if tipo == "template":
        payload = {
            "messaging_product": "whatsapp", "to": telefono, "type": "template",
            "template": {
                "name": template_name, "language": {"code": "es_MX"},
                "components": [{"type": "body", "parameters": template_params}]
            }
        }
    else:
        payload = {"messaging_product": "whatsapp", "to": telefono, "text": {"body": contenido}}
        
    try:
        return requests.post(url, json=payload, headers=headers)
    except Exception as e:
        log(f"Error enviando mensaje: {e}")
        return None

def buscar_doctor_por_telefono(telefono_recibido):
    tel_buscado = limpiar_telefono(telefono_recibido)
    if not supabase:
        return None
    try:
        response = supabase.table("Doctores").select("*").execute()
        for doc in (response.data or []):
            wa_link = doc.get("wa_link") or doc.get("link") or ""
            if tel_buscado in limpiar_telefono(wa_link):
                return doc
    except Exception as e:
        log(f"Error buscando doctor por teléfono: {e}")
    return None

@app.route('/enviar-recordatorios-hora', methods=['GET', 'POST'])
def enviar_recordatorios_hora():
    try:
        zona_mexico = pytz.timezone('America/Mexico_City')
        ahora = datetime.now(zona_mexico)
        fecha_hoy = ahora.strftime('%Y-%m-%d')
        
        # Consultamos únicamente los recordatorios activos para el día de hoy
        res = supabase.table('recordatorios_activos') \
            .select('*') \
            .eq('fecha_cita', fecha_hoy) \
            .execute()
            
        recordatorios = res.data if res.data else []
        citas_notificadas = 0

        for rec in recordatorios:
            telefono = rec.get('telefono_paciente')
            nombre_paciente = rec.get('nombre_paciente', 'Paciente')
            doctor_id = rec.get('doctor_id')
            hora_cita_str = rec.get('hora_cita') # Espera formato 'HH:MM'
            rec_id = rec.get('id')
            
            if not hora_cita_str or not telefono:
                continue
                
            # Combinar fecha de hoy con la hora de la cita
            hora_partes = hora_cita_str.split(':')
            dt_cita = ahora.replace(hour=int(hora_partes[0]), minute=int(hora_partes[1]), second=0, microsecond=0)
            
            # Calcular diferencia en minutos
            diferencia_minutos = (dt_cita - ahora).total_seconds() / 60

            # --- ÚNICO AGREGADO: Limpiar si la cita de hoy ya pasó ---
            if diferencia_minutos < -10:
                try:
                    supabase.table('recordatorios_activos').delete().eq('id', rec_id).execute()
                except Exception as e:
                    log(f"Error al limpiar cita vencida: {e}")
                continue
                
            if 60 <= diferencia_minutos <= 90:
                # Obtenemos los datos del profesional para personalizar el mensaje
                res_doc = supabase.table("Doctores").select("*").eq("calendar_id", doctor_id).execute()
                doc_info = res_doc.data[0] if res_doc.data else {}
                nombre_profesional = doc_info.get("name") or doc_info.get("nombre") or "su profesional"

                mensaje = (
                    f"Hola *{nombre_paciente}*, te recordamos que tu cita con "
                    f"*{nombre_profesional}* está por comenzar a las *{hora_cita_str}*. "
                    f"Recuerda preveer el monto exacto de tu sesión. ¡Te esperamos!\n\n"
                    f"*Stein A. V. P.*"
                )

                exito = enviar_mensaje(telefono, "text", contenido=mensaje)
                if exito and exito.status_code < 400:
                    # Eliminamos el registro de activos para evitar reenvíos en el mismo día
                    try:
                        supabase.table('recordatorios_activos').delete().eq('id', rec_id).execute()
                    except Exception as e:
                        log(f"Error al limpiar recordatorio activo: {e}")
                    
                    citas_notificadas += 1

        return jsonify({
            "status": "success",
            "mensaje": f"Recordatorios enviados correctamente: {citas_notificadas}"
        }), 200

    except Exception as e:
        print(f"Error en recordatorios por hora: {e}")
        return jsonify({"status": "error", "message": str(e)}), 500
        
# --- RUTAS DE GOOGLE OAUTH ---
@app.route('/authorize')
def authorize():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    client_config = {
        "web": {
            "client_id": os.environ.get("GOOGLE_CLIENT_ID"),
            "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET"),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [url_for('oauth2callback', _external=True)]
        }
    }
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=url_for('oauth2callback', _external=True)
    )
    
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    session['oauth_state'] = state
    session['code_verifier'] = flow.code_verifier  # <--- Guarda esto en la sesión
    return redirect(authorization_url)

@app.route('/oauth2callback')
def oauth2callback():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    state = session.get('oauth_state')
    code_verifier = session.get('code_verifier')
    
    client_config = {
        "web": {
            "client_id": os.environ.get("GOOGLE_CLIENT_ID"),
            "client_secret": os.environ.get("GOOGLE_CLIENT_SECRET"),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [url_for('oauth2callback', _external=True)]
        }
    }
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        state=state,
        redirect_uri=url_for('oauth2callback', _external=True)
    )
    
    flow.code_verifier = code_verifier
    flow.fetch_token(authorization_response=request.url)
    
    creds = flow.credentials
    user_id = session.get('user_id')  # El ID personalizado del usuario en sesión
    
    try:
        # Guardamos el JSON de las credenciales en la columna google_token_json filtrando por su id
        supabase.table("Doctores").update({
            "google_token_json": creds.to_json()
        }).eq("id", user_id).execute()
    except Exception as e:
        print(f"Error al guardar el token en Supabase: {e}")
        
    return redirect(url_for('dashboard'))
    
@app.route('/register', methods=['GET', 'POST'])
def register():
    error = None
    if request.method == 'POST':
        usuario = request.form.get('usuario', '').strip().lower()
        nombre = request.form.get('nombre', '').strip()
        ocupacion = request.form.get('ocupacion', '').strip()
        telefono = request.form.get('telefono', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validación de términos y condiciones
        terminos = request.form.get('terminos')
        if not terminos:
            error = "Debes aceptar los términos y condiciones para continuar."
            return render_template('register.html', error=error)
        
        try:
            existing_id = supabase.table('Doctores').select('*').eq('id', usuario).execute()
            if existing_id.data and len(existing_id.data) > 0:
                error = "El nombre de usuario ya está en uso. Por favor elige otro."
                return render_template('register.html', error=error)
            
            existing_email = supabase.table('Doctores').select('*').eq('calendar_id', email).execute()
            if existing_email.data and len(existing_email.data) > 0:
                error = "Este correo electrónico ya se encuentra registrado en el sistema."
                return render_template('register.html', error=error)
            
            telefono_limpio = re.sub(r'\D', '', telefono)
            if len(telefono_limpio) == 10:
                telefono_limpio = '52' + telefono_limpio
            wa_link = f"https://wa.me/{telefono_limpio}"
            
            hashed_password = generate_password_hash(password)
            
            supabase.table('Doctores').insert({
                'id': usuario,
                'calendar_id': email,
                'name': nombre,
                'password_hash': hashed_password,
                'ocupation': ocupacion,
                'wa_link': wa_link
            }).execute()
            
            # Autenticación automática temporal en sesión y redirección al onboarding de Google Calendar
            session['user_id'] = usuario
            session['calendar_id'] = email
            
            return redirect(url_for('onboarding'))
            
        except Exception as e:
            print(f"Error al registrar usuario: {e}")
            error = "Ocurrió un error interno al procesar el registro."
            
    return render_template('register.html', error=error)

@app.route('/onboarding')
def onboarding():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('onboarding.html')

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    error = None
    success = None
    
    if request.method == 'POST':
        user_id = request.form.get('username')
        calendar_id = request.form.get('calendar_id')
        
        try:
            res = supabase.table('Doctores').select('*').eq('id', user_id).eq('calendar_id', calendar_id).execute()
            
            if res.data:
                s = get_serializer()
                token = s.dumps(user_id, salt='password-reset-salt')
                reset_url = url_for('reset_with_token', token=token, _external=True)
                
                params = {
                    "from": "Stein Asistente Virtual <onboarding@resend.dev>",
                    "to": [calendar_id],
                    "subject": "Recuperación de Contraseña",
                    "html": (
                        '<div style="font-family: Arial, sans-serif; padding: 20px; max-width: 600px; margin: auto; border: 1px solid #e2e8f0; border-radius: 10px;">'
                        '<h3 style="color: #0d6efd; text-align: center;">Recuperación de Contraseña</h3>'
                        '<p>Hola, has solicitado restablecer tu contraseña en <b>Stein Asistente Virtual</b>.</p>'
                        '<p>Haz clic en el siguiente botón para cambiarla (expira en 15 minutos):</p>'
                        '<div style="text-align: center; margin: 30px 0;">'
                        f'<a href="{reset_url}" style="background-color: #0d6efd; color: white; padding: 12px 25px; text-decoration: none; border-radius: 50px; font-weight: bold; display: inline-block;">Restablecer Contraseña</a>'
                        '</div>'
                        '<p style="color: #6c757d; font-size: 12px; text-align: center;">Si tú no lo solicitaste, ignora este mensaje.</p>'
                        '</div>'
                    )
                }
                
                resend.Emails.send(params)
                success = "Se ha enviado un enlace de recuperación a tu correo electrónico."
            else:
                error = "El usuario o el correo no coinciden con nuestros registros."
        except Exception as e:
            error = f"Error al enviar el correo: {e}"
            
    return render_template('forgot_password.html', error=error, success=success)
    
@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_with_token(token):
    s = get_serializer()
    try:
        user_id = s.loads(token, salt='password-reset-salt', max_age=900)
    except Exception:
        return "El enlace de recuperación es inválido o ya ha expirado.", 400
        
    error = None
    success = None
    
    if request.method == 'POST':
        new_password = request.form.get('new_password')
        try:
            new_hash = generate_password_hash(new_password)
            supabase.table('Doctores').update({'password_hash': new_hash}).eq('id', user_id).execute()
            success = "¡Contraseña actualizada con éxito! Ya puedes iniciar sesión."
        except Exception as e:
            error = f"Error al actualizar: {e}"
            
    return render_template('reset_token.html', error=error, success=success)
@app.route('/')
def index():
    if 'user_id' not in session and 'usuario_web' not in session:
        return redirect(url_for('login'))
    return redirect(url_for('dashboard'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        login_input = request.form.get('username')
        password = request.form.get('password')
        
        try:
            user_data = None
            
            res_id = supabase.table('Doctores').select('*').eq('id', login_input).execute()
            if res_id.data and len(res_id.data) > 0:
                user_data = res_id.data[0]
            else:
                res_email = supabase.table('Doctores').select('*').eq('calendar_id', login_input).execute()
                if res_email.data and len(res_email.data) > 0:
                    user_data = res_email.data[0]
            
            if user_data and check_password_hash(user_data['password_hash'], password):
                session['user_id'] = user_data['id']
                session['calendar_id'] = user_data['calendar_id']
                return redirect(url_for('index'))
            else:
                error = "Usuario/Correo o contraseña incorrectos."
        except Exception as e:
            print(f"Error en login: {e}")
            error = "Ocurrió un error al procesar el inicio de sesión."
            
    return render_template('login.html', error=error)

@app.route('/dashboard')
def dashboard():
    if 'usuario_web' not in session and 'user_id' not in session:
        return redirect(url_for('login'))
    print("--- ¡ENTRÓ A LA RUTA DEL DASHBOARD! ---", flush=True)
    
    doctor_actual = session.get('user_id') or session.get('usuario_web')
    calendar_id = session.get('calendar_id')
    
    user_data = {}
    enviadas_global = 0
    enviadas_mes = 0
    confirmadas_hoy = 0
    canceladas_hoy = 0
    promedio = 0.0
    cantidad_encuestas = 0
    total_mensajes_facturables = 0
    costo_base_meta = 0.0
    precio_final_cliente = 0.0
    meses_es = {
        1: "Ene", 2: "Feb", 3: "Mar", 4: "Abr", 5: "May", 6: "Jun",
        7: "Jul", 8: "Ago", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dic"
    }
    texto_ciclo = "Ciclo mensual"
    fecha_miembro = "Histórico total acumulado"

    hoy_str = date.today().isoformat()  # Fecha actual en formato "YYYY-MM-DD"

    try:
        # 1. Obtener todos los datos del doctor (incluyendo created_at y campos de perfil)
        res_doc = supabase.table('Doctores').select('*').eq('id', doctor_actual).execute()
        if not res_doc.data:
            res_doc = supabase.table('Doctores').select('*').eq('calendar_id', calendar_id).execute()
        
        user_data = res_doc.data[0] if res_doc.data else {}
        created_str = user_data.get('created_at')

        if created_str:
            created_dt = datetime.fromisoformat(created_str.replace('Z', '+00:00')).date()
            fecha_miembro = f"Miembro desde {created_dt.day} {meses_es[created_dt.month]} {created_dt.year}"
            reg_day = created_dt.day
            
            today = date.today()
            try:
                inicio_ciclo = date(today.year, today.month, reg_day)
            except ValueError:
                last_day = calendar.monthrange(today.year, today.month)[1]
                inicio_ciclo = date(today.year, today.month, min(reg_day, last_day))
            
            if inicio_ciclo > today:
                if today.month == 1:
                    prev_year, prev_month = today.year - 1, 12
                else:
                    prev_year, prev_month = today.year, today.month - 1
                last_day_prev = calendar.monthrange(prev_year, prev_month)[1]
                inicio_ciclo = date(prev_year, prev_month, min(reg_day, last_day_prev))
            
            inicio_mes_str = inicio_ciclo.isoformat()
            if inicio_ciclo.month == 12:
                next_year, next_month = inicio_ciclo.year + 1, 1
            else:
                next_year, next_month = inicio_ciclo.year, inicio_ciclo.month + 1
            last_day_next = calendar.monthrange(next_year, next_month)[1]
            fin_ciclo = date(next_year, next_month, min(reg_day, last_day_next))
            texto_ciclo = f"Del {inicio_ciclo.day} {meses_es[inicio_ciclo.month]} al {fin_ciclo.day} {meses_es[fin_ciclo.month]}"
        else:
            # Fallback al primer día del mes actual si no se encuentra la fecha de registro
            inicio_mes_str = date.today().replace(day=1).isoformat()
            today = date.today()
            inicio_ciclo = today.replace(day=1)
            if today.month == 12:
                fin_ciclo = date(today.year + 1, 1, 1)
            else:
                fin_ciclo = date(today.year, today.month + 1, 1)
            texto_ciclo = f"Del {inicio_ciclo.day} {meses_es[inicio_ciclo.month]} al {fin_ciclo.day} {meses_es[fin_ciclo.month]}"

        # 2. Consultar la tabla unificada metricas_y_registros en Supabase
        response_uso = supabase.table('metricas_y_registros').select('*').eq('calendar_id', calendar_id).execute()
        
        if response_uso.data:
            registros = response_uso.data
            enviadas_global = len(registros)
            
            print(f"--- REGISTROS EN METRICAS_Y_REGISTROS para {calendar_id} ---", flush=True)
            for r in registros:
                print(f"BD Registro -> Creado: '{r.get('created_at')}' | Estado/Acción: '{r.get('estado_accion')}'", flush=True)
            print(f"Hoy string buscado: '{hoy_str}'", flush=True)
            
            # Definir exactamente qué acciones SÍ generan un cobro/mensaje facturable
            acciones_facturables = ['mensaje_enviado', 'encuesta_calificacion']

            # Filtrar registros válidos del ciclo mensual actual (excluyendo logs internos y acciones de pacientes)
            registros_ciclo = [
                r for r in registros 
                if str(r.get('created_at', '')) >= inicio_mes_str 
                and r.get('estado_accion') in acciones_facturables
            ]
            
            enviadas_mes = len(registros_ciclo)

            # Filtrar registros del día de hoy (para métricas visuales del día)
            registros_hoy = [r for r in registros if str(r.get('created_at', '')).startswith(hoy_str)]
            print(f"Registros coincidentes para hoy: {len(registros_hoy)}", flush=True)
            
            confirmadas_hoy = sum(1 for r in registros_hoy if r.get('estado_accion') == 'cita_confirmada')
            canceladas_hoy = sum(1 for r in registros_hoy if r.get('estado_accion') in ['cita_cancelada', 'cita_reagendada'])

            # 3. Calcular encuestas y satisfacción dentro del ciclo mensual limpio
            encuestas_ciclo = [r for r in registros_ciclo if r.get('estado_accion') == 'encuesta_calificacion' and r.get('calificacion') is not None]
            cantidad_encuestas = len(encuestas_ciclo)
            if cantidad_encuestas > 0:
                total_cal = sum(float(r['calificacion']) for r in encuestas_ciclo)
                promedio = round(total_cal / cantidad_encuestas, 1)

            # 4. Cálculo de consumo de Meta y Modelo de Precios por Niveles (Tiers)
            total_mensajes_facturables = len(registros_ciclo)
            
            # El plan lo define el usuario manualmente en su configuración guardado
            plan_seleccionado = user_data.get('plan_seleccionado') or user_data.get('plan', 'comisionista')
            
            if plan_seleccionado == 'comisionista':
                nombre_plan = "Comisionista"
                precio_final = total_mensajes_facturables * 15.0
            elif plan_seleccionado == 'profesional':
                nombre_plan = "Profesional"
                precio_final = 350.0  # O la cuota fija establecida
            elif plan_seleccionado == 'v_plus':
                nombre_plan = "V. Plus"
                precio_final = 500.0  # O la cuota fija establecida
            else:
                nombre_plan = "Comisionista"
                precio_final = total_mensajes_facturables * 15.0

            # --- NUEVO: Lógica del candado para el panel ---
            limites_planes = {
                'profesional': 60,
                'v_plus': 125
            }
            limite_plan = limites_planes.get(plan_seleccionado, 0)
            candado_activo = False
            
            # Si tiene un plan fijo y ya alcanzó o superó el tope del mes
            if plan_seleccionado in limites_planes and total_mensajes_facturables >= limite_plan:
                candado_activo = True
            # -----------------------------------------------

    except Exception as e:
        import traceback
        print(f"Error crítico en dashboard: {e}", flush=True)
        traceback.print_exc()

    metricas = {
        "citas_enviadas_global": enviadas_global,
        "citas_enviadas_mes": enviadas_mes,
        "texto_ciclo": texto_ciclo,
        "fecha_miembro": fecha_miembro,
        "citas_confirmadas": confirmadas_hoy,
        "citas_canceladas": canceladas_hoy,
        "promedio_satisfaccion": f"{promedio} / 10",
        "total_encuestas": cantidad_encuestas,
        "mensajes_facturables": total_mensajes_facturables,
        "nombre_plan": nombre_plan,
        "precio_final": round(precio_final, 2)
    }

    print("--- DEPURACIÓN DASHBOARD ---", flush=True)
    print("Usuario en sesión:", session.get('user_id'), flush=True)
    print("Diccionario 'metricas' generado:", metricas, flush=True)
    
    return render_template('dashboard.html', user=user_data, datos=metricas)

@app.route('/actualizar-plan', methods=['POST'])
def actualizar_plan():
    if 'usuario_web' not in session and 'user_id' not in session:
        return jsonify({"status": "error", "message": "No autorizado"}), 401
    
    doctor_actual = session.get('user_id') or session.get('usuario_web')
    
    # Obtener los datos enviados en formato JSON desde el modal
    data = request.get_json() or {}
    nuevo_plan = data.get('plan') # Recibe 'comisionista', 'profesional', o 'v_plus'
    
    if not nuevo_plan:
        return jsonify({"status": "error", "message": "No se especificó el plan"}), 400
    
    try:
        # Actualizar en la tabla Doctores de Supabase
        supabase.table('Doctores').update({'plan': nuevo_plan}).eq('id', doctor_actual).execute()
        return jsonify({"status": "success", "mensaje": "Plan actualizado correctamente"})
    except Exception as e:
        print(f"Error al actualizar plan: {e}", flush=True)
        return jsonify({"status": "error", "message": str(e)}), 500
        
@app.route('/change-password', methods=['GET', 'POST'])
def change_password():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    error = None
    success = None
    
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        user_id = session['user_id']
        
        try:
            res = supabase.table('Doctores').select('password_hash').eq('id', user_id).execute()
            if res.data:
                stored_hash = res.data[0].get('password_hash')
                
                if stored_hash and check_password_hash(stored_hash, current_password):
                    new_hash = generate_password_hash(new_password)
                    supabase.table('Doctores').update({'password_hash': new_hash}).eq('id', user_id).execute()
                    success = "¡Contraseña actualizada con éxito!"
                else:
                    error = "La contraseña actual es incorrecta."
            else:
                error = "Usuario no encontrado."
        except Exception as e:
            error = f"Ocurrió un error al actualizar: {e}"
            
    return render_template('change_password.html', error=error, success=success)

@app.route('/logout')
def logout():
    session.pop('usuario_web', None)
    session.pop('user_id', None)
    session.pop('calendar_id', None)
    return redirect(url_for('login'))

@app.route('/toggle-encuestas', methods=['POST'])
def toggle_encuestas():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_id = session['user_id']
    
    try:
        res = supabase.table('Doctores').select('enviar_encuesta').eq('id', user_id).execute()
        current_status = res.data[0].get('enviar_encuesta', False) if res.data else False
        
        new_status = not current_status
        
        supabase.table('Doctores').update({'enviar_encuesta': new_status}).eq('id', user_id).execute()
        
    except Exception as e:
        print(f"Error al cambiar estado de encuestas: {e}")
        
    return redirect(url_for('index'))

@app.route('/status')
def home():
    return "API Activa", 200

@app.route('/ejecutar-proceso-diario', methods=['POST'])
def procesar_desde_supabase():
    try:
        response = supabase.table("Doctores").select("*").execute()
        doctores = response.data if response.data else []
    except Exception as e:
        log(f"Error consultando Supabase: {e}")
        return jsonify({"error": str(e)}), 500

    zona_mexico = pytz.timezone('America/Mexico_City')
    ahora = datetime.now(zona_mexico)
    fecha_hoy = str(ahora.date())

    nombres_dias = {
        "Monday": "Lunes", "Tuesday": "Martes", "Wednesday": "Miercoles",
        "Thursday": "Jueves", "Friday": "Viernes", "Saturday": "Sabado", "Sunday": "Domingo"
    }
    dia_actual_espanol = nombres_dias[ahora.strftime("%A")]

    inicio = ahora.replace(hour=0, minute=0, second=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
    fin = ahora.replace(hour=23, minute=59, second=59).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')

    total_enviados = 0

    for doc in doctores:
        doc_nombre = doc.get("name") or doc.get("nombre") or "Dr. Gerardo"
        cal_id = doc.get("calendar_id") or doc.get("email")
        if not cal_id:
            continue

        if supabase:
            try:
                supabase.table("metricas_y_registros").insert({
                    "calendar_id": cal_id,
                    "estado_accion": "proceso_diario_iniciado"
                }).execute()
            except Exception as ex:
                log(f"Error guardando registro en metricas_y_registros: {ex}")

        calendario = obtener_servicio_calendar_por_doctor(cal_id)
        if not calendario:
            log(f"No se pudo inicializar calendario para {cal_id}")
            continue

        dias_configurados = doc.get("dias_trabajo") or "Lunes,Martes,Miercoles,Jueves,Viernes"
        trabajar_fechas_str = doc.get("trabajar_fecha") or ""
        
        es_dia_laboral_normal = dia_actual_espanol in dias_configurados
        es_fecha_excepcion = fecha_hoy in [f.strip() for f in trabajar_fechas_str.split(",") if f.strip()]

        if not es_dia_laboral_normal and not es_fecha_excepcion:
            continue

        pausa_hasta = doc.get("pausa_hasta")
        if pausa_hasta and fecha_hoy <= pausa_hasta:
            continue

        doc_ocupacion = doc.get("ocupation") or "Atención Psicológica"
        wa_link = doc.get("wa_link") or doc.get("link") or ""
        tel_doc = "".join(filter(str.isdigit, str(wa_link)))

        # >>> CANDADO <<<
        permiso_candado, mensaje_candado = verificar_candado_permite_envio(cal_id)
        if not permiso_candado:
            log(f"Candado activo para {cal_id}: {mensaje_candado}")
            continue

        try:
            eventos = calendario.events().list(
                calendarId=cal_id, 
                timeMin=inicio, 
                timeMax=fin, 
                singleEvents=True, 
                orderBy='startTime'
            ).execute().get('items', [])
        except Exception as e:
            log(f"Error leyendo calendario {cal_id}: {e}")
            continue

        if es_fecha_excepcion and not es_dia_laboral_normal:
            fechas_pendientes = [f.strip() for f in trabajar_fechas_str.split(",") if f.strip() and f.strip() != fecha_hoy]
            nueva_fechas_str = ",".join(fechas_pendientes) if fechas_pendientes else None
            try:
                supabase.table("Doctores").update({"trabajar_fecha": nueva_fechas_str}).eq("calendar_id", cal_id).execute()
            except Exception as ex:
                log(f"Error limpiando trabajar_fecha en Supabase: {ex}")

        try:
            eventos = calendario.events().list(calendarId=cal_id, timeMin=inicio, timeMax=fin, singleEvents=True).execute().get('items', [])
        except Exception as e:
            log(f"Error leyendo calendario {cal_id}: {e}")
            continue

        jornada_registrada = doc.get("jornada_fecha")
        if tel_doc and jornada_registrada != fecha_hoy:
            total_citas_doc = len(eventos)
            params_jornada_doc = [
                {"type": "text", "text": doc_nombre},
                {"type": "text", "text": str(total_citas_doc)}
            ]
            resp_doc = enviar_mensaje(tel_doc, "template", template_params=params_jornada_doc, template_name="jornada_doc")
            if resp_doc and resp_doc.status_code < 400:
                try:
                    supabase.table("Doctores").update({"jornada_fecha": fecha_hoy}).eq("calendar_id", cal_id).execute()
                except Exception as ex:
                    log(f"No se pudo guardar jornada_fecha en Supabase: {ex}")

        ayer_str = str((ahora - timedelta(days=1)).date())
        promedio_str = "Sin calificaciones aún"
        total_respuestas = 0
        
        if supabase:
            try:
                res_metricas = supabase.table("metricas_y_registros").select("*").eq("calendar_id", cal_id).eq("estado_accion", "encuesta_calificacion").execute()
                registros = res_metricas.data or []
                calificaciones_ayer = [
                    r["calificacion"] for r in registros 
                    if r.get("fecha", "").startswith(ayer_str) and r.get("calificacion") is not None
                ]
                if calificaciones_ayer:
                    total_respuestas = len(calificaciones_ayer)
                    promedio = sum(calificaciones_ayer) / total_respuestas
                    promedio_str = f"{promedio:.1f} / 10"
            except Exception as ex:
                log(f"Error calculando promedio de encuestas desde metricas_y_registros: {ex}")

        if tel_doc and total_respuestas > 0:
            mensaje_balance = (
                f"📊 *Reporte de Satisfacción de Ayer*:\n"
                f"Recibiste {total_respuestas} respuesta(s).\n"
                f"Calificación promedio: *{promedio_str}*.\n"
                f"¡Excelente trabajo Dr. {doc_nombre}! *Stein tu Asistente Virtual*"
            )
            enviar_mensaje(tel_doc, "text", contenido=mensaje_balance)

        for evento in eventos:
            titulo = evento.get('summary', '')
            descripcion = evento.get('description', '')
            
            if "✅" in titulo or "❌" in titulo:
                continue

            texto = f"{titulo} {descripcion}"
            digitos = "".join(filter(str.isdigit, texto))
            
            if len(digitos) >= 10:
                telefono_paciente = "52" + digitos[-10:]
                nombre_paciente = extraer_nombre_limpio(titulo)

                start_dt = evento.get('start', {}).get('dateTime', '')
                hora_str = "10:00 am"
                if start_dt:
                    try:
                        dt_obj = datetime.fromisoformat(start_dt).astimezone(zona_mexico)
                        hora_str = dt_obj.strftime('%I:%M %p').lower()
                    except:
                        pass

                params = [
                    {"type": "text", "text": nombre_paciente},
                    {"type": "text", "text": doc_ocupacion},
                    {"type": "text", "text": "de hoy"},
                    {"type": "text", "text": hora_str},
                    {"type": "text", "text": doc_nombre}
                ]

                resp = enviar_mensaje(telefono_paciente, "template", template_params=params, template_name="confirmacion_cita")
                if resp and resp.status_code < 400:
                    total_enviados += 1
                    log(f"Recordatorio enviado a paciente {telefono_paciente}")

                    if supabase:
                        try:
                            supabase.table('metricas_y_registros').insert({
                                'calendar_id': cal_id,
                                'estado_accion': 'mensaje_enviado',
                                'confirmado': False
                            }).execute()
                        except Exception as ex:
                            log(f"Error guardando métrica de mensaje diario en Supabase: {ex}")

    return jsonify({"status": "ok", "enviados": total_enviados}), 200

@app.route('/api/doctor/preferencias-agenda', methods=['POST'])
def guardar_preferencias_agenda():
    try:
        payload = request.get_json(silent=True) or {}
        dias_raw = payload.get("dias_trabajo", "")
        pausa_hasta = payload.get("pausa_hasta")
        frase_pausa = payload.get("frase_pausa")

        user_id = session.get("user_id") or payload.get("doctor_id")
        usuario_web = session.get("usuario_web") or payload.get("usuario_web")

        if not user_id and not usuario_web:
            return jsonify({"error": "Sesión no iniciada o identificador de doctor no encontrado"}), 401

        dias_validos = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
        if isinstance(dias_raw, list):
            lista_dias = [d.strip() for d in dias_raw if d.strip() in dias_validos]
        else:
            lista_dias = [d.strip() for d in str(dias_raw).split(",") if d.strip() in dias_validos]

        if not lista_dias:
            lista_dias = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes"]

        dias_str = ",".join(lista_dias)
        pausa_limpia = str(pausa_hasta).strip() if pausa_hasta and str(pausa_hasta).strip() else None
        frase_limpia = frase_pausa.strip() if isinstance(frase_pausa, str) and frase_pausa.strip() else None

        datos_update = {
            "dias_trabajo": dias_str,
            "pausa_hasta": pausa_limpia,
            "frase_pausa": frase_limpia
        }

        if user_id:
            supabase.table("Doctores").update(datos_update).eq("id", user_id).execute()
        else:
            res_doc = supabase.table("Doctores").select("id").eq("email", usuario_web).execute()
            if res_doc.data and res_doc.data[0].get("id"):
                supabase.table("Doctores").update(datos_update).eq("id", res_doc.data[0]["id"]).execute()
            else:
                supabase.table("Doctores").update(datos_update).eq("usuario", usuario_web).execute()

        return jsonify({
            "ok": True,
            "dias_trabajo": dias_str,
            "pausa_hasta": pausa_limpia,
            "frase_pausa": frase_limpia
        })
    except Exception as e:
        log(f"Error guardando preferencias de agenda desde dashboard: {e}")
        return jsonify({"error": "No se pudieron guardar las preferencias"}), 500

@app.route('/ejecutar-encuesta-nocturna', methods=['POST'])
def ejecutar_encuesta_nocturna():
    if not supabase:
        return jsonify({"error": "Falta configuración de Supabase"}), 500

    try:
        response = supabase.table("Doctores").select("*").eq("enviar_encuesta", True).execute()
        doctores_activos = response.data if response.data else []

        if not doctores_activos:
            return jsonify({"status": "success", "message": "No hay doctores con encuesta activa hoy."}), 200

        zona_mexico = pytz.timezone('America/Mexico_City')
        ahora = datetime.now(zona_mexico)
        inicio = ahora.replace(hour=0, minute=0, second=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
        fin = ahora.replace(hour=23, minute=59, second=59).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')

        for doc in doctores_activos:
            cal_id = doc.get("calendar_id") or doc.get("email")
            doc_nombre = doc.get("name") or doc.get("nombre") or "Doctor"
            
            if not cal_id:
                continue

            calendario = obtener_servicio_calendar_por_doctor(cal_id)
            if not calendario:
                continue
            
            try:
                eventos = calendario.events().list(calendarId=cal_id, timeMin=inicio, timeMax=fin, singleEvents=True).execute().get('items', [])
            except Exception as e:
                log(f"Error leyendo calendario para encuesta {cal_id}: {e}")
                continue

            for evento in eventos:
                titulo = evento.get('summary', '')
                
                if "✅" not in titulo:
                    continue
                
                descripcion = evento.get('description', '')
                texto = f"{titulo} {descripcion}"
                digitos = "".join(filter(str.isdigit, texto))
                
                if len(digitos) >= 10:
                    telefono_paciente = "52" + digitos[-10:]
                    nombre_paciente = extraer_nombre_limpio(titulo)
                    
                    mensaje_encuesta = (
                        f"Hola *{nombre_paciente}*, de parte de *{doc_nombre}* esperamos que tu cita de hoy haya sido excelente. "
                        f"¿Qué tan satisfecho(a) te sientes con la atención recibida del 1 al 10? "
                        f"Puedes responder directamente a este mensaje con tu calificación y un breve comentario. ¡Gracias!"
                    )
                    
                    enviar_mensaje(telefono_paciente, "text", contenido=mensaje_encuesta)

        return jsonify({"status": "success", "message": "Encuestas nocturnas enviadas correctamente a citas confirmadas."}), 200

    except Exception as e:
        print(f"Error en encuesta nocturna: {str(e)}")
        return jsonify({"status": "error", "message": str(e)}), 500

def marcar_evento_calendario(telefono_recibido, accion):
    tel_buscado = limpiar_telefono(telefono_recibido)
    if not supabase:
        return None, None
    
    try:
        response = supabase.table("Doctores").select("*").execute()
        doctores = response.data if response.data else []
    except:
        doctores = []

    zona_mexico = pytz.timezone('America/Mexico_City')
    ahora_mexico = datetime.now(zona_mexico)
    inicio = ahora_mexico.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
    fin = ahora_mexico.replace(hour=23, minute=59, second=59, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
    
    simbolo = "✅" if accion == 'confirmar' else "❌"

    for doc in doctores:
        cal_id = doc.get("calendar_id") or doc.get("email")
        if not cal_id:
            continue
        
        calendario = obtener_servicio_calendar_por_doctor(cal_id)
        if not calendario:
            continue

        try:
            eventos_result = calendario.events().list(calendarId=cal_id, timeMin=inicio, timeMax=fin, singleEvents=True).execute()
            for evento in eventos_result.get('items', []):
                titulo = evento.get('summary', '')
                descripcion = evento.get('description', '')
                texto_completo = f"{titulo} {descripcion}"
                
                if tel_buscado in limpiar_telefono(texto_completo):
                    nombre_paciente = extraer_nombre_limpio(titulo)
                    titulo_limpio = titulo.replace(' ✅', '').replace(' ❌', '').replace('✅', '').replace('❌', '').strip()

                    if simbolo in titulo:
                        return doc, nombre_paciente
                    
                    nuevo_titulo = f"{titulo_limpio} {simbolo}"
                    
                    calendario.events().patch(
                        calendarId=cal_id, 
                        eventId=evento['id'], 
                        body={'summary': nuevo_titulo}
                    ).execute()
                    log(f"¡Calendario actualizado con {simbolo} para el evento: {nuevo_titulo}!")
                    return doc, nombre_paciente
        except Exception as e:
            log(f"Error actualizando calendario {cal_id}: {e}")
    return None, None

def buscar_doctor_y_paciente_por_telefono(telefono_recibido):
    tel_buscado = limpiar_telefono(telefono_recibido)
    if not supabase:
        return None, None
    
    try:
        response = supabase.table("Doctores").select("*").execute()
        doctores = response.data if response.data else []
    except:
        doctores = []

    zona_mexico = pytz.timezone('America/Mexico_City')
    ahora_mexico = datetime.now(zona_mexico)
    inicio = ahora_mexico.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
    fin = ahora_mexico.replace(hour=23, minute=59, second=59, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')

    for doc in doctores:
        cal_id = doc.get("calendar_id") or doc.get("email")
        if not cal_id:
            continue
        
        calendario = obtener_servicio_calendar_por_doctor(cal_id)
        if not calendario:
            continue

        try:
            eventos_result = calendario.events().list(calendarId=cal_id, timeMin=inicio, timeMax=fin, singleEvents=True).execute()
            for evento in eventos_result.get('items', []):
                titulo = evento.get('summary', '')
                descripcion = evento.get('description', '')
                texto_completo = f"{titulo} {descripcion}"
                
                if tel_buscado in limpiar_telefono(texto_completo):
                    nombre_paciente = extraer_nombre_limpio(titulo)
                    return doc, nombre_paciente
        except Exception as e:
            log(f"Error buscando doctor en calendario {cal_id}: {e}")
    return None, None

def procesar_webhook_asincrono(data):
    try:
        val = data['entry'][0]['changes'][0]['value']
        if 'messages' in val:
            msg = val['messages'][0]
            telefono_cliente = msg.get('from')
            
            texto = ""
            if msg.get('type') == 'button':
                texto = msg.get('button', {}).get('text', '').lower()
            elif msg.get('type') == 'text':
                texto = msg.get('text', {}).get('body', '').lower()
            
            log(f"Mensaje recibido de {telefono_cliente}: {texto}")

            doc_encontrado = buscar_doctor_por_telefono(telefono_cliente)
            if doc_encontrado:
                doc_nombre = doc_encontrado.get("name") or doc_encontrado.get("nombre") or "Doctor"
                doc_cal_id = doc_encontrado.get("calendar_id")

                if any(k in texto for k in ["empecemos"]):
                    zona_mexico = pytz.timezone('America/Mexico_City')
                    ahora = datetime.now(zona_mexico)

                    indice_actual = doc_encontrado.get("indice_frase_doc") or 0
                    frase_pro, siguiente_indice = obtener_frase_profesional(indice_actual)
                    frase_pac = obtener_frase_paciente_hoy()

                    try:
                        supabase.table("Doctores").update({
                            "frase_del_dia": frase_pac,
                            "indice_frase_doc": siguiente_indice,
                            "jornada_fecha": str(ahora.date())
                        }).eq("calendar_id", doc_cal_id).execute()
                    except Exception as e:
                        log(f"Error actualizando frases de jornada en Supabase: {e}")

                    resp_doc = (
                        '¡Perfecto! es un buen momento para empezar el día, "Stein tu Asistente Virtual" *activado*.\n'
                        f"*{frase_pro}*\n"
                        '*El equipo de Stein te desea felices fiestas Decembrinas🎄*'
                    )
                    enviar_mensaje(telefono_cliente, "text", contenido=resp_doc)
                    return

                elif any(k in texto for k in ["trabajo el fin de semana", "trabajar fin de semana", "trabajo sabado y domingo"]):
                    zona_mexico = pytz.timezone('America/Mexico_City')
                    ahora = datetime.now(zona_mexico)
                    hoy_date = ahora.date()
                    
                    sabado_date = hoy_date + timedelta(days=((5 - hoy_date.weekday() + 7) % 7))
                    domingo_date = hoy_date + timedelta(days=((6 - hoy_date.weekday() + 7) % 7))
                    trabajar_str = f"{sabado_date},{domingo_date}"
                    
                    try:
                        supabase.table("Doctores").update({
                            "trabajar_fecha": trabajar_str
                        }).eq("calendar_id", doc_cal_id).execute()
                    except Exception as e:
                        log(f"Error guardando trabajar_fecha en Supabase: {e}")
                        
                    resp_doc = f"Entendido Dr. {doc_nombre}, he habilitado la agenda para trabajar este fin de semana ({sabado_date} y {domingo_date}). *Stein tu Asistente Virtual*"
                    enviar_mensaje(telefono_cliente, "text", contenido=resp_doc)
                    return

                elif any(k in texto for k in ["trabajo este sabado", "trabajo el sabado"]):
                    zona_mexico = pytz.timezone('America/Mexico_City')
                    ahora = datetime.now(zona_mexico)
                    hoy_date = ahora.date()
                    sabado_date = hoy_date + timedelta(days=((5 - hoy_date.weekday() + 7) % 7))
                    
                    try:
                        supabase.table("Doctores").update({
                            "trabajar_fecha": str(sabado_date)
                        }).eq("calendar_id", doc_cal_id).execute()
                    except Exception as e:
                        log(f"Error guardando trabajar_fecha en Supabase: {e}")
                        
                    resp_doc = f"Entendido Dr. {doc_nombre}, he habilitado la agenda para trabajar este sábado {sabado_date}. *Stein tu Asistente Virtual*"
                    enviar_mensaje(telefono_cliente, "text", contenido=resp_doc)
                    return

                elif any(k in texto for k in ["trabajo este domingo", "trabajo el domingo"]):
                    zona_mexico = pytz.timezone('America/Mexico_City')
                    ahora = datetime.now(zona_mexico)
                    hoy_date = ahora.date()
                    domingo_date = hoy_date + timedelta(days=((6 - hoy_date.weekday() + 7) % 7))
                    
                    try:
                        supabase.table("Doctores").update({
                            "trabajar_fecha": str(domingo_date)
                        }).eq("calendar_id", doc_cal_id).execute()
                    except Exception as e:
                        log(f"Error guardando trabajar_fecha en Supabase: {e}")
                        
                    resp_doc = f"Entendido Dr. {doc_nombre}, he habilitado la agenda para trabajar este domingo {domingo_date}. *Stein tu Asistente Virtual*"
                    enviar_mensaje(telefono_cliente, "text", contenido=resp_doc)
                    return

                elif any(k in texto for k in ["hoy no trabajo", "no trabajo", "descanso"]):
                    zona_mexico = pytz.timezone('America/Mexico_City')
                    ahora = datetime.now(zona_mexico)
                    fecha_hoy = ahora.date()
                    
                    fecha_pausa_fin = fecha_hoy
                    
                    match_fecha = re.search(r'(\d{1,2})[-/](\d{1,2})[-/](\d{4})', texto)
                    if match_fecha:
                        dia, mes, anio = map(int, match_fecha.groups())
                        try:
                            fecha_pausa_fin = date(anio, mes, dia)
                        except ValueError:
                            pass
                    else:
                        dias_semana_map = {
                            "lunes": 0, "martes": 1, "miércoles": 2, "miercoles": 2, 
                            "jueves": 3, "viernes": 4, "sábado": 5, "sabado": 5, "domingo": 6
                        }
                        for nombre_dia, dia_num in dias_semana_map.items():
                            if nombre_dia in texto:
                                dias_a_sumar = (dia_num - fecha_hoy.weekday() + 7) % 7
                                if dias_a_sumar == 0:
                                    dias_a_sumar = 7
                                fecha_pausa_fin = fecha_hoy + timedelta(days=dias_a_sumar)
                                break

                    fecha_pausa_str = str(fecha_pausa_fin)
                    
                    try:
                        supabase.table("Doctores").update({
                            "jornada_fecha": str(fecha_hoy),
                            "pausa_hasta": fecha_pausa_str
                        }).eq("calendar_id", doc_cal_id).execute()
                    except Exception as e:
                        log(f"Error actualizando pausa en Supabase: {e}")
                    
                    frase_pausa_custom = doc_encontrado.get("frase_pausa")
                    if fecha_pausa_fin > fecha_hoy:
                        resp_doc = f"Entendido Dr. {doc_nombre}, he pausado las notificaciones desde hoy hasta el {fecha_pausa_str}. Disfrute sus vacaciones o descanso. *Stein tu Asistente Virtual*"
                    else:
                        resp_doc = f"Siempre es bueno tomarse el día para darse un respiro, bajar el cortisol y despejar la mente, que descanse *{doc_nombre}*. Hasta mañana *Stein tu Asistente Virtual*"
                    
                    enviar_mensaje(telefono_cliente, "text", contenido=resp_doc)
                    return
            
            if any(k in texto for k in ["si, confirmar", "confirmar", "si","sí", "si, confirmo", "confirmo", "confirmado", "ok", "ahi nos vemos", "esta bien", "claro que sí", "claro", "estaré", "ahí estaré", "puntual", "ahi"]):
                # --- SUSTITUIMOS SOLO LA BÚSQUEDA CIEGA POR DESAMBIGUACIÓN INTELIGENTE ---
                zona_mexico = pytz.timezone('America/Mexico_City')
                ahora = datetime.now(zona_mexico)
                inicio_dia = ahora.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
                fin_dia = ahora.replace(hour=23, minute=59, second=59, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
                telefono_10 = telefono_cliente[-10:]

                doc = None
                nombre_paciente = ""
                citas_encontradas = []

                res_docs = supabase.table("Doctores").select("*").execute()
                for d in (res_docs.data or []):
                    c_id = d.get("calendar_id") or d.get("email")
                    if not c_id: continue
                    cal_serv = obtener_servicio_calendar_por_doctor(c_id)
                    if not cal_serv: continue
                    try:
                        evs = cal_serv.events().list(calendarId=c_id, timeMin=inicio_dia, timeMax=fin_dia, singleEvents=True).execute().get('items', [])
                        for ev in evs:
                            t_ev = f"{ev.get('summary', '')} {ev.get('description', '')}"
                            # 1. Validar que sea el teléfono correcto
                            if telefono_10 in "".join(filter(str.isdigit, t_ev)):
                                sum_actual = ev.get('summary', '')
                                # 2. FILTRO DE SEGURIDAD CLAVE: Si la cita ya tiene ✅ o ❌, 
                                # la ignoramos para evitar sobreescrituras o confusiones con citas pasadas del día.
                                if '✅' in sum_actual or '❌' in sum_actual:
                                    continue

                                st_dt = ev.get('start', {}).get('dateTime')
                                if st_dt:
                                    dt_c = datetime.fromisoformat(st_dt).astimezone(zona_mexico)
                                    citas_encontradas.append({"doc": d, "evento": ev, "cal_id": c_id, "dt": dt_c})
                    except Exception:
                        pass

                if citas_encontradas:
                    mas_cercana = min(citas_encontradas, key=lambda x: abs((x["dt"] - ahora).total_seconds()))
                    doc = mas_cercana["doc"]
                    cal_id_encontrado = mas_cercana["cal_id"]
                    evento_encontrado = mas_cercana["evento"]
                    
                    sum_act = evento_encontrado.get('summary', '')
                    nombre_paciente = extraer_nombre_limpio(sum_act) if 'extraer_nombre_limpio' in globals() else sum_act
                # ------------------------------------------------------------------------
                    cal_serv_obj = obtener_servicio_calendar_por_doctor(cal_id_encontrado)
                    limpio_sum = sum_act.replace('✅', '').replace('❌', '').strip()
                    cal_serv_obj.events().patch(
                        calendarId=cal_id_encontrado,
                        eventId=evento_encontrado['id'],
                        body={'summary': f"✅ {limpio_sum}"}
                    ).execute()
                    
                if doc:
                    doc_nombre = doc.get("name") or doc.get("nombre") or "Doctor"
                    doc_cal_id = doc.get("calendar_id")
                    wa_link = doc.get("wa_link") or doc.get("link") or ""

                    # Definimos la hora y fecha en formato texto aquí mismo para usarla sin errores
                    hora_cita_str = mas_cercana["dt"].strftime('%H:%M')
                    fecha_cita_str = mas_cercana["dt"].strftime('%Y-%m-%d')
                    
                    # NUEVO: Registro en la tabla de métricas y registros unificada
                    try:
                        supabase.table('metricas_y_registros').insert({
                            'calendar_id': doc_cal_id,
                            'estado_accion': 'cita_confirmada',
                            'confirmado': True
                        }).execute()
                    except Exception as e:
                        log(f"Error guardando métrica de confirmación en Supabase: {e}")
                        
                    # NUEVO: Insertar en recordatorios_ativos para el recordatorio de la hora
                    try:
                        supabase.table('recordatorios_activos').insert({
                            'telefono_paciente': telefono_cliente,
                            'doctor_id': doc_cal_id,
                            'nombre_paciente': nombre_paciente,
                            'fecha_cita': fecha_cita_str,
                            'hora_cita': hora_cita_str
                        }).execute()
                    except Exception as e:
                        log(f"Error al registrar recordatorio activo: {e}")

                    frase_confirmacion = obtener_frase_paciente_hoy()
                    try:
                        res_doc_frase = supabase.table("Doctores").select("frase_del_dia").eq("calendar_id", doc_cal_id).execute()
                        if res_doc_frase.data and res_doc_frase.data[0].get("frase_del_dia"):
                            frase_confirmacion = res_doc_frase.data[0].get("frase_del_dia")
                    except Exception as e:
                        log(f"Error consultando frase_del_dia en Supabase: {e}")

                    respuesta_texto = (
                        f"*¡Perfecto!* Se ha confirmado tu cita de hoy con {doc_nombre}. Dudas o aclaraciones, comunícate aquí: {wa_link}.\n"
                        f"*{frase_confirmacion}*\n"
                        f"*¡Que tenga un excelente día!*"
                    )
                    enviar_mensaje(telefono_cliente, "text", contenido=respuesta_texto)
                    
                    tel_doc = "".join(filter(str.isdigit, str(wa_link)))
                    if tel_doc:
                        enviar_mensaje(tel_doc, "text", contenido=f"✅ El paciente *{nombre_paciente}* ha confirmado su cita de hoy a las *{hora_cita_str}*.")
              
            # ----------------------------------------------------------------------------------
            
            elif any(k in texto for k in ["no", "reagendar", "cancelar", "no, cancelar", "cambiar", "no, cancelar", "sali", "salí", "salir", "mañana", "mal", "otro día", "no puedo"]):
                # --- SUSTITUIMOS SOLO LA BÚSQUEDA CIEGA POR DESAMBIGUACIÓN INTELIGENTE ---
                zona_mexico = pytz.timezone('America/Mexico_City')
                ahora = datetime.now(zona_mexico)
                inicio_dia = ahora.replace(hour=0, minute=0, second=0, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
                fin_dia = ahora.replace(hour=23, minute=59, second=59, microsecond=0).astimezone(pytz.utc).isoformat().replace('+00:00', 'Z')
                telefono_10 = telefono_cliente[-10:]

                doc = None
                nombre_paciente = ""
                citas_encontradas = []

                res_docs = supabase.table("Doctores").select("*").execute()
                for d in (res_docs.data or []):
                    c_id = d.get("calendar_id") or d.get("email")
                    if not c_id: continue
                    cal_serv = obtener_servicio_calendar_por_doctor(c_id)
                    if not cal_serv: continue
                    try:
                        evs = cal_serv.events().list(calendarId=c_id, timeMin=inicio_dia, timeMax=fin_dia, singleEvents=True).execute().get('items', [])
                        for ev in evs:
                            t_ev = f"{ev.get('summary', '')} {ev.get('description', '')}"
                            if telefono_10 in "".join(filter(str.isdigit, t_ev)):
                                sum_actual = ev.get('summary', '')
                                # 2. FILTRO DE SEGURIDAD CLAVE: Si la cita ya tiene ✅ o ❌, 
                                # la ignoramos para evitar sobreescrituras o confusiones con citas pasadas del día.
                                if '✅' in sum_actual or '❌' in sum_actual:
                                    continue

                                st_dt = ev.get('start', {}).get('dateTime')
                                if st_dt:
                                    dt_c = datetime.fromisoformat(st_dt).astimezone(zona_mexico)
                                    citas_encontradas.append({"doc": d, "evento": ev, "cal_id": c_id, "dt": dt_c})
                    except Exception:
                        pass

                if citas_encontradas:
                    mas_cercana = min(citas_encontradas, key=lambda x: abs((x["dt"] - ahora).total_seconds()))
                    doc = mas_cercana["doc"]
                    cal_id_encontrado = mas_cercana["cal_id"]
                    evento_encontrado = mas_cercana["evento"]

                    # Aseguramos que la hora y fecha estén siempre disponibles
                    hora_cita_str = mas_cercana["dt"].strftime('%H:%M')
                    fecha_cita_str = mas_cercana["dt"].strftime('%Y-%m-%d')
                    
                    sum_act = evento_encontrado.get('summary', '')
                    nombre_paciente = extraer_nombre_limpio(sum_act) if 'extraer_nombre_limpio' in globals() else sum_act

                    cal_serv_obj = obtener_servicio_calendar_por_doctor(cal_id_encontrado)
                    limpio_sum = sum_act.replace('✅', '').replace('❌', '').strip()
                    cal_serv_obj.events().patch(
                        calendarId=cal_id_encontrado,
                        eventId=evento_encontrado['id'],
                        body={'summary': f"❌ {limpio_sum}"}
                    ).execute()
                # ------------------------------------------------------------------------
                if doc:
                    doc_nombre = doc.get("name") or doc.get("nombre") or "Doctor"
                    doc_cal_id = doc.get("calendar_id")
                    wa_link = doc.get("wa_link") or doc.get("link") or ""

                    # NUEVO: Registro en la tabla de métricas y registros unificada para cancelación/reagendar
                    try:
                        supabase.table('metricas_y_registros').insert({
                            'calendar_id': doc_cal_id,
                            'estado_accion': 'cita_cancelada',
                            'confirmado': False
                        }).execute()
                    except Exception as e:
                        log(f"Error guardando métrica de cancelación en Supabase: {e}")

                    # Cuando el paciente cancela la cita:
                    try:
                        supabase.table('recordatorios_activos') \
                            .delete() \
                            .eq('telefono_paciente', telefono_cliente) \
                            .eq('doctor_id', doc_cal_id) \
                            .execute()
                        print("Cita eliminada de recordatorios_ativos por cancelación")
                    except Exception as e:
                        log(f"Error al limpiar recordatorio por cancelación: {e}")

                    respuesta_texto = f"*Se ha cancelado tu cita.* Para reagendar, por favor comunícate con *{doc_nombre}*.\n *Da clic en el link de Whatsapp* aquí: {wa_link} con gusto atenderemos tu solicitud.\n *¡Que tenga un excelente día!*"
                    enviar_mensaje(telefono_cliente, "text", contenido=respuesta_texto)
                    
                    tel_doc = "".join(filter(str.isdigit, str(wa_link)))
                    if tel_doc:
                        enviar_mensaje(tel_doc, "text", contenido=f"❌ El paciente *{nombre_paciente}* indicó que necesita reagendar su cita de hoy a las *{hora_cita_str}*.\n *IMPORTANTE* comunicate con él, para que no pierda su cita.")
            
            elif not doc_encontrado:
                match_cal = re.search(r'\b([1-9]|10)\b', texto)
                if match_cal:
                    calificacion = int(match_cal.group(1))
                    doc, nombre_paciente = buscar_doctor_y_paciente_por_telefono(telefono_cliente)
                    
                    if doc:
                        doc_cal_id = doc.get("calendar_id")
                        try:
                            zona_mexico = pytz.timezone('America/Mexico_City')
                            
                            supabase.table('metricas_y_registros').insert({
                                'calendar_id': doc_cal_id,
                                'estado_accion': 'encuesta_calificacion',
                                'calificacion': calificacion,
                                'confirmado': False
                            }).execute()
                            
                            log(f"Encuesta registrada: {calificacion} para calendar_id: {doc_cal_id}")
                        except Exception as e:
                            log(f"Error guardando encuesta en Supabase: {e}")

                    enviar_mensaje(telefono_cliente, "text", contenido="¡Muchas gracias por tu retroalimentación! La hemos registrado con éxito.")
                    return
    except Exception as e:
        log(f"Error general en procesar_webhook_asincrono: {e}")

@app.route('/webhook', methods=['GET', 'POST'])
def webhook():
    if request.method == 'GET':
        mode = request.args.get('hub.mode')
        token = request.args.get('hub.verify_token')
        challenge = request.args.get('hub.challenge')
        if mode and token and mode == 'subscribe' and token == VERIFY_TOKEN:
            return challenge, 200
        return 'Error de verificación', 403
    elif request.method == 'POST':
        data = request.json
        threading.Thread(target=procesar_webhook_asincrono, args=(data,)).start()
        return jsonify({"status": "received"}), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
