import urllib.parse   
import streamlit as st
from google import genai   
from google.genai import types        
 
import json         
import re        
import stripe            
      
import io     
import os   
import time
import random 
import datetime
if "sujet_genere" not in st.session_state:
    st.session_state.sujet_genere = ""
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Cookie manager (optionnel)
try:
    import extra_streamlit_components as stx
    COOKIES_DISPONIBLES = True
except ImportError:
    COOKIES_DISPONIBLES = False

# ============================================================
# TRADUCTIONS DE SECOURS
# ============================================================
TRADUCTIONS_SECOURS = {
    "fr": {
        "free_question_title": "🎁 Votre première question est offerte",
        "free_question_subtitle": "Posez votre question gratuitement et découvrez la qualité de la correction. Aucune carte bancaire requise.",
        "free_question_used": "✅ Vous avez utilisé votre question gratuite",
        "free_question_used_msg": "Pour continuer à recevoir des corrections illimitées, débloquez l'accès complet pour seulement 5€ (paiement unique).",
        "free_question_remaining": "Il vous reste 1 question gratuite.",
        "free_question_label": "Posez votre question de maths :",
        "free_question_button": "Obtenir ma correction gratuite",
        "free_question_cta": "🚀 Débloquer l'accès illimité pour 5€",
        "email_label": "📧 Votre adresse email",
        "email_placeholder": "exemple@email.com",
        "email_help": "Nous utilisons votre email uniquement pour vérifier que vous n'avez pas déjà utilisé votre question gratuite.",
        "email_invalid": "⚠️ Veuillez saisir une adresse email valide.",
        "email_already_used": "❌ Cette adresse email a déjà utilisé sa question gratuite. Débloquez l'accès complet pour 5€ pour continuer.",
        "email_step_title": "Étape 1 : Identifiez-vous",
        "question_step_title": "Étape 2 : Posez votre question",
        "email_continue_btn": "Continuer vers ma question gratuite →",
        "email_verified": "✅ Email vérifié. Vous pouvez maintenant poser votre question gratuite.",
        "coach_question": "As-tu compris cette étape ? Veux-tu que nous passions à la suite ?",
        "coach_yes": "Oui, j'ai compris",
        "coach_no": "Non, explique autrement",
        "coach_finish": "J'ai terminé, montre-moi le récapitulatif",
        "coach_done": "🎉 Bravo ! Tu as terminé toutes les étapes.",
        "coach_step": "Étape",
        "coach_restart": "🔄 Recommencer un nouvel exercice",
        "coach_summary": "📋 Récapitulatif de ta progression",
        "button_download_pdf": "📥 Télécharger la correction en PDF",
        "spinner": "⏳ Génération de l'étape...",
        "warning_empty": "⚠️ Merci de saisir un énoncé.",
        "ai_init_error": "Erreur d'initialisation IA : {error}",
        "verif_error": "Erreur de vérification du paiement.",
        "pdf_title": "Ma Correction Personnalisée",
        "pdf_enonce": "📌 Énoncé soumis :",
        "pdf_resolution": "📝 Résolution pas à pas :",
        "preambule_title": "📖 Rappel de cours",
        "exemple_concret_title": "💡 Exemple concret",
        "exemple_theorique_title": "🧮 Exemple théorique",
        
        "retry_button": "🔄 Réessayer",
    },
    "en": {
        "free_question_title": "🎁 Your first question is free",
        "free_question_subtitle": "Ask your question for free and discover the quality of the correction. No credit card required.",
        "free_question_used": "✅ You have used your free question",
        "free_question_used_msg": "To keep receiving unlimited corrections, unlock full access for only €5 (one-time payment).",
        "free_question_remaining": "You have 1 free question left.",
        "free_question_label": "Ask your math question:",
        "free_question_button": "Get my free correction",
        "free_question_cta": "🚀 Unlock unlimited access for €5",
        "email_label": "📧 Your email address",
        "email_placeholder": "example@email.com",
        "email_help": "We use your email only to verify that you haven't already used your free question.",
        "email_invalid": "⚠️ Please enter a valid email address.",
        "email_already_used": "❌ This email has already used its free question. Unlock full access for €5 to continue.",
        "email_step_title": "Step 1: Identify yourself",
        "question_step_title": "Step 2: Ask your question",
        "email_continue_btn": "Continue to my free question →",
        "email_verified": "✅ Email verified. You can now ask your free question.",
        "coach_question": "Did you understand this step? Shall we move on?",
        "coach_yes": "Yes, I understood",
        "coach_no": "No, explain differently",
        "coach_finish": "I'm done, show me the summary",
        "coach_done": "🎉 Well done! You completed all the steps.",
        "coach_step": "Step",
        "coach_restart": "🔄 Start a new exercise",
        "coach_summary": "📋 Summary of your progression",
        "button_download_pdf": "📥 Download correction as PDF",
        "spinner": "⏳ Generating step...",
        "warning_empty": "⚠️ Please enter a statement.",
        "ai_init_error": "AI initialization error: {error}",
        "verif_error": "Payment verification error.",
        "pdf_title": "My Personalized Correction",
        "pdf_enonce": "📌 Submitted statement:",
        "pdf_resolution": "📝 Step-by-step resolution:",
        "preambule_title": "📖 Course reminder",
        "exemple_concret_title": "💡 Concrete example",
        "exemple_theorique_title": "🧮 Theoretical example",
        "retry_button": "🔄 Retry",
    },
    "de": {
        "free_question_title": "🎁 Ihre erste Frage ist kostenlos",
        "free_question_subtitle": "Stellen Sie Ihre Frage kostenlos und entdecken Sie die Qualität der Korrektur. Keine Kreditkarte erforderlich.",
        "free_question_used": "✅ Sie haben Ihre kostenlose Frage verwendet",
        "free_question_used_msg": "Um weiterhin unbegrenzte Korrekturen zu erhalten, schalten Sie den Vollzugang für nur 5€ frei (Einmalzahlung).",
        "free_question_remaining": "Sie haben noch 1 kostenlose Frage.",
        "free_question_label": "Stellen Sie Ihre Mathefrage:",
        "free_question_button": "Kostenlose Korrektur erhalten",
        "free_question_cta": "🚀 Unbegrenzten Zugang für 5€ freischalten",
        "email_label": "📧 Ihre E-Mail-Adresse",
        "email_placeholder": "beispiel@email.com",
        "email_help": "Wir verwenden Ihre E-Mail nur, um zu prüfen, ob Sie Ihre kostenlose Frage bereits verwendet haben.",
        "email_invalid": "⚠️ Bitte geben Sie eine gültige E-Mail-Adresse ein.",
        "email_already_used": "❌ Diese E-Mail hat ihre kostenlose Frage bereits verwendet. Schalten Sie den Vollzugang für 5€ frei.",
        "email_step_title": "Schritt 1: Identifizieren Sie sich",
        "question_step_title": "Schritt 2: Stellen Sie Ihre Frage",
        "email_continue_btn": "Weiter zu meiner kostenlosen Frage →",
        "email_verified": "✅ E-Mail verifiziert. Sie können jetzt Ihre kostenlose Frage stellen.",
        "coach_question": "Hast du diesen Schritt verstanden? Wollen wir weitermachen?",
        "coach_yes": "Ja, ich habe verstanden",
        "coach_no": "Nein, anders erklären",
        "coach_finish": "Ich bin fertig, zeig mir die Zusammenfassung",
        "coach_done": "🎉 Gut gemacht! Du hast alle Schritte abgeschlossen.",
        "coach_step": "Schritt",
        "coach_restart": "🔄 Neue Übung starten",
        "coach_summary": "📋 Zusammenfassung deines Fortschritts",
        "button_download_pdf": "📥 Korrektur als PDF herunterladen",
        "spinner": "⏳ Schritt wird generiert...",
        "warning_empty": "⚠️ Bitte geben Sie eine Aufgabe ein.",
        "ai_init_error": "KI-Initialisierungsfehler: {error}",
        "verif_error": "Fehler bei der Zahlungsüberprüfung.",
        "pdf_title": "Meine personalisierte Korrektur",
        "pdf_enonce": "📌 Eingereichte Aufgabe:",
        "pdf_resolution": "📝 Schritt-für-Schritt-Lösung:",
        "preambule_title": "📖 Kurserinnerung",
        "exemple_concret_title": "💡 Konkretes Beispiel",
        "exemple_theorique_title": "🧮 Theoretisches Beispiel",
        "retry_button": "🔄 Erneut versuchen",
    },
    "es": {
        "free_question_title": "🎁 Tu primera pregunta es gratis",
        "free_question_subtitle": "Haz tu pregunta gratis y descubre la calidad de la corrección. No se requiere tarjeta de crédito.",
        "free_question_used": "✅ Has usado tu pregunta gratuita",
        "free_question_used_msg": "Para seguir recibiendo correcciones ilimitadas, desbloquea el acceso completo por solo 5€ (pago único).",
        "free_question_remaining": "Te queda 1 pregunta gratuita.",
        "free_question_label": "Haz tu pregunta de matemáticas:",
        "free_question_button": "Obtener mi corrección gratuita",
        "free_question_cta": "🚀 Desbloquear acceso ilimitado por 5€",
        "email_label": "📧 Tu dirección de correo",
        "email_placeholder": "ejemplo@email.com",
        "email_help": "Usamos tu correo solo para verificar que no hayas usado ya tu pregunta gratuita.",
        "email_invalid": "⚠️ Por favor, introduce un correo válido.",
        "email_already_used": "❌ Este correo ya ha usado su pregunta gratuita. Desbloquea el acceso completo por 5€.",
        "email_step_title": "Paso 1: Identifícate",
        "question_step_title": "Paso 2: Haz tu pregunta",
        "email_continue_btn": "Continuar a mi pregunta gratuita →",
        "email_verified": "✅ Correo verificado. Ya puedes hacer tu pregunta gratuita.",
        "coach_question": "¿Has entendido este paso? ¿Pasamos al siguiente?",
        "coach_yes": "Sí, lo he entendido",
        "coach_no": "No, explica de otra forma",
        "coach_finish": "He terminado, muéstrame el resumen",
        "coach_done": "🎉 ¡Bien hecho! Has completado todos los pasos.",
        "coach_step": "Paso",
        "coach_restart": "🔄 Empezar un nuevo ejercicio",
        "coach_summary": "📋 Resumen de tu progreso",
        "button_download_pdf": "📥 Descargar corrección en PDF",
        "spinner": "⏳ Generando paso...",
        "warning_empty": "⚠️ Por favor, introduce un enunciado.",
        "ai_init_error": "Error de inicialización IA: {error}",
        "verif_error": "Error de verificación del pago.",
        "pdf_title": "Mi Corrección Personalizada",
        "pdf_enonce": "📌 Enunciado enviado:",
        "pdf_resolution": "📝 Resolución paso a paso:",
        "preambule_title": "📖 Recordatorio del curso",
        "exemple_concret_title": "💡 Ejemplo concreto",
        "exemple_theorique_title": "🧮 Ejemplo teórico",
        "retry_button": "🔄 Reintentar",
    },
    "it": {
        "free_question_title": "🎁 La tua prima domanda è gratuita",
        "free_question_subtitle": "Fai la tua domanda gratuitamente e scopri la qualità della correzione. Nessuna carta di credito richiesta.",
        "free_question_used": "✅ Hai usato la tua domanda gratuita",
        "free_question_used_msg": "Per continuare a ricevere correzioni illimitate, sblocca l'accesso completo per soli 5€ (pagamento unico).",
        "free_question_remaining": "Ti resta 1 domanda gratuita.",
        "free_question_label": "Fai la tua domanda di matematica:",
        "free_question_button": "Ottieni la mia correzione gratuita",
        "free_question_cta": "🚀 Sblocca l'accesso illimitato per 5€",
        "email_label": "📧 Il tuo indirizzo email",
        "email_placeholder": "esempio@email.com",
        "email_help": "Usiamo la tua email solo per verificare che tu non abbia già usato la domanda gratuita.",
        "email_invalid": "⚠️ Inserisci un indirizzo email valido.",
        "email_already_used": "❌ Questa email ha già usato la sua domanda gratuita. Sblocca l'accesso completo per 5€.",
        "email_step_title": "Passo 1: Identificati",
        "question_step_title": "Passo 2: Fai la tua domanda",
        "email_continue_btn": "Continua verso la mia domanda gratuita →",
        "email_verified": "✅ Email verificata. Ora puoi fare la tua domanda gratuita.",
        "coach_question": "Hai capito questo passaggio? Passiamo al prossimo?",
        "coach_yes": "Sì, ho capito",
        "coach_no": "No, spiega in modo diverso",
        "coach_finish": "Ho finito, mostrami il riepilogo",
        "coach_done": "🎉 Bravo! Hai completato tutti i passaggi.",
        "coach_step": "Passo",
        "coach_restart": "🔄 Inizia un nuovo esercizio",
        "coach_summary": "📋 Riepilogo dei tuoi progressi",
        "button_download_pdf": "📥 Scarica la correzione in PDF",
        "spinner": "⏳ Generazione del passaggio...",
        "warning_empty": "⚠️ Inserisci un enunciato.",
        "ai_init_error": "Errore di inizializzazione IA: {error}",
        "verif_error": "Errore di verifica del pagamento.",
        "pdf_title": "La Mia Correzione Personalizzata",
        "pdf_enonce": "📌 Enunciato inviato:",
        "pdf_resolution": "📝 Risoluzione passo dopo passo:",
        "preambule_title": "📖 Promemoria del corso",
        "exemple_concret_title": "💡 Esempio concreto",
        "exemple_theorique_title": "🧮 Esempio teorico",
        "retry_button": "🔄 Riprova",
    },
    "ar": {
        "free_question_title": "🎁 سؤالك الأول مجاني",
        "free_question_subtitle": "اطرح سؤالك مجانًا واكتشف جودة التصحيح. لا حاجة لبطاقة بنكية.",
        "free_question_used": "✅ لقد استخدمت سؤالك المجاني",
        "free_question_used_msg": "لمواصلة تلقي تصحيحات غير محدودة، افتح الوصول الكامل مقابل 5 يورو فقط (دفعة واحدة).",
        "free_question_remaining": "يتبقى لك سؤال واحد مجاني.",
        "free_question_label": "اطرح سؤال الرياضيات:",
        "free_question_button": "احصل على تصحيحي المجاني",
        "free_question_cta": "🚀 افتح الوصول غير المحدود مقابل 5 يورو",
        "email_label": "📧 بريدك الإلكتروني",
        "email_placeholder": "example@email.com",
        "email_help": "نستخدم بريدك فقط للتحقق من أنك لم تستخدم سؤالك المجاني من قبل.",
        "email_invalid": "⚠️ يرجى إدخال بريد إلكتروني صالح.",
        "email_already_used": "❌ هذا البريد استخدم سؤاله المجاني بالفعل. افتح الوصول الكامل مقابل 5 يورو.",
        "email_step_title": "الخطوة 1: عرّف بنفسك",
        "question_step_title": "الخطوة 2: اطرح سؤالك",
        "email_continue_btn": "تابع إلى سؤالي المجاني ←",
        "email_verified": "✅ تم التحقق من البريد. يمكنك الآن طرح سؤالك المجاني.",
        "coach_question": "هل فهمت هذه الخطوة؟ هل ننتقل إلى التالية؟",
        "coach_yes": "نعم، لقد فهمت",
        "coach_no": "لا، اشرح بطريقة أخرى",
        "coach_finish": "لقد انتهيت، أرني الملخص",
        "coach_done": "🎉 أحسنت! لقد أكملت جميع الخطوات.",
        "coach_step": "الخطوة",
        "coach_restart": "🔄 ابدأ تمرينًا جديدًا",
        "coach_summary": "📋 ملخص تقدمك",
        "button_download_pdf": "📥 تحميل التصحيح بصيغة PDF",
        "spinner": "⏳ جارٍ إنشاء الخطوة...",
        "warning_empty": "⚠️ يرجى إدخال نص التمرين.",
        "ai_init_error": "خطأ في تهيئة الذكاء الاصطناعي: {error}",
        "verif_error": "خطأ في التحقق من الدفع.",
        "pdf_title": "تصحيحي المخصص",
        "pdf_enonce": "📌 النص المرسل:",
        "pdf_resolution": "📝 الحل خطوة بخطوة:",
        "preambule_title": "📖 تذكير بالدرس",
        "exemple_concret_title": "💡 مثال ملموس",
        "exemple_theorique_title": "🧮 مثال نظري",
        "retry_button": "🔄 إعادة المحاولة",
    },
}

@st.cache_data
def charger_traductions():
    chemin_script = os.path.dirname(os.path.abspath(__file__))
    chemin_fichier = os.path.join(chemin_script, "translations.json")
    try:
        with open(chemin_fichier, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return TRADUCTIONS_SECOURS

TRADUCTIONS = charger_traductions()

LANGUES = {
    "🇫🇷 Français": "fr",
    "🇬🇧 English": "en",
    "🇩🇪 Deutsch": "de",
    "🇪🇸 Español": "es",
    "🇮🇹 Italiano": "it",
    "🇸🇦 العربية": "ar"
}

# ============================================================
# DÉTECTION AUTOMATIQUE DE LA LANGUE
# ============================================================
def detecter_langue_navigateur():
    langues_supportees = {"fr", "en", "de", "es", "it", "ar"}
    try:
        accept_lang = st.context.headers.get("Accept-Language", "")
        for part in accept_lang.split(","):
            code = part.split(";")[0].strip().lower()[:2]
            if code in langues_supportees:
                return code
    except Exception:
        pass
    return "en"

if "langue" not in st.session_state:
    st.session_state.langue = detecter_langue_navigateur()

# ============================================================
# CONFIGURATION DE LA PAGE
# ============================================================
st.set_page_config(
    page_title=TRADUCTIONS[st.session_state.langue].get("page_title", "Math Coach"),
    page_icon="📐",
    layout="centered"
)

# ============================================================
# SÉLECTEUR DE LANGUE
# ============================================================
with st.sidebar:
    st.markdown("### 🌍 Language / Langue / Sprache / Idioma / Lingua / اللغة")
    choix = st.selectbox(
        "Choisissez votre langue :",
        options=list(LANGUES.keys()),
        index=list(LANGUES.values()).index(st.session_state.langue),
        label_visibility="collapsed"
    )
    st.session_state.langue = LANGUES[choix]

# ============================================================
# CSS ARABE
# ============================================================
def injecter_css(langue):
    if langue == "ar":
        st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap');
        html, body, [class*="css"], .stApp {
            direction: rtl;
            text-align: right;
            font-family: 'Cairo', sans-serif;
        }
        .stTextArea textarea, .stTextInput input {
            direction: rtl;
            text-align: right;
        }
        .stMarkdown, .stMarkdown p, .stMarkdown li,
        h1, h2, h3, h4, h5, h6 {
            direction: rtl;
            text-align: right;
        }
        [data-testid="stSidebar"] {
            direction: rtl;
            text-align: right;
        }
        .stButton > button, .stDownloadButton > button {
            direction: rtl;
        }
        .katex, .MathJax, .katex-display {
            direction: ltr !important;
        }
        </style>
        """, unsafe_allow_html=True)

injecter_css(st.session_state.langue)

# ============================================================
# TRADUCTION
# ============================================================
def t(cle, **kwargs):
    texte = TRADUCTIONS[st.session_state.langue].get(cle)
    if texte is None:
        texte = TRADUCTIONS_SECOURS.get(st.session_state.langue, {}).get(cle, cle)
    if kwargs:
        try:
            return texte.format(**kwargs)
        except (KeyError, IndexError):
            return texte
    return texte

# ============================================================
# COOKIE MANAGER
# ============================================================
if COOKIES_DISPONIBLES:
    cookie_manager = stx.CookieManager(key="cookie_manager_math")
    cookie_manager.get_all(key="init_cookies")
else:
    cookie_manager = None

# ============================================================
# GESTION DES EMAILS UTILISÉS
# ============================================================
CHEMIN_EMAILS = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "emails_utilises.json"
)

def charger_emails_utilises():
    if not os.path.exists(CHEMIN_EMAILS):
        return []
    try:
        with open(CHEMIN_EMAILS, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []

def sauvegarder_email(email):
    emails = charger_emails_utilises()
    if email not in emails:
        emails.append(email)
        try:
            with open(CHEMIN_EMAILS, "w", encoding="utf-8") as f:
                json.dump(emails, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

def email_deja_utilise(email):
    return email.lower().strip() in [e.lower().strip() for e in charger_emails_utilises()]

def email_valide(email):
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return re.match(pattern, email.strip()) is not None

# ============================================================
# SECRETS
# ============================================================
try:
    if "CLE_API" in st.secrets:
        cle_pour_ia = st.secrets["CLE_API"]
    else:
        cle_pour_ia = st.secrets["GEMINI_API_KEY"]
    client_ia = genai.Client(api_key=cle_pour_ia)
except Exception as e:
    st.error(t("ai_init_error", error=str(e)))
    st.stop()

try:
    stripe.api_key = st.secrets["STRIPE_SECRET_KEY"]
    ID_PRIX_UNIQUE = st.secrets["STRIPE_PRICE_ID"]
    URL_APP = st.secrets["MON_URL_STREAMLIT"]
except Exception as e:
    st.error(f"Erreur de configuration Stripe : {e}")
    st.stop()

# ============================================================
# VÉRIFICATION ANTI-FRAUDE (Stripe)
# ============================================================
query_params = st.query_params
est_abonne = False
email_eleve = ""
est_rembourse = False

if "session_id" in query_params:
    try:
        session = stripe.checkout.Session.retrieve(
            query_params["session_id"],
            expand=['payment_intent']
        )
        email_eleve = session.customer_details.email if session.customer_details else ""
        payment_intent = session.payment_intent
        if payment_intent and payment_intent.get("amount_refunded", 0) > 0:
            est_rembourse = True
        if session.payment_status == "paid" and not est_rembourse:
            est_abonne = True
    except Exception:
        st.error(t("verif_error"))

# ============================================================
# FONCTION PDF (CORRIGÉE — MULTILINGUE)
# ============================================================
def generer_pdf(texte_correction, enonce_exercice):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=letter,
        rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40,
        title=t("pdf_title")
    )
    styles = getSampleStyleSheet()

    langue = st.session_state.get("langue", "fr")
    est_arabe = (langue == "ar")

    police = "Helvetica"
    if est_arabe:
        chemin_police = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            
            "NotoNaskhArabic-Regular.ttf"
        )
        if os.path.exists(chemin_police):
            pdfmetrics.registerFont(TTFont("Arabic", chemin_police))
            police = "Arabic"

    alignement = TA_RIGHT if est_arabe else TA_JUSTIFY

    style_titre = ParagraphStyle('TitrePDF', parent=styles['Heading1'],
        fontName=police, fontSize=22, leading=26,
        textColor='#1E3A8A', alignment=TA_CENTER, spaceAfter=20)
    style_sous_titre = ParagraphStyle('SousTitrePDF', parent=styles['Heading2'],
        fontName=police, fontSize=14, leading=18,
        textColor='#10B981', spaceBefore=15, spaceAfter=10,
        alignment=alignement)
    style_corps = ParagraphStyle('CorpsPDF', parent=styles['BodyText'],
        fontName=police, fontSize=11, leading=16,
        textColor='#374151', alignment=alignement, spaceAfter=10)
    style_enonce = ParagraphStyle('EnoncePDF', parent=styles['Italic'],
        fontName=police, fontSize=10, leading=14,
        textColor='#6B7280', spaceAfter=15, alignment=alignement)
    style_footer = ParagraphStyle('FooterPDF', parent=styles['Normal'],
        fontName=police, fontSize=8, leading=10,
        textColor='#9CA3AF', alignment=TA_CENTER, spaceBefore=30)

    # --------------------------------------------------------
    # NETTOYAGE DU TEXTE POUR REPORTLAB
    # --------------------------------------------------------
    def nettoyer_pour_pdf(texte):
        if not texte:
            return ""

        # ============================================================
        # ÉTAPE 0 : SUPPRESSION DU LATEX / KATEX
      
       
        # ============================================================
        # ÉTAPE 0 : NORMALISATION DU TEXTE
        # ============================================================
        texte = texte.replace('\r\n', '\n').replace('\r', '\n')
        texte = texte.replace('\\n', '\n')

        # Supprimer les délimiteurs LaTeX sans supprimer les formules
        texte = re.sub(r'\$\$(.*?)\$\$', r'\1', texte, flags=re.DOTALL)
        texte = re.sub(r'\$(.*?)\$', r'\1', texte, flags=re.DOTALL)
        texte = re.sub(r'\\\[(.*?)\\\]', r'\1', texte, flags=re.DOTALL)
        texte = re.sub(r'\\\((.*?)\\\)', r'\1', texte, flags=re.DOTALL)

      
      
        # ============================================================
        # ÉTAPE 1 : NETTOYAGE DES COMMANDES LATEX INUTILES
        # ============================================================

        # Supprimer \left et \right sans supprimer les expressions
        texte = texte.replace(r'\left', '')
        texte = texte.replace(r'\right', '')

        # Corriger les symboles de comparaison
        texte = texte.replace(r'\leqslant', '≤')
        texte = texte.replace(r'\geqslant', '≥')
        texte = texte.replace(r'\leq', '≤')
        texte = texte.replace(r'\geq', '≥')

        # ============================================================
        # ÉTAPE 2 : CONVERSION DES SYMBOLES MATHÉMATIQUES
        # ============================================================

        remplacements = {
            r'\mathbb{R}': 'ℝ',
            r'\mathbb{N}': 'ℕ',
            r'\mathbb{Z}': 'ℤ',
            r'\mathbb{Q}': 'ℚ',
            r'\infty': '∞',
            r'\times': '×',
            r'\cdot': '·',
            r'\neq': '≠',
            r'\pi': 'π',
            r'\alpha': 'α',
            r'\beta': 'β',
            r'\Delta': 'Δ',
            r'\pm': '±',
            r'\forall': '∀',
            r'\notin': '∉',
            r'\in': '∈',
        }

        for ancien, nouveau in sorted(
           remplacements.items(),
           key=lambda element: len(element[0]),
           reverse=True
       ):
          texte = texte.replace(ancien, nouveau)

     
     

        # Racines carrées simples
        texte = re.sub(
            r'\\sqrt\{([^{}]+)\}',
            r'√(\1)',
            texte
        )

          # ============================================================
        # PUISSANCES ET EXPOSANTS
        # ============================================================

        exposants_pdf = []

        def memoriser_exposant(match):
            contenu = match.group(1).strip()
            numero = len(exposants_pdf)
            exposants_pdf.append(contenu)
            return f"@@EXPOSANT_{numero}@@"

        # Récupérer les anciennes balises HTML <super>
        texte = re.sub(
            r"<super>(.*?)</super>",
            memoriser_exposant,
            texte,
            flags=re.IGNORECASE | re.DOTALL
        )

        # Convertir les puissances LaTeX avec accolades
        texte = re.sub(
            r"\^\{([^{}]+)\}",
            memoriser_exposant,
            texte
        )

        # Convertir les puissances sans accolades
        texte = re.sub(
            r"\^([+-]?(?:\d+(?:,\d+)?[a-zA-Z]*|[a-zA-Z][a-zA-Z0-9]*))",
            memoriser_exposant,
            texte
        )
       # Convertir les puissances sans accolades :
       # e^x, e^2x, e^-x, x^2
        texte = re.sub(
           r"\^([+-]?(?:\d+(?:,\d+)?[a-zA-Z]*|[a-zA-Z][a-zA-Z0-9]*))",
           memoriser_exposant, 
           texte
)
  
        # ============================================================
        # ÉTAPE 3 : CORRECTION DES CARACTÈRES PARASITES
        # ============================================================
        texte = re.sub(r'^-n\s+', '', texte, flags=re.MULTILINE)
        texte = re.sub(r'(^|\n)\s*n\s+', r'\1', texte)
        texte = re.sub(r'(\w)-n\s+', r'\1 ', texte)
        texte = re.sub(r'(\d)n\b', r'\1', texte)
        texte = re.sub(r'(\w)n([A-ZÉÈÀÊÎÔÛ])', r'\1 \2', texte)

        # ============================================================
        # ÉTAPE 4 : NETTOYAGE DES FORMULES RÉPÉTÉES
        # ============================================================
        texte = re.sub(
            r'(f\(x\)\s*=\s*x²\s*\+\s*1)\s+\1',
            r'\1',
            texte
        )

        # ============================================================
        # ÉTAPE 5 : ÉCHAPPEMENT XML POUR REPORTLAB
        # ============================================================
        texte = texte.replace('&', '&amp;')
        texte = texte.replace('<', '&lt;').replace('>', '&gt;')
        # Restaurer les exposants sous forme de balises ReportLab
        for numero, contenu in enumerate(exposants_pdf):

          contenu = contenu.replace("&", "&amp;")
          contenu = contenu.replace("<", "&lt;")
          contenu = contenu.replace(">", "&gt;")

          texte = texte.replace(
              f"@@EXPOSANT_{numero}@@",
              f"<super>{contenu}</super>"
    )
         

        # ============================================================
        # ÉTAPE 6 : MARKDOWN → HTML REPORTLAB
        # ============================================================
        texte = re.sub(
            r'^###\s+(.*)$',
            r'<b>\1</b>',
            texte,
            flags=re.MULTILINE
        )

        texte = re.sub(
            r'^##\s+(.*)$',
            r'<b><font size="13">\1</font></b>',
            texte,
            flags=re.MULTILINE
        )

        texte = re.sub(
            r'^#\s+(.*)$',
            r'<b><font size="15">\1</font></b>',
            texte,
            flags=re.MULTILINE
        )

        # Listes Markdown
        texte = re.sub(
            r'^\s*[-*]\s+(.*)$',
            r'• \1',
            texte,
            flags=re.MULTILINE
        )

        # Gras et italique
        texte = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', texte)
        texte = re.sub(r'\*(.+?)\*', r'<i>\1</i>', texte)

        # Séparateurs
        texte = re.sub(
            r'^\s*---\s*$',
            '<br/>',
            texte,
            flags=re.MULTILINE
        )

        # ============================================================
        # ÉTAPE 7 : SAUTS DE LIGNE FINAUX
        # ============================================================
        texte = re.sub(r'\n{2,}', '<br/><br/>', texte)
        texte = texte.replace('\n', '<br/>')
        texte = re.sub(r'(<br/>){3,}', '<br/><br/>', texte)

        return texte
 

    # --------------------------------------------------------
    # CONSTRUCTION DU PDF
    # --------------------------------------------------------
    histoire = []
    histoire.append(Paragraph(t("pdf_title"), style_titre))
    histoire.append(Spacer(1, 10))

    histoire.append(Paragraph(t("pdf_enonce"), style_sous_titre))
    enonce_propre = nettoyer_pour_pdf(enonce_exercice)
    histoire.append(Paragraph(enonce_propre, style_enonce))
    histoire.append(Spacer(1, 10))

    histoire.append(Paragraph(t("pdf_resolution"), style_sous_titre))
    corps_propre = nettoyer_pour_pdf(texte_correction)

    blocs = corps_propre.split('<br/><br/>')
    for bloc in blocs:
        bloc = bloc.strip()
        if not bloc:
            continue
        try:
            histoire.append(Paragraph(bloc, style_corps))
        except Exception:
            bloc_secours = re.sub(r'<[^>]+>', '', bloc)
            histoire.append(Paragraph(bloc_secours, style_corps))

    histoire.append(Spacer(1, 20))
    histoire.append(Paragraph(
        "This document is for informational purposes only. Responses may include mistakes.",
        style_footer
    ))

    doc.build(histoire)
    buffer.seek(0)
    return buffer

# ============================================================
# MODÈLES DISPONIBLES (fallback)
# ============================================================

MODELES_DISPONIBLES = [
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
]

def _appeler_gemini(instructions, contenu="Génère l'étape demandée."):
    derniere_erreur = None

    for modele in MODELES_DISPONIBLES:
        for tentative in range(3):
            try:
                reponse = client_ia.models.generate_content(
                    model=modele,
                    contents=contenu,
                    config=types.GenerateContentConfig(
                        system_instruction=instructions
                    )
                )
                return reponse.text

            except Exception as e:
                derniere_erreur = e
                msg = str(e)

                if "404" in msg or "NOT_FOUND" in msg:
                    break

                if "503" in msg or "UNAVAILABLE" in msg or "429" in msg:
                    attente = 3 * (tentative + 1)
                    time.sleep(attente + random.uniform(0, 2))
                    continue

                raise

    raise derniere_erreur


def extraire_enonce_fichier(fichiers_image=None, fichier_pdf=None):
    instructions = """
Tu es un assistant spécialisé en lecture de sujets de mathématiques.

Lis attentivement les images ou le PDF transmis.
Transcris fidèlement l'énoncé complet.
Conserve les numéros, les questions, les données,
les formules, les fractions et les symboles.

Ne résous pas l'exercice.
N'invente aucune donnée.
Si une partie est illisible, signale-le clairement.

Réponds uniquement avec l'énoncé retranscrit.
"""

    contenu = [
        "Lis ce document et retranscris fidèlement son énoncé."
    ]

    if fichiers_image:
        for fichier in fichiers_image:
            contenu.append(
                types.Part.from_bytes(
                    data=fichier.getvalue(),
                    mime_type=fichier.type
                )
            )

    if fichier_pdf:
        contenu.append(
            types.Part.from_bytes(
                data=fichier_pdf.getvalue(),
                mime_type="application/pdf"
            )
        )

    return _appeler_gemini(
        instructions,
        contenu=contenu
    )



# ============================================================
# GÉNÉRATION D'UNE ÉTAPE (MULTILINGUE)
# ============================================================
def generer_etape(exercice, etape_numero, historique_explications=None, mode="standard"):
    noms_langues = {
        "fr": "français", "en": "anglais", "de": "allemand",
        "es": "espagnol", "it": "italien", "ar": "arabe",
    }
    nom_langue = noms_langues.get(st.session_state.langue, "anglais")

    # Titres traduits
    titres = {
        "fr": {"rappel": "Rappel théorique", "concret": "Exemple concret",
               "theorique": "Exemple théorique", "application": "Application à l'exercice"},
        "en": {"rappel": "Theoretical reminder", "concret": "Concrete example",
               "theorique": "Theoretical example", "application": "Application to the exercise"},
        "de": {"rappel": "Theoretische Erinnerung", "concret": "Konkretes Beispiel",
               "theorique": "Theoretisches Beispiel", "application": "Anwendung auf die Übung"},
        "es": {"rappel": "Recordatorio teórico", "concret": "Ejemplo concreto",
               "theorique": "Ejemplo teórico", "application": "Aplicación al ejercicio"},
        "it": {"rappel": "Promemoria teorico", "concret": "Esempio concreto",
               "theorique": "Esempio teorico", "application": "Applicazione all'esercizio"},
        "ar": {"rappel": "تذكير نظري", "concret": "مثال ملموس",
               "theorique": "مثال نظري", "application": "تطبيق على التمرين"},
    }
    titres_langue = titres.get(st.session_state.langue, titres["en"])

    historique_txt = ""
    if historique_explications:
        historique_txt = "\n".join(
            f"Étape {i+1} déjà validée : {exp}"
            for i, exp in enumerate(historique_explications)
        )

    if mode == "standard":
        instructions = (
            f"You are a private math coach. Answer ONLY in {nom_langue}.\n"
            f"The student is working on this exercise:\n{exercice}\n\n"
            f"{historique_txt}\n\n"
            f"STRICT RULES:\n"
            f"1. Explain ONLY step {etape_numero} (not the following ones, not the final answer).\n"
            f"2. Use simple words adapted to a high school student.\n"
            f"3. MANDATORY STRUCTURE of your answer (in this order):\n"
            f"   📖 **{titres_langue['rappel']}** : the rule/definition/formula used\n"
            f"   💡 **{titres_langue['concret']}** : a daily life situation (money, distances, pizza...)\n"
            f"   🧮 **{titres_langue['theorique']}** : a small fully solved example with DIFFERENT numbers\n"
            f"   🎯 **{titres_langue['application']}** : what we concretely do here\n"
            f"4. NEVER give the complete solution or the final result of the student's exercise.\n"
            f"5. End with an encouraging tone.\n"
            f"6. Maximum 15 lines.\n"
            f"7. IMPORTANT: Write the titles EXACTLY as given above, in {nom_langue}, NOT in French.\n"
        )
    else:
        instructions = (
            f"You are a private math coach. Answer ONLY in {nom_langue}.\n"
            f"The student is working on: {exercice}\n"
            f"{historique_txt}\n\n"
            f"The student did NOT UNDERSTAND step {etape_numero}. You must REFORMULATE it:\n"
            f"- Use EVEN SIMPLER words.\n"
            f"- OR propose ANOTHER METHOD (diagram, decomposition, analogy).\n"
            f"- OR give a CONCRETE example from daily life.\n"
            f"- Keep the structure: 📖 {titres_langue['rappel']} / 💡 {titres_langue['concret']} "
            f"/ 🧮 {titres_langue['theorique']} / 🎯 {titres_langue['application']}\n"
            f"- Still do NOT give the final answer.\n"
            f"- Maximum 15 lines.\n"
            f"- IMPORTANT: Write the titles in {nom_langue}, NOT in French.\n"
        )

    return _appeler_gemini(instructions, contenu="Génère l'étape demandée.")

# ============================================================
# PRÉAMBULE THÉORIQUE (MULTILINGUE)
# ============================================================
def generer_preambule_theorique(exercice):
    noms_langues = {
        "fr": "français", "en": "anglais", "de": "allemand",
        "es": "espagnol", "it": "italien", "ar": "arabe",
    }
    nom_langue = noms_langues.get(st.session_state.langue, "français")

    # Titres traduits
    titres = {
        "fr": {"rappel": "Rappel de cours", "concret": "Exemple concret",
               "theorique": "Exemple théorique"},
        "en": {"rappel": "Course reminder", "concret": "Concrete example",
               "theorique": "Theoretical example"},
        "de": {"rappel": "Kurserinnerung", "concret": "Konkretes Beispiel",
               "theorique": "Theoretisches Beispiel"},
        "es": {"rappel": "Recordatorio del curso", "concret": "Ejemplo concreto",
               "theorique": "Ejemplo teórico"},
        "it": {"rappel": "Promemoria del corso", "concret": "Esempio concreto",
               "theorique": "Esempio teorico"},
        "ar": {"rappel": "تذكير بالدرس", "concret": "مثال ملموس",
               "theorique": "مثال نظري"},
    }
    titres_langue = titres.get(st.session_state.langue, titres["en"])

    instructions = (
        f"You are a math coach. Answer ONLY in {nom_langue}.\n"
        f"The student submitted: {exercice}\n\n"
        f"Generate a STRUCTURED PREAMBLE (max 25 lines):\n\n"
        f"## 📖 {titres_langue['rappel']}\n"
        f"- Necessary definition(s) and formula(s)\n"
        f"- Important properties to know\n\n"
        f"## 💡 {titres_langue['concret']}\n"
        f"- A daily life situation illustrating the concept\n"
        f"- Simple and explicit numbers\n\n"
        f"## 🧮 {titres_langue['theorique']}\n"
        f"- A small numerical example DIFFERENT from the student's exercise\n"
        f"- Fully solved step by step\n\n"
        f"Be clear, pedagogical, structured with Markdown titles.\n"
        f"IMPORTANT: Write the titles in {nom_langue}, NOT in French.\n"
        f"IMPORTANT: Always put a line break after each title."
    )

    try:
        return _appeler_gemini(instructions, contenu="Génère le préambule théorique.")
    except Exception as e:
        return f"_(Préambule indisponible : {e})_"

# ============================================================
# GESTION DE L'ÉTAT PÉDAGOGIQUE
# ============================================================
def initialiser_session_pedago(exercice):
    st.session_state.etape_actuelle = 1
    st.session_state.historique_explications = []
    st.session_state.explication_en_cours = None
    st.session_state.dernier_enonce = exercice
    st.session_state.correction_terminee = False
    st.session_state.mode_explication = "standard"
    st.session_state.preambule_theorique = None
    st.session_state.video_query = exercice[:80]
def reinitialiser_session_pedago():
    for k in ["etape_actuelle", "historique_explications",
              "explication_en_cours", "correction_terminee",
              "mode_explication", "derniere_correction",
              "preambule_theorique"]:
        st.session_state.pop(k, None)

# ============================================================
# AFFICHAGE DU COACH INTERACTIF
# ============================================================
def afficher_video(exercice, etape=None):
    """Affiche un bouton qui ouvre YouTube sur le bon concept."""
    with st.expander("📺 Voir une vidéo explicative", expanded=False):
        # Utilise la requête préparée par l'IA, sinon le début de l'exercice
        query = st.session_state.get("video_query") or exercice[:80]
        if not query:
            st.info("Pas de vidéo disponible.")
            return
        
        lien = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(query)
        st.markdown(f"### [{query}]({lien})")
        st.caption("Clique sur le lien pour voir les vidéos YouTube.")

def afficher_coach_interactif(exercice):
    if "video_query" not in st.session_state:
        st.session_state.video_query = exercice[:80]

    if st.session_state.etape_actuelle > 15:
        st.session_state.correction_terminee = True
        st.rerun()

    if st.session_state.explication_en_cours is None:
        with st.spinner(t("spinner")):
            try:
                explication = generer_etape(
                    exercice,
                    st.session_state.etape_actuelle,
                    st.session_state.historique_explications,
                    mode=st.session_state.mode_explication
                )
                st.session_state.explication_en_cours = explication
            except Exception as api_error:
                afficher_erreur_ia(api_error)
                if st.button("🔄 " + t("retry_button"),
                             key=f"retry_{st.session_state.etape_actuelle}"):
                    st.session_state.explication_en_cours = None
                    st.rerun()
                return

    st.progress(
        min(st.session_state.etape_actuelle / 10, 1.0),
        text=f"{t('coach_step')} {st.session_state.etape_actuelle}"
    )

    st.markdown(f"### 📘 {t('coach_step')} {st.session_state.etape_actuelle}")
    st.markdown(st.session_state.explication_en_cours)

    afficher_video(st.session_state.dernier_enonce)

    st.write("---")

    st.markdown(f"**{t('coach_question')}**")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("✅ " + t("coach_yes"), use_container_width=True,
                     type="primary", key=f"yes_{st.session_state.etape_actuelle}"):
            st.session_state.historique_explications.append(
                st.session_state.explication_en_cours
            )
            st.session_state.etape_actuelle += 1
            st.session_state.explication_en_cours = None
            st.session_state.mode_explication = "standard"
            st.rerun()

    with col2:
        if st.button("🔄 " + t("coach_no"), use_container_width=True,
                     key=f"no_{st.session_state.etape_actuelle}"):
            st.session_state.mode_explication = "alternative"
            st.session_state.explication_en_cours = None
            st.rerun()

        if st.session_state.etape_actuelle >= 3:
           if st.button("🎉 " + t("coach_finish"), use_container_width=True,
                     key=f"finish_{st.session_state.etape_actuelle}"):
            st.session_state.correction_terminee = True
            st.rerun() 
def afficher_exercices_entrainement():

    # Initialisation indépendante
    if "entrainement_ouvert" not in st.session_state:
        st.session_state.entrainement_ouvert = False

    if "entrainement_exercices" not in st.session_state:
        st.session_state.entrainement_exercices = ""

    if "entrainement_correction" not in st.session_state:
        st.session_state.entrainement_correction = ""
        st.session_state.entrainement_correction_exercice = ""

    if "entrainement_indices" not in st.session_state:
        st.session_state.entrainement_indices = {}
        st.session_state.entrainement_correction_exercice = ""

    # Bouton principal
    if st.button(
        "✏️ Exercices d'entraînement",
        use_container_width=True,
        key="btn_exercices_entrainement"
    ):
        st.session_state.entrainement_ouvert = (
            not st.session_state.entrainement_ouvert
        )
        st.rerun()

    if not st.session_state.entrainement_ouvert:
        return

    st.markdown("---")
    st.markdown("### 📚 Entraînez-vous en mathématiques")

    with st.form("form_entrainement_math"):

        niveau = st.selectbox(
            "Votre niveau :",
            [
                "6ème", "5ème", "4ème", "3ème",
                "Seconde", "Première", "Terminale"
            ],
            key="entrainement_niveau"
        )

        chapitre = st.text_input(
            "Chapitre à travailler :",
            placeholder="Exemple : Fonction affine",
            key="entrainement_chapitre"
        )

        difficulte = st.selectbox(
            "Difficulté :",
            ["Facile", "Moyen", "Difficile"],
            key="entrainement_difficulte"
        )

        generer = st.form_submit_button(
            "🚀 Générer mes exercices",
            use_container_width=True
        )

    # GÉNÉRATION DES EXERCICES
    if generer:

        if not chapitre.strip():
            st.warning("Veuillez indiquer un chapitre.")

        else:
            try:
                with st.spinner("Création des exercices..."):

                    prompt = f"""
Tu es un professeur de mathématiques expérimenté.

NIVEAU : {niveau}
CHAPITRE : {chapitre}
DIFFICULTÉ : {difficulte}

MISSION :

Crée exactement 3 exercices progressifs
adaptés au niveau scolaire demandé.

Pour chaque exercice :

1. Présente un énoncé complet et précis.
2. Explique ce que l'élève doit chercher.
3. Décompose la méthode de résolution
   en étapes pédagogiques.
4. Explique quelle propriété ou formule
   peut être utilisée.
5. Pose des questions pour guider la réflexion.
6. Laisse l'élève effectuer lui-même les calculs.

INTERDICTION ABSOLUE :

- Ne donne aucune réponse finale.
- Ne réalise aucun calcul à la place de l'élève.
- Ne révèle aucun résultat numérique recherché.
- Ne donne aucune solution complète.
- Ne transforme pas les indications en corrigé.

L'élève doit comprendre COMMENT résoudre
chaque exercice sans connaître les réponses.

NOTATION :
Utilise exclusivement $...$ pour les formules
mathématiques.

Réponds en français.
OBLIGATION POUR LES DIAGRAMMES ET GRAPHIQUES :

Si un exercice demande de lire, observer ou interpréter
un diagramme ou un graphique, tu dois obligatoirement
produire un bloc GRAPHIQUE_JSON contenant toutes les données.

Ne remplace jamais un graphique par une description textuelle.

Le bloc GRAPHIQUE_JSON doit être placé immédiatement
après l'énoncé de l'exercice concerné.

Les données du graphique doivent correspondre exactement
aux valeurs données dans l'énoncé.

"""

                    exercices = _appeler_gemini(
                        prompt,
                        contenu="Génère les trois exercices d'entraînement."
                    )

                    if exercices and exercices.strip():

                        st.session_state.entrainement_exercices = exercices
                        st.session_state.entrainement_correction = ""
                        st.session_state.entrainement_indices = {}

                    else:
                        st.error("La génération des exercices a échoué.")

            except Exception as e:
                st.error(f"Erreur : {e}")

    # AFFICHAGE DES EXERCICES
    if st.session_state.entrainement_exercices:

        st.markdown("---")
        st.markdown("### ✏️ Vos exercices")

        st.markdown(
            st.session_state.entrainement_exercices
        )   




        # ==========================================
        # CHOIX DE L'EXERCICE
        # ==========================================

        exercice_choisi = st.selectbox(
            "Choisissez l'exercice qui vous bloque :",
            ["Exercice 1", "Exercice 2", "Exercice 3"],
            key="entrainement_exercice_choisi"
        )

        col_indice, col_correction = st.columns(2)

        # ==========================================
        # BOUTON INDICE
        # ==========================================

        with col_indice:

            if st.button(
                "💡 Besoin d'un indice ?",
                use_container_width=True,
                key="btn_indice_entrainement"
            ):

                with st.spinner("Préparation de votre indice..."):

                    prompt_indice = f"""
Tu es un professeur de mathématiques.

L'élève travaille sur des exercices de mathématiques.

NIVEAU : {st.session_state.entrainement_niveau}
CHAPITRE : {st.session_state.entrainement_chapitre}

EXERCICES :
{st.session_state.entrainement_exercices}

EXERCICE CHOISI : {exercice_choisi}

MISSION :
Donne UN SEUL indice progressif pour aider l'élève.

RÈGLES :
- Ne donne pas la réponse.
- Ne réalise pas les calculs à sa place.
- Ne dévoile pas la solution.
- Pose une question qui l'aide à réfléchir.
- Utilise un langage adapté à son niveau.
- Ne donne pas plusieurs indices simultanément.

Réponds en français.
Utilise $...$ pour les formules.
"""

                    try:
                        indice = _appeler_gemini(
                            prompt_indice,
                            contenu="Donne un indice pédagogique pour cet exercice."
                        )

                        if indice and indice.strip():

                            st.session_state.entrainement_indices[
                                exercice_choisi
                            ] = indice

                        else:
                            st.error("Impossible de générer l'indice.")

                    except Exception as e:
                        st.error(f"Erreur : {e}")

        # AFFICHAGE DE L'INDICE

        indice_actuel = st.session_state.entrainement_indices.get(
            exercice_choisi
        )

        if indice_actuel:
            st.info("💡 Votre indice")
            st.markdown(indice_actuel)

        # ==========================================
        # BOUTON CORRECTION
        # ==========================================

        with col_correction:

            if st.button(
                "✅ Afficher la correction",
                use_container_width=True,
                key="btn_correction_entrainement"
            ):

                with st.spinner("Préparation de la correction..."):

                    prompt_correction = f"""
Tu es un professeur expérimenté de mathématiques.

NIVEAU : {st.session_state.entrainement_niveau}
CHAPITRE : {st.session_state.entrainement_chapitre}

EXERCICES :
{st.session_state.entrainement_exercices}

EXERCICE À CORRIGER : {exercice_choisi}

MISSION :
Rédige la correction complète de cet exercice uniquement.

Présente :
1. Le rappel de cours nécessaire.
2. La résolution détaillée étape par étape.
3. Les calculs justifiés.
4. La réponse finale clairement encadrée.
5. Une vérification du résultat.

Adapte la correction au niveau de l'élève.

Réponds en français.
Utilise $...$ pour les formules.
"""

                    try:
                        correction = _appeler_gemini(
                            prompt_correction,
                            contenu="Rédige la correction complète de l'exercice choisi."
                        )

                        if correction and correction.strip():

                            st.session_state.entrainement_correction = correction

                            st.session_state.entrainement_correction_exercice = (
                                exercice_choisi
                            )

                        else:
                            st.error("Impossible de générer la correction.")

                    except Exception as e:
                        st.error(f"Erreur : {e}")

        # AFFICHAGE DE LA CORRECTION

        if (
            st.session_state.entrainement_correction
            and st.session_state.get(
                "entrainement_correction_exercice"
            ) == exercice_choisi
        ):

            st.success("✅ Correction de " + exercice_choisi)

            st.markdown(
                st.session_state.entrainement_correction
            )


  
       





# ============================================================
# AFFICHAGE RÉCAPITULATIF FINAL + PDF
# ============================================================


def afficher_recapitulatif_final(nom_fichier="correction_coach_math.pdf"):
    st.success(t("coach_done"))

    exercice = st.session_state.get("dernier_enonce", "") 

    historique = "\n\n".join(
        st.session_state.get("historique_explications", [])
    )

    noms_langues = {
        "fr": "français",
        "en": "anglais",
        "de": "allemand",
        "es": "espagnol",
        "it": "italien",
        "ar": "arabe"
    }

    nom_langue = noms_langues.get(
        st.session_state.langue, "français"
    )

    instructions = f"""
Tu es un professeur expérimenté de mathématiques,
spécialisé dans l'enseignement et la pédagogie.

Tu dois rédiger une correction mathématique complète,
rigoureuse, claire et adaptée au niveau de l'élève.

Réponds uniquement en {nom_langue}.

RÈGLE ABSOLUE : RESPECT DE L'ÉNONCÉ
- Traite exactement l'exercice fourni par l'élève.
- Ne modifie jamais la question.
- N'invente aucune question supplémentaire.
- Ne choisis jamais de valeurs numériques qui ne sont
  pas demandées dans l'énoncé.
- Ne transforme pas une question en un autre exercice.
- Si l'énoncé est incomplet ou ambigu, signale-le.
- Ne prétends jamais avoir résolu une question absente.

LA CORRECTION DOIT CONTENIR 4 PARTIES :

1. RAPPEL DE COURS
Présente uniquement les définitions, propriétés et
formules nécessaires à l'exercice.

2. RÉSOLUTION DÉTAILLÉE
Résous toutes les questions dans l'ordre exact
de l'énoncé.
Détaille les calculs et les raisonnements.

3. RÉPONSE FINALE
Présente clairement les résultats de chaque question.
Ajoute les unités lorsqu'elles sont nécessaires.

4. VÉRIFICATION DU RÉSULTAT
Vérifie réellement les calculs effectués.

PRÉSENTATION MATHÉMATIQUE :
- Utilise une notation mathématique rigoureuse.
- Utilise les puissances correctement : x^2, x^3.
- Utilise les fractions sous la forme \\frac{{a}}{{b}}.
- Utilise les ensembles correctement : \\mathbb{{R}},
  \\mathbb{{N}}, \\mathbb{{Z}}.
- Sépare clairement les différentes étapes.
- Évite les formules répétées inutilement.
- Ne répète pas les titres.
- N'ajoute aucun texte hors de la correction.

CONTRÔLE FINAL :
Vérifie les calculs et la cohérence de la rédaction.
"""

    contenu = f"""
ÉNONCÉ DE L'EXERCICE :

{exercice}

EXPLICATIONS DES ÉTAPES DÉJÀ EFFECTUÉES :

{historique}

Rédige maintenant la correction complète demandée.
"""

    with st.spinner("📝 Préparation de la correction complète..."):
        try:
            recapitulatif_complet = _appeler_gemini(
                instructions,
                contenu=contenu
            )

            st.session_state["derniere_correction"] = recapitulatif_complet

        except Exception as e:
            afficher_erreur_ia(e)
            return

    st.write("---")
    st.markdown(f"#### {t('coach_summary')}")
    st.markdown(recapitulatif_complet)

    pdf_buffer = generer_pdf(recapitulatif_complet, exercice)

    st.download_button(
        label=t("button_download_pdf"),
        data=pdf_buffer,
        file_name=nom_fichier,
        mime="application/pdf",
        use_container_width=True
    )

    if st.button(t("coach_restart"), use_container_width=True, key="restart_btn"):
        reinitialiser_session_pedago()
        st.rerun()

# ============================================================
# GESTION D'ERREUR IA LISIBLE
# ============================================================
def afficher_erreur_ia(api_error):
    message = str(api_error)
    if "401" in message or "UNAUTHENTICATED" in message or "API_KEY_INVALID" in message:
        st.error("🔑 Problème d'authentification avec l'API. Vérifiez votre clé API dans les secrets Streamlit.")
    elif "404" in message or "NOT_FOUND" in message:
        st.error("🤖 Le modèle demandé n'est pas disponible avec votre clé API. Vérifiez la région ou le nom du modèle.")
    elif "503" in message or "UNAVAILABLE" in message:
        st.error("⏳ Le service est momentanément surchargé. Merci de réessayer dans quelques instants.")
    elif "429" in message or "RESOURCE_EXHAUSTED" in message:
        st.error("⏳ Trop de requêtes envoyées. Merci de patienter une minute avant de réessayer.")
    else:
        st.error(f"Erreur lors de la génération : {api_error}")
# ============================================================
# GÉNÉRATEUR DE SUJETS D'ÉVALUATION ET DE CONCOURS
# ============================================================






def generer_pdf_sujet(texte_sujet):
    from xml.sax.saxutils import escape


    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib.styles import (
        getSampleStyleSheet,
        ParagraphStyle
    )
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        HRFlowable,
        KeepTogether,
        Flowable,
        Table,
        TableStyle
    )
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
        # CONVERSION DES FORMULES MATHEMATIQUES POUR LE PDF

    import re
    import matplotlib.pyplot as plt
    import tempfile
    from PIL import Image

    def convertir_latex_pdf(texte):

        texte = texte.replace(r"\sqrt{", "√(")
        texte = texte.replace(r"\times", "×")
        texte = texte.replace(r"\cdot", "·")
        texte = texte.replace(r"\infty", "∞")
        texte = texte.replace(r"\neq", "≠")
        texte = texte.replace(r"\leqslant", "≤")
        texte = texte.replace(r"\leq", "≤")
        texte = texte.replace(r"\le", "≤")
        texte = texte.replace(r"\geq", "≥")
        texte = texte.replace(r"\ge", "≥")
        texte = texte.replace(r"\pi", "π")
        texte = texte.replace(r"\ln", "ln")
        texte = texte.replace(r"\log", "log")
        texte = texte.replace(r"\to", "→")
        texte = texte.replace(r"\rightarrow", "→")
        texte = texte.replace(r"\mathbb{R}", "ℝ")
        texte = texte.replace(r"\mathbb{N}", "ℕ")
        texte = texte.replace(r"\mathbb{Z}", "ℤ")
        texte = texte.replace(r"\mathbb{Q}", "ℚ")

        texte = texte.replace("otin", "∉")
        texte = texte.replace("{0{,}5}", "0,5")
        texte = texte.replace("{1{,}5}", "1,5")

        # AFFICHAGE DES LIMITES AVEC INDICE
        texte = re.sub(
            r"\\lim_\{([^{}]+)\}",
            r"lim<sub>\1</sub>",
            texte
        )

        texte = re.sub(
            r"\\lim\b",
            "lim",
            texte
        )
        texte = re.sub(r"\\left|\\right", "", texte)
        # AFFICHAGE DES PUISSANCES EN EXPOSANT
        texte = re.sub(
            r"\^\{([^{}]+)\}",
            r"<super>\1</super>",
            texte
        )

        texte = re.sub(
            r"\^([0-9]+)",
            r"<super>\1</super>",
            texte
        )

        return texte


    def preparer_fractions_pdf(texte):

        images = {}

        def creer_fraction(match):

            numerateur = match.group(1)
            denominateur = match.group(2)

            fig, ax = plt.subplots(figsize=(0.35, 0.45), dpi=150)
            ax.axis("off")

            ax.text(
                0.5, 0.5,
                rf"$\frac{{{numerateur}}}{{{denominateur}}}$",
                ha="center",
                va="center",
                fontsize=14
            )

            fichier = tempfile.NamedTemporaryFile(
                suffix=".png",
                delete=False
            )
            chemin = fichier.name
            fichier.close()

            fig.savefig(
                chemin,
                transparent=True,
                bbox_inches="tight",
                pad_inches=0.02,
                dpi=150
            )

            plt.close(fig)

            with Image.open(chemin) as image:
                largeur = image.width * 72 / 150
                hauteur = image.height * 72 / 150

            identifiant = f"FRACTIONPDF{len(images)}TOKEN"

            images[identifiant] = (
                f'<img src="{chemin}" '
                f'width="{largeur:.1f}" '
                f'height="{hauteur:.1f}" '
                f'valign="middle"/>'
            )

            return identifiant

        texte = re.sub(
            r'\\(?:d)?frac\{([^{}]+)\}\{([^{}]+)\}',
            creer_fraction,
            texte
        )

        texte = re.sub(
            r'\(([^()]*(?:\([^()]*\)[^()]*)*)\)/'
            r'\(([^()]*(?:\([^()]*\)[^()]*)*)\)',
            creer_fraction,
            texte
        )
        # -----------------------------------------
        # CONVERSION DES EXPOSANTS POUR REPORTLAB
        # -----------------------------------------

        texte = re.sub(
            r'<super>(.*?)</super>',
            r'<super>\1</super>',
            texte
        )

        return texte, images 

  
 
    # ------------------------------------------------
    # DESSIN DES FIGURES GÉOMÉTRIQUES
    # ------------------------------------------------

    class FigureGeometrique(Flowable):

        def __init__(self, donnees):
            super().__init__()
            self.donnees = donnees
            self.width = 420
            self.height = 190

        def draw(self):

            c = self.canv
            donnees = self.donnees

            points = donnees.get("points", {})

            if not points:
                return

            # Mise à l'échelle des coordonnées
            xs = [p[0] for p in points.values()]
            ys = [p[1] for p in points.values()]

            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)

            largeur = max(max_x - min_x, 1)
            hauteur = max(max_y - min_y, 1)

          
            echelle = min(
                350 / largeur,
                145 / hauteur
            )
            def position(nom):
                x, y = points[nom]

                if donnees.get("type") == "points_alignes":
                    y = min_y

                return (
                    45 + (x - min_x) * echelle,
                    25 + (y - min_y) * echelle
                )

            c.setStrokeColorRGB(0.08, 0.20, 0.38)
            c.setLineWidth(1.5)
            type_figure = donnees.get("type", "")

            noms = list(points.keys())

            # Triangle ou triangle rectangle
            if type_figure in (
                "triangle",
                "triangle_rectangle"
            ) and len(noms) == 3:

                A, B, C = [position(n) for n in noms]

                c.line(*A, *B)
                c.line(*B, *C)
                c.line(*C, *A)

                angle = donnees.get("angle_droit")

                if angle in points:

                    x, y = position(angle)

                    autres = [
                        n for n in noms if n != angle
                    ]

                    p1 = position(autres[0])
                    p2 = position(autres[1])

                    import math

                    def vecteur(p):
                        dx = p[0] - x
                        dy = p[1] - y
                        longueur = math.hypot(dx, dy)

                        return (
                            dx / longueur * 10,
                            dy / longueur * 10
                        )

                    u = vecteur(p1)
                    v = vecteur(p2)

                    q1 = (x + u[0], y + u[1])
                    q2 = (
                        q1[0] + v[0],
                        q1[1] + v[1]
                    )
                    q3 = (x + v[0], y + v[1])

                    c.line(*q1, *q2)
                    c.line(*q2, *q3)

            # Carré, rectangle ou quadrilatère
            elif type_figure in (
                "rectangle",
                "carre",
                "quadrilatere"
            ) and len(noms) == 4:

                coords = [position(n) for n in noms]

                for i in range(4):
                    p1 = coords[i]
                    p2 = coords[(i + 1) % 4]
                    c.line(*p1, *p2)

            # Cercle
            elif type_figure == "cercle":

                centre = donnees.get("centre")

                rayon = donnees.get("rayon", 2)

                if centre in points:

                    x, y = position(centre)

                    rayon_pdf = max(
                        10,
                        min(70, rayon * echelle)
                    )

                    c.circle(
                        x,
                        y,
                        rayon_pdf
                    )


                        # Droites, segments, demi-droites et perpendiculaires
            elif type_figure in (
                "droite",
                "points_alignes",
                "segment",
                "demi_droite",
                "perpendiculaires"
            ):

                import math

                def tracer_droite(p1, p2, longueur=120):
                    dx = p2[0] - p1[0]
                    dy = p2[1] - p1[1]
                    norme = math.hypot(dx, dy)

                    if norme == 0:
                        return

                    ux = dx / norme
                    uy = dy / norme

                    c.line(
                        p1[0] - ux * longueur,
                        p1[1] - uy * longueur,
                        p2[0] + ux * longueur,
                        p2[1] + uy * longueur
                    )

                noms_points = list(points.keys())

                
            
                # 1. POINTS ALIGNÉS SUR UNE MÊME DROITE
                if type_figure == "points_alignes":

                    if len(noms_points) >= 2:

                        P1 = position(noms_points[0])
                        P2 = position(noms_points[-1])

                        tracer_droite(P1, P2, 120)

                


                # 2. DROITES PERPENDICULAIRES
                elif type_figure == "perpendiculaires":

                    if all(n in points for n in ("O", "M", "N")):

                        O = position("O")
                        M = position("M")
                        N = position("N")

                        # Tracer les deux droites
                        tracer_droite(M, O, 100)
                        tracer_droite(O, N, 100)

                        # Calculer les directions des deux droites
                        dx1 = M[0] - O[0]
                        dy1 = M[1] - O[1]

                        dx2 = N[0] - O[0]
                        dy2 = N[1] - O[1]

                        norme1 = math.hypot(dx1, dy1)
                        norme2 = math.hypot(dx2, dy2)

                        if norme1 > 0 and norme2 > 0:

                            ux = dx1 / norme1
                            uy = dy1 / norme1

                            vx = dx2 / norme2
                            vy = dy2 / norme2

                            taille = 9

                            # Petit carré indiquant l'angle droit
                            A = (
                                O[0] + ux * taille,
                                O[1] + uy * taille
                            )

                            B = (
                                A[0] + vx * taille,
                                A[1] + vy * taille
                            )

                            C = (
                                O[0] + vx * taille,
                                O[1] + vy * taille
                            )

                            c.line(O[0], O[1], A[0], A[1])
                            c.line(A[0], A[1], B[0], B[1])
                            c.line(B[0], B[1], C[0], C[1])

                # 3. SEGMENT, DEMI-DROITE ET DROITE
                elif len(noms_points) >= 2:

                    P1 = position(noms_points[0])
                    P2 = position(noms_points[1])

                    if type_figure == "segment":

                        c.line(
                            P1[0], P1[1],
                            P2[0], P2[1]
                        )

                    elif type_figure == "demi_droite":

                        dx = P2[0] - P1[0]
                        dy = P2[1] - P1[1]
                        norme = math.hypot(dx, dy)

                        if norme > 0:

                            ux = dx / norme
                            uy = dy / norme

                            c.line(
                                P1[0], P1[1],
                                P1[0] + ux * 220,
                                P1[1] + uy * 220
                            )

                    else:

                        tracer_droite(P1, P2, 120)
 
            c.setFont("Helvetica", 10)
            c.setFillColorRGB(0, 0, 0)

            for nom in noms:

                x, y = position(nom)

                c.circle(x, y, 2, fill=1)

                c.drawString(
                    x + 5,
                    y + 5,
                    nom
                )
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    
   
    # ------------------------------------------------
    # DESSIN DES GRAPHIQUES STATISTIQUES
    # ------------------------------------------------

    class GraphiqueStatistique(Flowable):

        def __init__(self, donnees):
            super().__init__()
            self.donnees = donnees
            self.width = 420
            self.height = 235

        def draw(self):

            import io
            from reportlab.lib.utils import ImageReader

            donnees = self.donnees

            type_graphique = donnees.get("type", "bar")

            if type_graphique in ("diagramme_barres", "bar_chart"):
               type_graphique = "bar" 

            # Compatibilité avec les noms de champs de Gemini
            titre = donnees.get("titre", donnees.get("title", ""))

            axe_x = donnees.get(
                "axe_horizontal",
                donnees.get("axe_x", donnees.get("xAxis", ""))
            )

            axe_y = donnees.get(
              "axe_vertical",
               donnees.get(
                   "axe_y",
                   donnees.get("yAxis", donnees.get("yAxisLabel", ""))
    )
)

            valeurs = donnees.get(
                "donnees",
                donnees.get("data", [])
            )

            # Conversion du format sport/effectif vers x/y
            if isinstance(valeurs, list) and valeurs and isinstance(valeurs[0], dict):

                valeurs = [
                    {
                        "x": d.get("x", d.get("sport", "")),
                        "y": d.get("y", d.get("effectif", 0))
                    }
                    for d in valeurs
                ]

            # GARDE ICI LA SUITE DE TON CODE EXISTANT


            # Les tableaux ne sont pas des graphiques
            if type_graphique == "table":
                return

            if not valeurs:
                return

            # --------------------------------
            # EXTRACTION DES DONNÉES
            # --------------------------------

            if isinstance(valeurs, dict):

                x = [str(k) for k in valeurs.keys()]
                y = [float(v) for v in valeurs.values()]

            elif isinstance(valeurs, list) and valeurs and isinstance(valeurs[0], dict):
                x = [str(d["x"]) for d in valeurs]
                y = [float(d["y"]) for d in valeurs]

            elif isinstance(valeurs, list):

                x = [str(v) for v in axe_x]
                y = [float(v) for v in valeurs]

            else:
                return


           
            # --------------------------------
            # CRÉATION DU GRAPHIQUE
            # --------------------------------

            fig, ax = plt.subplots(figsize=(7, 3.5))
            if type_graphique == "bar":
           

                ax.bar(
                    x,
                    y,
                    color="#4472C4",
                    width=0.65
                )

            elif type_graphique == "line":

                ax.plot(
                    x,
                    y,
                    marker="o",
                    linewidth=2
                )

            elif type_graphique == "pie":

                ax.pie(
                    y,
                    labels=x,
                    autopct="%1.1f%%",
                    startangle=90
                )

            ax.set_title(
                titre,
                fontsize=12,
                fontweight="bold"
            )

            ax.set_xlabel(axe_x if isinstance(axe_x, str) else "")
            ax.set_ylabel(axe_y)

            if type_graphique in ("bar", "line"):
                ax.grid(axis="y", alpha=0.25)

            fig.tight_layout()

            # --------------------------------
            # EXPORTATION EN IMAGE
            # --------------------------------

            image_buffer = io.BytesIO()

            fig.savefig(
                image_buffer,
                format="png",
                dpi=160,
                bbox_inches="tight"
            )

            plt.close(fig)

            image_buffer.seek(0)

            self.canv.drawImage(
                ImageReader(image_buffer),
                0,
                0,
                width=self.width,
                height=self.height,
                preserveAspectRatio=True,
                anchor="c"
            )



    # ------------------------------------------------
    # DOCUMENT
    # ------------------------------------------------

    buffer = io.BytesIO()

    bleu = colors.HexColor("#17365D")
    bleu_clair = colors.HexColor("#EAF0F8")
    gris = colors.HexColor("#667085")

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=2 * cm,
        title="Sujet d'évaluation",
        author="Tuteur-IA"
    )

    # ------------------------------------------------
    # POLICES
    # ------------------------------------------------

    police = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    police_gras = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

    if os.path.exists(police) and os.path.exists(police_gras):
        if "PDFNormal" not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont("PDFNormal", police))
            pdfmetrics.registerFont(TTFont("PDFGras", police_gras))

        font_normal = "PDFNormal"
        font_gras = "PDFGras"
    else:
        font_normal = "Helvetica"
        font_gras = "Helvetica-Bold"

    styles = getSampleStyleSheet()


    
    # ------------------------------------------------
    # STYLES PROFESSIONNELS DU PDF
    # ------------------------------------------------

      # TITRE PRINCIPAL
    style_titre = ParagraphStyle(
        "Titre",
        fontName=font_gras,
        fontSize=17,
        leading=23,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#172B4D"),
        spaceBefore=5,
        spaceAfter=12,
        keepWithNext=True
    )

    # TITRES DES EXERCICES
    style_exercice = ParagraphStyle(
        "Exercice",
        fontName=font_gras,
        fontSize=11,
        leading=15,
        textColor=colors.HexColor("#172B4D"),
        backColor=colors.HexColor("#E9EDF3"),
        borderColor=colors.HexColor("#AAB5C4"),
        borderWidth=0.6,
        borderPadding=(7, 9, 7, 9),
        spaceBefore=14,
        spaceAfter=9,
        keepWithNext=True
    )

    # QUESTIONS
    style_question = ParagraphStyle(
        "Question",
        fontName=font_normal,
        fontSize=11,
        leading=19,
        textColor=colors.HexColor("#202833"),
        leftIndent=10,
        spaceBefore=7,
        spaceAfter=13
    )

    # TEXTE ORDINAIRE
    style_normal = ParagraphStyle(
        "Normal",
        fontName=font_normal,
        fontSize=10.5,
        leading=18,
        textColor=colors.HexColor("#252B35"),
        spaceBefore=4,
        spaceAfter=10
    )

    # INFORMATIONS DE L'ÉVALUATION
    style_info = ParagraphStyle(
        "Information",
        fontName=font_normal,
        fontSize=9.5,
        leading=17,
        textColor=colors.HexColor("#344054"),
        spaceBefore=3,
        spaceAfter=7
    )

    # CONSIGNES
    style_consigne = ParagraphStyle(
        "Consigne",
        fontName=font_normal,
        fontSize=10,
        leading=18,
        textColor=colors.HexColor("#344054"),
        leftIndent=5,
        spaceBefore=6,
        spaceAfter=12
    )


    # ------------------------------------------------
    # NETTOYAGE DU TEXTE
    # ------------------------------------------------

    # --------------------------------------------
    # NETTOYAGE ET CONVERSION DU TEXTE MATHEMATIQUE
    # --------------------------------------------

    texte = str(texte_sujet or "")
    texte = texte.replace("\r\n", "\n").replace("\r", "\n")
    texte = texte.replace("\\n", "\n")

    # --------------------------------------------
    # VECTEURS
    # --------------------------------------------

    texte = re.sub(
        r"\\(?:vec|overrightarrow)\{([^{}]+)\}",
        r"→\1",
        texte
    )

    # --------------------------------------------
    # NORMES : \|u\| et \lVert u \rVert
    # --------------------------------------------

    texte = texte.replace(r"\lVert", "||")
    texte = texte.replace(r"\rVert", "||")
    texte = texte.replace(r"\|", "||")

    texte = re.sub(
        r"\|\|\s*(.*?)\s*\|\|",
        r"||\1||",
        texte
    )

    # --------------------------------------------
    # ANGLES
    # --------------------------------------------

    texte = re.sub(
        r"\\widehat\{([^{}]+)\}",
        r"∠\1",
        texte
    )

    texte = re.sub(
        r"\\angle\s*([A-Za-z]+)",
        r"∠\1",
        texte
    )

    # --------------------------------------------
    # MATRICES
    # --------------------------------------------

    def convertir_matrice(match):
        contenu = match.group(1)
        contenu = re.sub(r"\\\\", " ; ", contenu)
        contenu = contenu.replace("&", " ; ")
        contenu = re.sub(r"\s+", " ", contenu)
        return "(" + contenu.strip() + ")"

    texte = re.sub(
        r"\\begin\{[pbv]?matrix\}(.*?)\\end\{[pbv]?matrix\}",
        convertir_matrice,
        texte,
        flags=re.DOTALL
    )

    # --------------------------------------------
       # --------------------------------------------
    # FRACTIONS
    # --------------------------------------------

    texte = re.sub(
        r"\\(?:dfrac|frac|tfrac|cfrac)\{([^{}]+)\}\{([^{}]+)\}",
        r"(\1)/(\2)",
        texte
    )
    # --------------------------------------------
    # RACINES CARREES
    # --------------------------------------------

    texte = re.sub(
        r"\\sqrt\{([^{}]+)\}",
        r"√(\1)",
        texte
    )

   
    
 # ==================================================
 

    # ==================================================
    # DICTIONNAIRE COMPLET DES SYMBOLES MATHEMATIQUES
    # ==================================================

    remplacements = {

        # ENSEMBLES DE NOMBRES
        r"\mathbb{N}": "ℕ",
        r"\mathbb{Z}": "ℤ",
        r"\mathbb{D}": "𝔻",
        r"\mathbb{Q}": "ℚ",
        r"\mathbb{R}": "ℝ",
        r"\mathbb{C}": "ℂ",

        # APPARTENANCE ET ENSEMBLES
        r"\notin": "∉",
        r"\in": "∈",
        r"\subseteq": "⊆",
        r"\subset": "⊂",
        r"\supseteq": "⊇",
        r"\supset": "⊃",
        r"\cup": "∪",
        r"\cap": "∩",
        r"\emptyset": "∅",
        r"\varnothing": "∅",
        r"\setminus": "\\",

        # COMPARAISONS
        r"\leqslant": "≤",
        r"\leq": "≤",
        r"\le": "≤",
        r"\geq": "≥",
        r"\ge": "≥",
        r"\neq": "≠",
        r"\approx": "≈",
        r"\equiv": "≡",
        r"\sim": "∼",
        r"\ll": "≪",
        r"\gg": "≫",
        r"\propto": "∝",

        # OPERATIONS
        r"\times": "×",
        r"\div": "÷",
        r"\cdot": "·",
        r"\pm": "±",
        r"\mp": "∓",
        r"\ast": "∗",
        r"\star": "⋆",

        # INFINI ET LIMITES
        r"+\infty": "+∞",
        r"-\infty": "−∞",
        r"\infty": "∞",
        r"\lim": "lim",
        r"\to": "→",
        r"\rightarrow": "→",
        r"\leftarrow": "←",
        r"\Rightarrow": "⇒",
        r"\Leftarrow": "⇐",
        r"\Leftrightarrow": "⇔",

        # INTERVALLES ET CROCHETS
        r"\left": "",
        r"\right": "",
        r"\lbrack": "[",
        r"\rbrack": "]",
        r"\{": "{",
        r"\}": "}",
        r"\lbrace": "{",
        r"\rbrace": "}",
        r"\langle": "⟨",
        r"\rangle": "⟩",

        # FRACTIONS ET RACINES
        r"\sqrt": "√",
        r"\surd": "√",
        r"\dfrac": "",
        r"\frac": "",
        r"\tfrac": "",
        r"\cfrac": "",

        # PUISSANCES ET INDICES
        r"\prime": "′",
        r"\doubleprime": "″",

        # GEOMETRIE
        r"\parallel": "∥",
        r"\perp": "⊥",
        r"\angle": "∠",
        r"\triangle": "△",
        r"\cong": "≅",
        r"\simeq": "≃",
        r"\overline": "¯",
        r"\widehat": "^",
        r"\vec": "",
        r"\overrightarrow": "→",
        r"\overleftarrow": "←",
        r"\degree": "°",
        r"\circ": "°",

        # FONCTIONS ET ANALYSE
        r"\sin": "sin",
        r"\cos": "cos",
        r"\tan": "tan",
        r"\arcsin": "arcsin",
        r"\arccos": "arccos",
        r"\arctan": "arctan",
        r"\ln": "ln",
        r"\log": "log",
        r"\exp": "exp",
        r"\max": "max",
        r"\min": "min",
        r"\sup": "sup",
        r"\inf": "inf",

        # DERIVEES ET INTEGRALES
        r"\partial": "∂",
        r"\nabla": "∇",
        r"\int": "∫",
        r"\iint": "∬",
        r"\iiint": "∭",
        r"\oint": "∮",
        r"\sum": "∑",
        r"\prod": "∏",
        r"\Delta": "Δ",

        # PROBABILITES ET LOGIQUE
        r"\forall": "∀",
        r"\exists": "∃",
        r"\nexists": "∄",
        r"\land": "∧",
        r"\lor": "∨",
        r"\neg": "¬",
        r"\iff": "⇔",
        r"\therefore": "∴",

        # LETTRES GRECQUES MINUSCULES
        r"\alpha": "α",
        r"\beta": "β",
        r"\gamma": "γ",
        r"\delta": "δ",
        r"\epsilon": "ε",
        r"\varepsilon": "ε",
        r"\zeta": "ζ",
        r"\eta": "η",
        r"\theta": "θ",
        r"\vartheta": "ϑ",
        r"\iota": "ι",
        r"\kappa": "κ",
        r"\lambda": "λ",
        r"\mu": "μ",
        r"\nu": "ν",
        r"\xi": "ξ",
        r"\pi": "π",
        r"\rho": "ρ",
        r"\sigma": "σ",
        r"\tau": "τ",
        r"\upsilon": "υ",
        r"\phi": "φ",
        r"\varphi": "φ",
        r"\chi": "χ",
        r"\psi": "ψ",
        r"\omega": "ω",

        # LETTRES GRECQUES MAJUSCULES
        r"\Gamma": "Γ",
        r"\Lambda": "Λ",
        r"\Xi": "Ξ",
        r"\Pi": "Π",
        r"\Sigma": "Σ",
        r"\Upsilon": "Υ",
        r"\Phi": "Φ",
        r"\Psi": "Ψ",
        r"\Omega": "Ω",

        # MATRICES ET VECTEURS
        r"\matrix": "",
        r"\pmatrix": "",
        r"\det": "det",
        r"\ker": "ker",
        r"\Im": "Im",
        r"\Re": "Re",

        # SYMBOLES DIVERS
        r"\ldots": "…",
        r"\cdots": "⋯",
        r"\dots": "…",
        r"\vdots": "⋮",
        r"\ddots": "⋱",
        r"\%": "%",
        r"\#": "#",
        r"\&": "&",
        r"\$": "$",
        r"\textdegree": "°",
    }

    # --------------------------------------------
    # COMMANDES LATEX DE PRESENTATION
    # --------------------------------------------

    exposants = str.maketrans(
        "0123456789+-",
        "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"
    )

    def convertir_exposant(match):
        contenu = match.group(1)

        if all(c in "0123456789+-" for c in contenu):
            return contenu.translate(exposants)

        return "^(" + contenu + ")"
        texte = re.sub(
        r'\(((?:[^()]|\([^()]*\))*)\)/\(((?:[^()]|\([^()]*\))*)\)',
        creer_fraction,
        texte
   )

  

    texte = re.sub(r"\\(?:left|right)", "", texte)
    texte = re.sub(r"\\[()\[\]]", "", texte)
    texte = texte.replace("$", "") 

    # --------------------------------------------
    # REMPLACEMENT DES SYMBOLES
    # --------------------------------------------
    # CORRECTION DES SYMBOLES INFINI
    texte = texte.replace(r"+\infty", "+∞")
    texte = texte.replace(r"-\infty", "−∞")
    texte = texte.replace(r"\infty", "∞")
    texte = texte.replace("∈fty", "∞")
    for ancien, nouveau in remplacements.items():
        texte = texte.replace(ancien, nouveau)

    # --------------------------------------------
    # PUISSANCES
    # --------------------------------------------

    exposants = {
        "^0": "⁰",
        "^1": "¹",
        "^2": "²",
        "^3": "³",
        "^4": "⁴",
        "^5": "⁵",
        "^6": "⁶",
        "^7": "⁷",
        "^8": "⁸",
        "^9": "⁹"
    }

    for ancien, nouveau in exposants.items():
        texte = texte.replace(ancien, nouveau)

    # --------------------------------------------
    # IDENTIFICATION DE L'ELEVE
    # --------------------------------------------

    texte = re.sub(
        r"(?im)\b(Nom|Prénom|Date)[ \t]*:[ \t]*(?=(?:Prénom|Classe|Date)[ \t]*:|$)",
        r"\1 : ____________________ ",
        texte
    )

    texte = re.sub(
        r"\.{3,}",
        "________________________",
        texte
    )

    # --------------------------------------------
    # NETTOYAGE MARKDOWN
    # --------------------------------------------

    texte = texte.replace("```", "")

    texte = re.sub(
        r"(?m)^#{1,3}\s*",
        "",
        texte
    )


    # ------------------------------------------------
    # PIED DE PAGE ET NUMÉROTATION
    # ------------------------------------------------

    def pied_de_page(canvas, document):
        canvas.saveState()

        largeur, hauteur = A4

        canvas.setStrokeColor(
            colors.HexColor("#D0D5DD")
        )

        canvas.setLineWidth(0.5)

        canvas.line(
            1.8 * cm,
            1.35 * cm,
            largeur - 1.8 * cm,
            1.35 * cm
        )

        canvas.setFont(font_normal, 8)
        canvas.setFillColor(gris)

        canvas.drawString(
            1.8 * cm,
            0.9 * cm,
            "Tuteur-IA - Sujet d'évaluation"
        )

        canvas.drawRightString(
            largeur - 1.8 * cm,
            0.9 * cm,
            f"Page {document.page}"
        )

        canvas.restoreState()

    # ------------------------------------------------
    # CONSTRUCTION DU PDF
    # ------------------------------------------------

    # ------------------------------------------------
    # CONSTRUCTION DU PDF
    # ------------------------------------------------
    story = []

    informations = {}
    lignes_sujet = []

    for ligne in texte.split("\n"):
        ligne = ligne.strip()
        ligne_nettoyee = ligne.replace("**", "").strip()
        correspondance = re.match(
            r"^(Nom|Prénom|Classe|Date|Durée|Barème|Chapitre|Niveau)\s*:\s*(.*)$",
            ligne_nettoyee,
     
            re.IGNORECASE
        )

        if correspondance:
            informations[correspondance.group(1).lower()] = correspondance.group(2)
        else:
            lignes_sujet.append(ligne)

    lignes = lignes_sujet
    # Informations de l'évaluation
    nom = informations.get("nom", "........................")
    prenom = informations.get("prénom", "........................")
    classe = informations.get("classe", "........................")
    date = informations.get("date", "........................")
    duree = informations.get("durée", "1 heure")
    bareme = informations.get("barème", "20 points")
    chapitre = informations.get("chapitre", "")
    niveau = informations.get("niveau", classe)


    story.append(Paragraph(
        "ÉVALUATION DE MATHÉMATIQUES",
        style_titre
    ))

    story.append(Spacer(1, 12))

    tableau_entete = Table(
        [
            [
                Paragraph("<b>Nom :</b> " + escape(nom), style_info),
                Paragraph("<b>Prénom :</b> " + escape(prenom), style_info)
            ],
            [
                Paragraph("<b>Classe :</b> " + escape(classe), style_info),
                Paragraph("<b>Date :</b> " + escape(date), style_info)
            ],
            [
                Paragraph("<b>Durée :</b> " + escape(duree), style_info),
                Paragraph("<b>Barème :</b> " + escape(bareme), style_info)
            ],
            [
                Paragraph("<b>Chapitre :</b> " + escape(chapitre), style_info),
                ""
            ]
        ],
        colWidths=[245, 245]
    )

    tableau_entete.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1, colors.darkblue),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, -1), colors.whitesmoke),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))

    story.append(tableau_entete)
    story.append(Spacer(1, 18))

    premiere_ligne = True

    # CONVERSION DES TABLEAUX MARKDOWN EN TABLEAUX PDF
    tableaux_pdf = {}
    lignes_avec_tableaux = []
    i = 0

    while i < len(lignes):

        ligne_actuelle = lignes[i].strip()

        if ligne_actuelle.startswith("|"):

            lignes_tableau = []

            while i < len(lignes) and lignes[i].strip().startswith("|"):
                cellules = [
                    cellule.strip().replace("`", "")
                    for cellule in lignes[i].strip().strip("|").split("|")
                ]

                lignes_tableau.append(cellules)
                i += 1

            donnees = []

            for numero, cellules in enumerate(lignes_tableau):

                # Ignorer la ligne de séparation Markdown
                if all(
                    re.fullmatch(r":?-{3,}:?", c.replace(" ", ""))
                    for c in cellules
                ):
                    continue

                donnees.append(cellules)

            if donnees:

                nombre_colonnes = max(len(row) for row in donnees)

                style_cellule = ParagraphStyle(
                    "CelluleTableauPDF",
                    fontName=font_normal,
                    fontSize=8,
                    leading=11,
                    alignment=TA_CENTER
                )

                donnees_pdf = []

                for numero, row in enumerate(donnees):

                    row = row + [""] * (nombre_colonnes - len(row))

                    cellules_pdf = []

                    for cellule in row:
                        cellule = convertir_latex_pdf(cellule)
                        cellule = escape(cellule)

                        if numero == 0:
                            cellule = "<b>" + cellule + "</b>"

                        cellules_pdf.append(
                            Paragraph(cellule, style_cellule)
                        )

                    donnees_pdf.append(cellules_pdf)

                tableau = Table(
                    donnees_pdf,
                    colWidths=[doc.width / nombre_colonnes] * nombre_colonnes,
                    repeatRows=1
                )

                tableau.setStyle(TableStyle([
                    ("GRID", (0, 0), (-1, -1), 0.6, colors.grey),
                    ("BACKGROUND", (0, 0), (-1, 0), bleu_clair),
                    ("TEXTCOLOR", (0, 0), (-1, 0), bleu),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ]))

                identifiant = f"TABLEAUPDF{len(tableaux_pdf)}"

                tableaux_pdf[identifiant] = tableau
                lignes_avec_tableaux.append(identifiant)

            continue

        lignes_avec_tableaux.append(lignes[i])
        i += 1

    lignes = lignes_avec_tableaux

    # ------------------------------------------------
    # EXTRACTION DES GRAPHIQUES JSON
    # ------------------------------------------------

    graphiques_pdf = {}
    lignes_avec_graphiques = []

    i = 0

    while i < len(lignes):

        ligne = lignes[i].strip()
        print("LIGNE ANALYSÉE :", repr(ligne)) 

        if ligne.startswith("GRAPHIQUE_JSON:"):

            contenu_json = ligne.split(
                "GRAPHIQUE_JSON:", 1
            )[1].strip()

            morceaux = [contenu_json] if contenu_json else []

            j = i + 1
            donnees_graphique = None

            while True:

                try:
                    donnees_graphique = json.loads(
                        "\n".join(morceaux)
                    )
                    break

                except (json.JSONDecodeError, TypeError):

                    if j >= len(lignes):
                        break

                    morceaux.append(lignes[j])
                    j += 1

            if donnees_graphique is not None:

                identifiant = f"GRAPHIQUEPDF{len(graphiques_pdf)}"

                graphiques_pdf[identifiant] = donnees_graphique
                print("GRAPHIQUE DÉTECTÉ :", donnees_graphique)
                st.write("TEST GRAPHIQUE :", donnees_graphique)
                print("GRAPHIQUES PDF :", graphiques_pdf) 
                
                lignes_avec_graphiques.append(identifiant)

            else:

                lignes_avec_graphiques.append(
                    "Graphique non disponible : données incorrectes."
                )

            i = j
            continue

        lignes_avec_graphiques.append(lignes[i])
        i += 1

    lignes = lignes_avec_graphiques

   
    for ligne in lignes:
        ligne = ligne.strip()
       
        if ligne in graphiques_pdf:

            story.append(Spacer(1, 10))

            story.append(
                GraphiqueStatistique(
                    graphiques_pdf[ligne]
                )
            )

            story.append(Spacer(1, 15))
            continue
 

        if ligne in tableaux_pdf:
            story.append(Spacer(1, 8))
            story.append(tableaux_pdf[ligne])
            story.append(Spacer(1, 12))
            continue

        print("LIGNE PDF :", repr(ligne))

        if re.match(
            r"^\s*(Nom|Prénom|Classe|Date|Chapitre|Niveau|Durée|Barème)(\s+total)?\s*:",
            ligne,
            re.IGNORECASE
        ):
            continue

        # Supprimer les titres et en-têtes générés par Gemini
        if re.match(
            r"^(ÉVALUATION DE MATHÉMATIQUES|SUJET D'ÉVALUATION|"
            r"CONTRÔLE SUR LA FONCTION EXPONENTIELLE|"
            r"CONTRÔLE DE MATHÉMATIQUES)\s*$",
            ligne,
            re.IGNORECASE
        ):
            continue

        # Détection et création des figures géométriques
        if ligne.startswith("FIGURE_JSON:"):
            try:
                donnees_figure = json.loads(
                    ligne.split("FIGURE_JSON:", 1)[1].strip()
                )

                story.append(Spacer(1, 14))
                story.append(FigureGeometrique(donnees_figure))
                story.append(Spacer(1, 12))

            except (json.JSONDecodeError, TypeError, ValueError):
                story.append(
                    Paragraph(
                        "Figure non disponible : format incorrect.",
                        style_normal
                    )
                )

            continue

        if not ligne:
            story.append(Spacer(1, 5))
            continue

    

        # --------------------------------------------
        # TITRE PRINCIPAL
        # --------------------------------------------
        if premiere_ligne:
            premiere_ligne = False
              

            # Le titre est déjà présent dans le cadre
            if re.search(
                r"SUJET|ÉVALUATION|CONCOURS",
                ligne,
                re.IGNORECASE
            ):
                continue

            story.append(
                Paragraph(
                    escape(ligne),
                    style_normal
                )
            )

            continue

        # --------------------------------------------
        # ÉVITER LES TITRES DUPLIQUÉS
        # --------------------------------------------

        if re.match(
            r"^SUJET D['’]ÉVALUATION\b",
            ligne,
            re.IGNORECASE
        ):
            continue

        # --------------------------------------------
        # TITRES DES EXERCICES
        # --------------------------------------------

        if re.match(
            r"^Exercice\s+\d+",
            ligne,
            re.IGNORECASE
        ):
            story.append(
                Paragraph(
                    escape(ligne),
                    style_exercice
                )
            )
            continue

        # --------------------------------------------
        # CONSIGNES GÉNÉRALES
        # --------------------------------------------

        if ligne.lower().startswith("consignes générales"):

            story.append(
                Paragraph(
                    "<b>CONSIGNES GÉNÉRALES</b>",
                    style_exercice
                )
            )
            continue
         # SUPPRESSION DES SÉPARATEURS INUTILES

        ligne = ligne.strip()

        if not ligne or re.fullmatch(r"[-_\s]{2,}", ligne):
            continue

       
        
        # --------------------------------------------
        # INFORMATIONS DE L'ÉVALUATION
        # --------------------------------------------

       
        

        # --------------------------------------------
        # LIGNES POUR LES RÉPONSES
        # --------------------------------------------

        
        if re.fullmatch(r"[_\-\s]{12,}", ligne):

            story.append(
                HRFlowable(
                    width="96%",
                    thickness=0.6,
                    color=gris,
                    spaceBefore=7,
                    spaceAfter=12
                )
            )
            continue

        # --------------------------------------------
        # QUESTIONS NUMÉROTÉES
        # --------------------------------------------

        if re.match(
            r"^(\d+[.)]|[a-d][.)])\s*",
            ligne,
            re.IGNORECASE
        ):
          contenu = convertir_latex_pdf(ligne)

          contenu, images_fractions = preparer_fractions_pdf(contenu)

          contenu = escape(contenu)

          contenu = contenu.replace("&lt;super&gt;", "<super>")
          contenu = contenu.replace("&lt;/super&gt;", "</super>")
          contenu = contenu.replace("&lt;super&gt;", "<super>")
          contenu = contenu.replace("&lt;/super&gt;", "</super>")

          for identifiant, balise_image in images_fractions.items():
                 contenu = contenu.replace(identifiant, balise_image)

         # Conserver le gras Markdown
          contenu = re.sub(
                r"\*\*(.+?)\*\*",
                r"<b>\1</b>",
                contenu
            )

          story.append(
               Paragraph(
                   contenu,
                   style_question
                )
            )
          continue

        # --------------------------------------------
        # LISTES
        # --------------------------------------------

        if ligne.startswith(("- ", "* ", "• ")):
            ligne = "• " + ligne[2:]

      
       
        # --------------------------------------------
        # TEXTE ORDINAIRE
        # --------------------------------------------

        contenu = convertir_latex_pdf(ligne)

        contenu, images_fractions = preparer_fractions_pdf(contenu)

        contenu = escape(contenu)

        for identifiant, balise_image in images_fractions.items():
            contenu = contenu.replace(identifiant, balise_image)

        contenu = re.sub(
            r"\*\*(.+?)\*\*",
            r"<b>\1</b>",
            contenu
        )

        story.append(
            Paragraph(
                contenu,
                style_normal
            )
        )


    # ------------------------------------------------
    # GÉNÉRATION FINALE
    # ------------------------------------------------

    doc.build(
        story,
        onFirstPage=pied_de_page,
        onLaterPages=pied_de_page
    )

    buffer.seek(0)

    return buffer

def verifier_sympy_disponible():
    """
    Vérifie que SymPy est correctement installé
    et capable d'effectuer un calcul exact.
    """
    try:
        import sympy as sp

        resultat = sp.Rational(1, 2) + sp.Rational(1, 3)

        return resultat == sp.Rational(5, 6)

    except Exception:
        return False






def verifier_notation_maths(texte):
    """
    Vérification stricte de la notation mathématique.
    Seules les formules encadrées par $...$ sont autorisées.
    """

    import re

    erreurs = []

    if not texte or not texte.strip():
        return False, ["Le sujet est vide."]

    # 1. Détection des délimiteurs interdits
    motifs_interdits = [
        (r"(?<!\\)\$\$+", "$$"),
        (r"(?<!\\)\\\(", r"\("),
        (r"(?<!\\)\\\)", r"\)"),
        (r"(?<!\\)\\\[", r"\["),
        (r"(?<!\\)\\\]", r"\]"),
    ] 
    for motif, nom in motifs_interdits:
        if re.search(motif, texte):
            erreurs.append(
                f"Délimiteur interdit détecté : {nom}. "
                "Utilisez uniquement $...$."
            )

    if erreurs:
        return False, erreurs

    # 2. Repérage des formules encadrées par $
    segments_math = []
    texte_hors_latex = []

    position = 0
    debut = None

    for i, caractere in enumerate(texte):

        if caractere != "$":
            continue

        # Ignorer les dollars échappés
        nb_antislash = 0
        j = i - 1

        while j >= 0 and texte[j] == "\\":
            nb_antislash += 1
            j -= 1

        if nb_antislash % 2:
            continue

        if debut is None:
            texte_hors_latex.append(texte[position:i])
            debut = i

        else:
            formule = texte[debut + 1:i].strip()

            if not formule:
                erreurs.append("Une formule LaTeX est vide.")

            # Vérification des accolades
            niveau = 0

            for k, c in enumerate(formule):

                if c not in "{}":
                    continue

                nb_slash = 0
                j = k - 1

                while j >= 0 and formule[j] == "\\":
                    nb_slash += 1
                    j -= 1

                if nb_slash % 2:
                    continue

                if c == "{":
                    niveau += 1
                else:
                    niveau -= 1

                if niveau < 0:
                    break

            if niveau != 0:
                erreurs.append(
                    "Accolades incorrectes dans une formule LaTeX."
                )

            segments_math.append((debut, i + 1))
            position = i + 1
            debut = None

    if debut is not None:
        erreurs.append(
            "Une formule contient un délimiteur $ non fermé."
        )
    else:
        texte_hors_latex.append(texte[position:])

    if erreurs:
        return False, erreurs

    # 3. Détection des expressions mathématiques hors LaTeX
    texte_hors_latex = " ".join(texte_hors_latex)

    motifs_formules = [
        r"(?<![\w$\\])(?:ln|log|exp|sqrt)\s*\(\s*[A-Za-z0-9]",
        r"(?<![\w$\\])[fgh]\s*\(\s*x\s*\)\s*=",
        r"(?<![\w$\\])[fgh]\s*['′]\s*\(\s*x\s*\)\s*=",
        r"(?<!\w)\d+(?:[.,]\d+)?\s*[×÷*/^=<>]\s*(?:\d|[A-Za-z(])",
        r"(?<![\w$])[A-Za-z]\s*[+*^=<>]\s*(?:\d|[A-Za-z(])",
        r"(?<![\w$])[A-Za-z]\s*-\s*\d",
        r"(?<![\w$])[A-Za-z]\w*[²³⁴⁵⁶⁷⁸⁹]",
        r"[ℝℕℤℚ]",
        r"[≤≥≠∈∉∞]",
        r"\\(?:frac|sqrt|lim|mathbb|cdot|times)\b"
    ]

    for motif in motifs_formules:
        correspondance = re.search(
            motif,
            texte_hors_latex
        )

        if correspondance:
            erreurs.append(
                "Expression mathématique détectée hors "
                "des délimiteurs LaTeX : "
                f"{correspondance.group(0)!r}"
            )
            break

    return len(erreurs) == 0, erreurs

        
        
    



def verifier_derivee_sympy(fonction, derivee_annoncee):
    import sympy as sp

    x = sp.Symbol("x")

    try:
        fonction = sp.sympify(fonction)
        derivee_annoncee = sp.sympify(derivee_annoncee)

        derivee_reelle = sp.diff(fonction, x)

        return sp.simplify(
            derivee_reelle - derivee_annoncee
        ) == 0

    except Exception:
        return False


# ==================================================
# VÉRIFICATION DES ENCADREMENTS DE RACINES
# ==================================================

def verifier_encadrement_racine_sympy(
    fonction,
    borne_inf,
    borne_sup
):
    import sympy as sp

    x = sp.Symbol("x")

    try:
        f = sp.sympify(
            fonction,
            locals={
                "x": x,
                "ln": sp.log,
                "log": sp.log,
                "e": sp.E
            },
            convert_xor=True
        )

        a = float(borne_inf)
        b = float(borne_sup)

        if a >= b:
            return False, "Les bornes sont incorrectes."

        valeur_a = sp.N(f.subs(x, a))
        valeur_b = sp.N(f.subs(x, b))

        if valeur_a.is_real is not True or valeur_b.is_real is not True:
            return False, "La fonction n'est pas définie aux deux bornes."

        if valeur_a == 0 or valeur_b == 0:
            return True, "Une borne est une racine."

        if valeur_a * valeur_b < 0:
            return True, "L'encadrement est cohérent : changement de signe."

        return False, (
            "Encadrement incorrect : il n'y a pas de changement "
            "de signe entre les deux bornes."
        )

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"

   
def verifier_solution_numerique_sympy(
    equation,
    variable,
    solution_annoncee,
    tolerance=1e-2
):
    import sympy as sp

    try:
        x = sp.Symbol(variable)

        # Conversion de l'équation
        membre_gauche, membre_droit = equation.split("=")

        gauche = sp.sympify(
            membre_gauche,
            locals={"x": x, "ln": sp.log, "e": sp.E},
            convert_xor=True
        )

        droite = sp.sympify(
            membre_droit,
            locals={"x": x, "ln": sp.log, "e": sp.E},
            convert_xor=True
        )

        # Vérification de la solution annoncée
        valeur = float(solution_annoncee)

        resultat = sp.N(
            (gauche - droite).subs(x, valeur)
        )

        if abs(float(resultat)) <= tolerance:
            return True, "Solution numérique validée."

        return False, (
            f"Solution incorrecte : écart obtenu = "
            f"{abs(float(resultat)):.6g}"
        )

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"
  
def verifier_variations_sympy(
    fonction,
    intervalle_inf,
    intervalle_sup,
    points_critiques
):
    import sympy as sp

    x = sp.Symbol("x")

    try:
        f = sp.sympify(
            fonction,
            locals={"x": x, "ln": sp.log, "e": sp.E},
            convert_xor=True
        )

        derivee = sp.diff(f, x)

        a = float(intervalle_inf)
        b = float(intervalle_sup)

        points = sorted(
            float(p) for p in points_critiques
        )

        if a >= b:
            return False, "Intervalle incorrect."

        if any(p <= a or p >= b for p in points):
            return False, "Un point critique est hors de l'intervalle."

        bornes = [a] + points + [b]

        for i in range(len(bornes) - 1):
            milieu = (bornes[i] + bornes[i + 1]) / 2

            valeur = sp.N(derivee.subs(x, milieu))

            if valeur.is_real is not True:
                return False, "Signe de la dérivée indéterminé."

        return True, "Les intervalles ont été analysés."

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"



def verifier_extremum_sympy(
    fonction,
    variable,
    valeur_x_annoncee,
    valeur_extremum_annoncee,
    tolerance=1e-6
):
    import sympy as sp

    try:
        x = sp.Symbol(variable)

        f = sp.sympify(
            fonction,
            locals={
                variable: x,
                "ln": sp.log,
                "log": sp.log,
                "e": sp.E
            },
            convert_xor=True
        )

        valeur_x = float(valeur_x_annoncee)
        valeur_annoncee = float(valeur_extremum_annoncee)

        valeur_reelle = float(
            sp.N(f.subs(x, valeur_x))
        )

        if abs(valeur_reelle - valeur_annoncee) <= tolerance:
            return True, "Valeur de l'extremum validée."

        return False, (
            f"Valeur incorrecte : la valeur réelle est "
            f"{valeur_reelle:.8g}."
        )

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"

def verifier_signe_sympy(
    expression,
    variable,
    borne_inf,
    borne_sup,
    points_test
):
    import sympy as sp

    try:
        x = sp.Symbol(variable)

        expr = sp.sympify(
            expression,
            locals={
                variable: x,
                "ln": sp.log,
                "log": sp.log,
                "e": sp.E
            },
            convert_xor=True
        )

        a = float(borne_inf)
        b = float(borne_sup)

        if a >= b:
            return False, "Intervalle incorrect."

        resultats = []

        for point in points_test:
            valeur_x = float(point)

            if not a <= valeur_x <= b:
                return False, f"Point {point} hors intervalle."

            valeur = sp.N(expr.subs(x, valeur_x))

            if valeur.is_real is not True:
                return False, f"Valeur non réelle en {point}."

            if valeur > 0:
                signe = "+"
            elif valeur < 0:
                signe = "-"
            else:
                signe = "0"

            resultats.append((valeur_x, signe))

        return True, resultats

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"

def verifier_equation_inequation_sympy(
    expression,
    variable,
    solution_annoncee,
    type_question="equation"
):
    import sympy as sp

    try:
        x = sp.Symbol(variable, real=True)

        expr = sp.sympify(
            expression,
            locals={
                variable: x,
                "ln": sp.log,
                "log": sp.log,
                "e": sp.E
            },
            convert_xor=True
        )

        if type_question == "equation":
            solutions = sp.solveset(
                expr,
                x,
                domain=sp.S.Reals
            )

        elif type_question == "inequation":
            solutions = sp.solve_univariate_inequality(
                expr <= 0,
                x,
                relational=False
            )

        else:
            return False, "Type de question inconnu."

        annonce = sp.sympify(
            solution_annoncee,
            locals={variable: x}
        )

        if type_question == "equation":
            if annonce == solutions:
                return True, "Solutions de l'équation validées."

        elif type_question == "inequation":
            if sp.simplify(annonce.symmetric_difference(solutions)) == sp.EmptySet:
                return True, "Solutions de l'inéquation validées."

        return False, f"Résultat annoncé incorrect. Résultat attendu : {solutions}"

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"


def verifier_limite_sympy(
    fonction,
    variable,
    point,
    limite_annoncee,
    direction="+",
    tolerance=1e-6
):
    import sympy as sp

    try:
        x = sp.Symbol(variable, real=True)

        f = sp.sympify(
            fonction,
            locals={
                variable: x,
                "ln": sp.log,
                "log": sp.log,
                "e": sp.E
            },
            convert_xor=True
        )

        if point == "+oo":
            point_sym = sp.oo
        elif point == "-oo":
            point_sym = -sp.oo
        else:
            point_sym = sp.sympify(point)

        if direction not in ("+", "-"):
            return False, "Direction incorrecte."

        resultat = sp.limit(
            f,
            x,
            point_sym,
            dir=direction
        )

        annonce = sp.sympify(
            limite_annoncee,
            locals={"e": sp.E, "oo": sp.oo}
        )

        difference = sp.simplify(resultat - annonce)

        if difference == 0:
            return True, f"Limite validée : {resultat}"

        return False, f"Limite incorrecte. Résultat attendu : {resultat}"

    except Exception as erreur:
        return False, f"Vérification impossible : {erreur}"




def verifier_derives_sujet_sympy(texte_sujet):
    import re
    import sympy as sp

    erreurs = []

    if not texte_sujet or not texte_sujet.strip():
        return False, ["Le sujet est vide."]

    # Recherche des fonctions et de leurs dérivées annoncées
    motif_fonction = re.compile(
        r"\$?([fgh])\(([xt])\)\s*=\s*([^$\n]+)",
        re.IGNORECASE
    )

    motif_derivee = re.compile(
        r"\$?([fgh])['′]\(([xt])\)\s*=\s*([^$\n]+)",
        re.IGNORECASE
    )
    
    fonctions = {}
   
    derivees = {}

   
   
    def convertir_expression(expression):
        expression = expression.strip()

        # Conversions mathématiques
        
        # Conversion de e^{...} en exp(...)
        expression = re.sub(
            r"(?<![\w])e\^\{([^{}]+)\}",
            r"exp(\1)",
            expression
)
        # Conversion de e^x, e^t et e^nombre
        expression = re.sub(
            r"(?<![\w])e\^([a-zA-Z0-9]+)",
            r"exp(\1)",
            expression
) 
        # Conversion des autres puissances
        expression = expression.replace("^", "**")
        # Conversion des nombres décimaux français
        expression = re.sub(
            r"(?<![\w.])(\d+),(\d+)",
            r"\1.\2",
            expression
        )

        # Conversion de la multiplication par e
        expression = re.sub(
            r"(?<![\w.])(\d+)e(?=[+\-*/)]|$)",
            r"\1*E",
            expression
        )

        expression = expression.replace(r"\ln", "log")
        expression = expression.replace(r"\sqrt", "sqrt")
        expression = expression.replace(r"\exp", "exp")
        # Conversion des fractions LaTeX, y compris avec accolades imbriquées

        def lire_groupe(texte, position):
            while position < len(texte) and texte[position].isspace():
                position += 1

            if position >= len(texte) or texte[position] != "{":
                return None, position

            profondeur = 0
            debut = position + 1

            for i in range(position, len(texte)):
                if texte[i] == "{":
                    profondeur += 1

                elif texte[i] == "}":
                    profondeur -= 1

                    if profondeur == 0:
                        return texte[debut:i], i + 1

            return None, position

        def convertir_fractions(texte):
            resultat = []
            i = 0

            while i < len(texte):

                if texte.startswith(r"\frac", i):
                    numerateur, fin = lire_groupe(texte, i + 5)

                    if numerateur is not None:
                        denominateur, fin2 = lire_groupe(texte, fin)

                        if denominateur is not None:
                            resultat.append(
                                "((" + convertir_fractions(numerateur)
                                + ")/(" + convertir_fractions(denominateur)
                                + "))"
                            )
                            i = fin2
                            continue

                resultat.append(texte[i])
                i += 1

            return "".join(resultat)

        expression = convertir_fractions(expression)
      

        expression = expression.replace(r"\cdot", "*")
        expression = expression.replace(r"\times", "*")
        expression = expression.replace(r"\left", "")
        expression = expression.replace(r"\right", "")
        expression = expression.replace("{", "(")
        expression = expression.replace("}", ")")

        from sympy.parsing.sympy_parser import (
            parse_expr,
            standard_transformations,
            implicit_multiplication_application,
            convert_xor
        )

        transformations = standard_transformations + (
            implicit_multiplication_application,
            convert_xor
        )

        x = sp.Symbol("x")
        t = sp.Symbol("t") 

        return parse_expr(
            expression,
            local_dict={
                "x": x,
                "t": t,
                "e": sp.E,
                "E": sp.E,
                "log": sp.log,
                "ln": sp.log,
                "sqrt": sp.sqrt,
                "exp": sp.exp
            },
            transformations=transformations
        )
 
   
    exercices = re.split(
        r"(?im)^\s*(?:\*\*)?exercice\s+\d+",
        texte_sujet
    )
    for exercice in exercices:
        print("FONCTIONS DÉTECTÉES :", motif_fonction.findall(exercice))
        print("DÉRIVÉES DÉTECTÉES :", motif_derivee.findall(exercice))

        fonctions = {}

        for nom, variable, expression in motif_fonction.findall(exercice):
            try:
               fonctions[(nom.lower(), variable.lower())] = convertir_expression(expression) 
            except Exception:
                erreurs.append(
                    f"Fonction {nom}({variable}) impossible à analyser : "
                    f"{expression.strip()}"
                )

        for nom, variable, expression in motif_derivee.findall(exercice):

            try:
                derivee_annoncee = convertir_expression(expression)

            except Exception:
                erreurs.append(
                    f"Dérivée de {nom}({variable}) impossible à analyser : "
                    f"{expression.strip()}"
                )
                continue

            nom = nom.lower()

            cle = (nom, variable.lower())

            if cle not in fonctions:
                erreurs.append(
                    f"Impossible de vérifier la dérivée de {nom}({variable}) : "
                    "fonction de départ introuvable dans cet exercice."
                )
                continue

            variable_sympy = sp.Symbol(variable.lower())

            derivee_reelle = sp.diff(
                fonctions[cle],
                variable_sympy
            )

            difference = sp.simplify(
                sp.together(
                    derivee_reelle - derivee_annoncee
                )
            )

            print("FONCTION DE DÉPART :", fonctions[cle])
            print("DÉRIVÉE CALCULÉE :", derivee_reelle)
            print("DÉRIVÉE ANNONCÉE :", derivee_annoncee)
            print("DIFFÉRENCE FINALE :", difference)

            if difference != 0:
               erreurs.append(
                   f"Dérivée incorrecte pour {nom}({variable}). "
                   f"Dérivée annoncée : {derivee_annoncee}."
                ) 

    return len(erreurs) == 0, erreurs

   
def afficher_generateur_sujet():

    if "ouvrir_generateur_sujet" not in st.session_state:
        st.session_state.ouvrir_generateur_sujet = False

    if "sujet_genere" not in st.session_state:
        st.session_state.sujet_genere = ""

    if "correction_sujet" not in st.session_state:
        st.session_state.correction_sujet = ""

    # Bouton toujours accessible
    if st.button(
        "📝 Je peux vous proposer un sujet d'évaluation ou de concours",
        use_container_width=True,
        key="btn_ouvrir_generateur_sujet"
    ):
        st.session_state.ouvrir_generateur_sujet = (
            not st.session_state.ouvrir_generateur_sujet
        )
        st.rerun()

    if not st.session_state.ouvrir_generateur_sujet:
        return

    st.markdown("---")
    st.markdown("### 📚 Création de votre sujet")

    with st.form(
        key="form_sujet_evaluation_principal",
        clear_on_submit=False
    ):

        niveau = st.selectbox(
            "Choisissez votre niveau :",
            [
                "6ème", "5ème", "4ème", "3ème",
                "Seconde", "Première", "Terminale",
                "Concours"
            ]
        )

        type_sujet = st.selectbox(
            "Type de sujet :",
            ["Évaluation", "Concours", "Brevet", "Baccalauréat"]
        )

        chapitre = st.text_input(
            "Chapitre ou thème souhaité :",
            placeholder="Exemple : Théorème de Pythagore"
        )

        difficulte = st.selectbox(
            "Niveau de difficulté :",
            ["Facile", "Moyen", "Difficile"]
        )

        duree = st.selectbox(
            "Durée du sujet :",
            ["30 minutes", "1 heure", "1 heure 30", "2 heures"]
        )

        generer = st.form_submit_button(
            "🚀 Générer mon sujet",
            use_container_width=True
        )

    
        # ------------------------------------------------
        # GÉNÉRATION DU SUJET

        
        # ------------------------------------------------

        if generer:

            # Vérification du moteur mathématique
            if not verifier_sympy_disponible():

                st.error(
                    "❌ Le moteur de vérification mathématique "
                    "n'est pas disponible. Impossible de générer le sujet."
                )

            elif not chapitre.strip():

                st.warning(
                    "Veuillez indiquer un chapitre ou un thème."
                )

            else:
                try:
                    with st.spinner("⏳ Création de votre sujet..."):

                        instructions = f"""
Tu es un professeur de mathématiques expérimenté,
spécialisé dans la création de sujets d'évaluation
et de concours scolaires.

NIVEAU SCOLAIRE : {niveau}
CHAPITRE : {chapitre}
TYPE : {type_sujet}
DIFFICULTÉ : {difficulte}
DURÉE : {duree}


Respecte impérativement le niveau et le chapitre demandés.
Tous les exercices doivent être adaptés au niveau choisi.
Le barème total doit être exactement de 20 points.

Présente un seul titre principal.
Prévois une zone nom, prénom, classe et date.
Indique le chapitre, le niveau, la durée et le barème.

IMPORTANT — NOTATION MATHÉMATIQUE :

Toutes les expressions mathématiques doivent être écrites
en LaTeX et encadrées par $...$.

RÈGLE STRICTE DE NOTATION LaTeX :
- Utiliser exclusivement un seul délimiteur $ avant et après chaque formule.
- Ne jamais utiliser $$ ... $$.
- Ne jamais utiliser \(...\) ou \[...\].
- Ne jamais écrire une expression mathématique hors des délimiteurs $...$.
- Toutes les puissances, fractions, dérivées et expressions mathématiques doivent respecter cette règle.




Exemples :
- $e^{{3x-1}}$
- $\\exp(x)$
- $f(x)=x^2+3x-1$
- $f'(x)=2x+3$
- $\\sqrt{{4x}}$
- $\\frac{{1}}{{4}}$
- $\\mathbb{{R}}$
- $u_{{n+1}}$
- $\\lim_{{x\\to +\\infty}}$
Toute définition de fonction doit être entièrement
encadrée par $...$.
IMPORTANT : CONTRÔLE AVANT DE RÉPONDRE

Avant de produire le sujet, vérifie chaque ligne.
Si tu écris une expression comme f(x) =, f'(x) =,
g(t) = ou une équation, place toute l'expression
mathématique dans les mêmes délimiteurs $...$.

Exemple :
Incorrect : La fonction f(x) = $x^2+1$.
Correct : La fonction $f(x)=x^2+1$.

Ne commence jamais une formule en dehors de $...$.
Écris par exemple :
On considère la fonction $f(x)=x^2+3x-1$.

N'écris jamais :
On considère la fonction f(x) = x²+3x-1.


Ne remplace jamais les formules par des approximations
en texte ordinaire.
Conserve les fractions, racines, exposants et indices
dans leur notation mathématique exacte.

Organise les exercices du plus simple au plus difficile.
Vérifie les calculs et la cohérence mathématique.
N'utilise pas de figures ASCII.

GRAPHIQUES ET FIGURES :

- Si un exercice demande de lire ou d'interpréter un graphique,
  tu dois obligatoirement fournir les données nécessaires
  et le graphique correspondant.
- Ne demande jamais aux élèves de lire un graphique absent.
- Pour un graphique statistique, utilise le marqueur
  GRAPHIQUE_JSON: suivi des données structurées.
- Pour une figure géométrique, utilise FIGURE_JSON.
- Vérifie que les données du graphique correspondent
  exactement aux questions posées.
- Si l'énoncé mentionne un graphique, celui-ci doit être fourni.

Ne fournis aucune correction ni réponse.

Réponds uniquement avec le sujet final en français.
"""
                    sujet = _appeler_gemini(
                        instructions,
                        contenu="Génère le sujet demandé."
                    )
                    st.text_area(
                       "SUJET BRUT REÇU DE GEMINI",
                        sujet or "",
                        height=500
                   ) 

                    if sujet and sujet.strip():

                        prompt_verification = f"""

                        
                    
Tu es un inspecteur pédagogique expert en mathématiques,
spécialisé dans les programmes officiels français du collège
et du lycée.

IMPORTANT :
Effectue tous les calculs en interne pour vérifier le sujet.
Ne révèle JAMAIS les solutions dans ton rapport.

INFORMATIONS DU SUJET :
NIVEAU : {niveau}
CHAPITRE : {chapitre}
TYPE : {type_sujet}
DIFFICULTÉ : {difficulte}
DURÉE : {duree}

SUJET À VÉRIFIER :
{sujet}

==================================================
MISSION : VÉRIFICATION COMPLÈTE
==================================================

Vérifie :
1. Toutes les expressions algébriques.
2. Toutes les dérivées et primitives.
3. Toutes les équations et inéquations.
4. Les tableaux de signes et de variations.
5. Les extremums et les valeurs aux bornes.
6. Les unités et les arrondis.
7. La cohérence des questions.
8. La conformité au programme officiel.
9. Le niveau de difficulté et la durée.
10. La cohérence du barème.

Pour chaque erreur :
- Indique l'exercice et la question.
- Cite le passage incorrect.
- Explique la nature de l'erreur.
- Propose une formulation corrigée.
- Ne donne jamais la solution de l'exercice.

==================================================
INTERDICTION ABSOLUE
==================================================

Ne donne aucune réponse aux questions.
Ne fournis aucun calcul de résolution.
Ne donne aucun résultat numérique demandé aux élèves.
Ne rédige aucune correction d'exercice.
Ne remplis aucun tableau de signes ou de variations.

==================================================
FORMAT DU RAPPORT
==================================================

Commence par un seul statut :

SUJET CONFORME
SUJET À CORRIGER
SUJET NON CONFORME

Puis présente :

1. BILAN GÉNÉRAL
2. ERREURS MATHÉMATIQUES DÉTECTÉES
3. ERREURS PÉDAGOGIQUES DÉTECTÉES
4. CORRECTIONS PROPOSÉES
5. VÉRIFICATION DU BARÈME
6. CONCLUSION FINALE

Ne valide jamais un sujet comportant une erreur importante.

      
                    
MISSION 1 : VÉRIFICATION MATHÉMATIQUE APPROFONDIE
==================================================

Vérifie rigoureusement chaque question du sujet.

Effectue mentalement ou en interne tous les calculs
nécessaires, sans jamais afficher les réponses.

Contrôle notamment :

1. Les expressions algébriques.
2. Les développements et factorisations.
3. Les dérivées et primitives.
4. Les équations et inéquations.
5. Les ensembles de solutions.
6. Les tableaux de signes.
7. Les tableaux de variations.
8. Les extremums.
9. Les limites.
10. Les unités et les arrondis.
11. Les valeurs aux bornes des intervalles.
12. La cohérence des résultats entre les questions.

INTERDICTION :
Ne jamais écrire les résultats des calculs demandés
aux élèves.

==================================================
MISSION 2 : DÉTECTION DES CONTRADICTIONS
==================================================

Vérifie les données numériques, les indications,
les hypothèses, les intervalles, les questions,
les barèmes et les notations mathématiques.

Vérifie également les questions qui dépendent
d'une donnée ou d'un résultat précédent.

Détecte les erreurs de notation pouvant modifier
le sens mathématique d'une question.

==================================================
MISSION 3 : VÉRIFICATION DU PROGRAMME OFFICIEL
==================================================

Vérifie que chaque notion utilisée correspond
au programme officiel du niveau indiqué.

Contrôle particulièrement :

- Les notions autorisées à ce niveau.
- Les notions hors programme.
- Les prérequis nécessaires.
- Les méthodes de résolution exigibles.
- La difficulté réelle des questions.

Ne considère jamais une notion comme étant au programme
sans justification suffisante.

Si tu n'es pas certain de la conformité d'une notion,
signale cette incertitude.

==================================================
MISSION 4 : VÉRIFICATION PÉDAGOGIQUE
==================================================

Vérifie :

1. L'adaptation au niveau des élèves.
2. La cohérence avec le chapitre.
3. La progression de difficulté.
4. La clarté des consignes.
5. La pertinence des questions.
6. La durée estimée.
7. La répartition des points.
8. L'équilibre entre les exercices.
9. La qualité de la rédaction.
10. L'absence d'ambiguïté.

==================================================

MISSION 5 : DÉTECTION ET CORRECTION DES ERREURS
==================================================

Analyse intégralement le sujet.

Vérifie obligatoirement :

1. LES ERREURS MATHÉMATIQUES
- Formules incorrectes.
- Dérivées incorrectes.
- Limites incorrectes.
- Calculs erronés dans les données.
- Propriétés mathématiques fausses.
- Questions impossibles ou ambiguës.
- Incohérences entre les hypothèses et les questions.

2. LES ERREURS PÉDAGOGIQUES
- Questions mal formulées.
- Consignes ambiguës.
- Données manquantes.
- Niveau scolaire inadapté.
- Difficulté incohérente avec le chapitre.

3. LES ERREURS DE FRANÇAIS
- Orthographe.
- Grammaire.
- Conjugaison.
- Accords.
- Ponctuation.
- Formulations incorrectes.

4. LA NOTATION MATHÉMATIQUE

Toutes les expressions mathématiques doivent être encadrées par $...$.


Exemples :

g(t) = 10e^{{-0,2t}}
doit devenir :
$g(t)=10e^{{-0,2t}}$

f(x) = (2x - 3)e^x
doit devenir :
$f(x)=(2x-3)e^x$

Conserve les virgules décimales françaises.
Ne modifie jamais le sens des formules.
Ne laisse aucune formule mathématique hors des délimiteurs $...$.

POUR CHAQUE ERREUR :

1. Indique l'exercice et la question.
2. Cite uniquement le passage problématique.
3. Explique la nature de l'erreur.
4. Explique pourquoi il pose problème.
5. Propose une correction.
6. Vérifie que la correction ne crée pas une nouvelle erreur.

INTERDICTION ABSOLUE :

Ne donne jamais :
- La réponse aux questions.
- Le résultat des calculs demandés.
- Les étapes de résolution.
- Une démonstration complète.
- Les solutions recherchées.
- Un tableau de variations rempli.
- Un tableau de signes rempli.
- La correction intégrale des exercices.

==================================================
MISSION 6 : VÉRIFICATION DU BARÈME
==================================================

Vérifie :

- Le total des points.
- La somme des points de chaque exercice.
- La répartition des points par question.
- La cohérence entre le travail demandé et les points attribués.
- La cohérence entre la durée et le travail demandé.

Effectue réellement les additions nécessaires.

Signale toute incohérence.
Ne modifie jamais le barème sans expliquer pourquoi.

==================================================
MISSION 7 : CONTRÔLE FINAL
==================================================

Effectue une dernière vérification complète.

Vérifie :
- Le niveau scolaire.
- Le chapitre.
- Les mathématiques.
- La pédagogie.
- L'orthographe.
- La notation mathématique.
- Le barème.
- Les figures.
- La cohérence générale du sujet.

Ne déclare jamais un sujet conforme si une erreur importante subsiste.

Si une vérification est impossible, indique-le clairement.

N'invente jamais une validation.

==================================================
FORMAT DE RÉPONSE OBLIGATOIRE
==================================================

Commence par UN SEUL statut :

SUJET CONFORME
SUJET À CORRIGER
SUJET NON CONFORME

Puis présente :

1. BILAN GÉNÉRAL
2. ERREURS MATHÉMATIQUES DÉTECTÉES
3. ERREURS PÉDAGOGIQUES DÉTECTÉES
4. ERREURS D'ORTHOGRAPHE ET DE NOTATION
5. CORRECTIONS PROPOSÉES
6. VÉRIFICATION DU BARÈME
7. CONCLUSION FINALE

Le rapport est destiné à l'enseignant.

NE DONNE AUCUNE SOLUTION AUX EXERCICES.
NE RÉSOUS AUCUNE QUESTION.
NE TRANSFORME JAMAIS CE RAPPORT EN CORRIGÉ POUR LES ÉLÈVES.
"""
   

                  
                   
                        with st.spinner(
                            "🔍 Première vérification mathématique et pédagogique..."
                        ):
                            sujet_verifie = _appeler_gemini(
                                prompt_verification,
                               
                                contenu="""
Tu dois obligatoirement effectuer deux opérations :

1. ANALYSER :
Résous toutes les questions et identifie toutes les erreurs
mathématiques et pédagogiques.

2. CORRIGER :
Réécris intégralement le sujet en intégrant toutes les
corrections nécessaires.                        
                                

RÈGLES :
- Ne retourne pas un simple rapport.
- Ne conserve aucune erreur détectée.
- Vérifie les questions dépendantes.
- Conserve les exercices et leur structure.
- Vérifie que le barème total reste cohérent.
- Si une question est impossible à corriger sans inventer
  des données, signale-le.

Retourne le sujet complet corrigé.
"""
                            )

                        if sujet_verifie and sujet_verifie.strip():

                            # DEUXIÈME VÉRIFICATION INDÉPENDANTE

                            prompt_deuxieme_verification = f"""


Tu es un deuxième inspecteur mathématique indépendant,
expert en mathématiques et en pédagogie du système scolaire français.

NIVEAU : {niveau}
CHAPITRE : {chapitre}
TYPE : {type_sujet}
DIFFICULTÉ : {difficulte}
DURÉE : {duree}

SUJET À CONTRÔLER :
{sujet_verifie}

MISSION :

1. Vérifie indépendamment chaque question.
2. Effectue tous les calculs nécessaires en interne.
3. Contrôle les dérivées, équations, inéquations,
   tableaux de signes, tableaux de variations et résultats.
4. Vérifie la cohérence des données numériques,
   des unités et des hypothèses.
5. Vérifie l'absence de contradiction dans les énoncés.
6. Vérifie l'adaptation au niveau scolaire demandé.
7. Vérifie la cohérence du barème et le total des points.
8. Vérifie les corrections apportées par le premier inspecteur.
9. Détecte les erreurs mathématiques restantes.
10. Corrige uniquement les erreurs réellement détectées.

RÈGLES DE MODIFICATION :

- Conserve les exercices et leur structure initiale.
- Ne change pas inutilement les nombres et les données.
- Ne supprime aucune question.
- N'ajoute aucun exercice.
- Ne modifie pas le niveau de difficulté sans nécessité.
- Ne modifie pas le barème sauf en cas d'erreur.
- Ne transforme jamais une question en question de corrigé.

INTERDICTIONS ABSOLUES :

- Ne donne aucune réponse aux exercices.
- Ne montre aucun calcul de résolution.
- Ne rédige aucun corrigé.
- Ne donne aucun résultat recherché.
- Ne remplis aucun tableau de variations.
- Ne remplis aucun tableau de signes.
- Ne révèle aucune réponse destinée aux élèves.

FORMAT DE RÉPONSE OBLIGATOIRE :

CAS 1 : TOUTES LES VÉRIFICATIONS SONT SATISFAISANTES.

Commence impérativement par :

SUJET CONFORME

Puis retourne uniquement le sujet complet,
avec les éventuelles corrections nécessaires.

Ne donne aucune explication supplémentaire.
Ne donne aucune solution.

CAS 2 : UNE ERREUR IMPORTANTE SUBSISTE.

Commence impérativement par :

SUJET NON VALIDÉ

Explique brièvement les problèmes détectés,
sans révéler les réponses aux exercices.

Si une erreur peut être corrigée sans modifier
la nature de l'exercice, propose une correction.

CAS 3 : UNE VÉRIFICATION ESSENTIELLE EST IMPOSSIBLE.

Commence impérativement par :

SUJET NON VALIDÉ

Indique précisément quelle vérification est impossible.
Ne prétends jamais avoir vérifié ce qui ne l'a pas été.

CONTRÔLE FINAL :

Avant de rendre le résultat, vérifie une dernière fois :
- L'absence de solutions dans le texte.
- L'absence de résultats attendus.
- La cohérence mathématique du sujet.
- Le respect du niveau demandé.
- Le total du barème.

IMPORTANT :

Le résultat final est exclusivement destiné
à produire le sujet d'évaluation des élèves.

Le corrigé enseignant sera généré séparément
par une autre fonction de l'application.
"""

                            with st.spinner(
                                 "🔬 Deuxième vérification indépendante..."
                             ):
                                    deuxieme_controle = _appeler_gemini(
                                        prompt_deuxieme_verification,
                                        contenu="Effectue un contrôle indépendant complet et retourne le résultat final."
                                )                       
                                                   
                            


                            if deuxieme_controle and deuxieme_controle.strip():

                                texte_final = deuxieme_controle.strip()
                                texte_final = texte_final.lstrip("\ufeff").strip()

                                if texte_final.startswith("SUJET CONFORME"):

                                    sujet_accepte = texte_final[
                                        len("SUJET CONFORME"):
                                    ].strip()

                                    if sujet_accepte:

                                        # 1. Vérification de la notation mathématique
                                        notation_ok, erreurs_notation = verifier_notation_maths(
                                            sujet_accepte
                                        )

                                        if notation_ok:

                                            # 2. Vérification des dérivées avec SymPy
                                            derives_ok, erreurs_derives = verifier_derives_sujet_sympy(
                                                sujet_accepte
                                            )

                                            if derives_ok:

                                                st.session_state.sujet_genere = sujet_accepte
                                                st.session_state.correction_sujet = ""

                                                st.success(
                                                    "✅ Sujet contrôlé : notation des formules "
                                                    "et dérivées vérifiées."
                                                )

                                            else:

                                                st.session_state.sujet_genere = ""
                                                st.session_state.correction_sujet = ""

                                                st.error(
                                                    "❌ Sujet refusé : une ou plusieurs dérivées "
                                                    "sont incorrectes ou impossibles à vérifier."
                                                )

                                                for erreur in erreurs_derives:
                                                    st.warning(erreur)

                                        else:

                                            st.session_state.sujet_genere = ""
                                            st.session_state.correction_sujet = ""

                                            st.error(
                                                "❌ Sujet refusé : problème détecté dans les formules."
                                            )

                                            for erreur in erreurs_notation:
                                                st.warning(erreur)

                                    else:

                                        st.session_state.sujet_genere = ""
                                        st.error("❌ Le sujet corrigé est absent.")

                                elif texte_final.startswith("SUJET NON VALIDÉ"):

                                    st.session_state.sujet_genere = ""
                                    st.session_state.correction_sujet = ""
                                    st.error(texte_final)

                            else:

                                st.session_state.sujet_genere = ""
                                st.session_state.correction_sujet = ""
                                st.error("❌ La deuxième vérification n'a pas retourné de résultat.")
                except Exception as e:
                    st.error(f"Erreur de génération : {e}")                 
                        
                    
                            
    # ------------------------------------------------
    # AFFICHAGE ET TÉLÉCHARGEMENT DU SUJET
    # ------------------------------------------------

    if st.session_state.get("sujet_genere"):

        st.markdown("---")
        st.markdown("### 📄 Sujet d'évaluation")

        st.markdown(
           st.session_state.sujet_genere,
           unsafe_allow_html=False
       )

        pdf_sujet = generer_pdf_sujet(
            st.session_state.sujet_genere
        )

        st.download_button(
            "📥 Télécharger le sujet en PDF",
            data=pdf_sujet.getvalue(),
            file_name="sujet_evaluation.pdf",
            mime="application/pdf",
            use_container_width=True,
            key="download_sujet_evaluation"
        )

        st.markdown("---")
        st.markdown("### 🔐 Correction réservée à l'enseignant")

        if st.button(
            "✏️ Générer la correction détaillée",
            use_container_width=True,
            key="btn_correction_sujet"
        ):

            with st.spinner("⏳ Préparation du corrigé enseignant..."):

                try:
                    prompt = f"""
Tu es un professeur expérimenté de mathématiques.

Voici le sujet à corriger :

{st.session_state.sujet_genere}

Produis un corrigé enseignant complet.

Pour chaque exercice :
1. Rappelle la question.
2. Détaille chaque calcul.
3. Explique les méthodes utilisées.
4. Donne la réponse finale.
5. Indique le barème de chaque question.

Vérifie la cohérence des résultats.
Réponds en français.
"""

                    response = _appeler_gemini(
                        prompt,
                        contenu="Génère la correction détaillée du sujet."
                    )

                    st.session_state.correction_sujet = response or ""

                except Exception as e:
                    st.error(f"Erreur de correction : {e}")
                    st.session_state.correction_sujet = ""

            if not st.session_state.correction_sujet:
                st.error("La correction n'a pas pu être générée.")

        if st.session_state.get("correction_sujet"):

            st.success("✅ Le corrigé enseignant est prêt.")

            pdf_correction = generer_pdf_sujet(
                st.session_state.correction_sujet
            )

            st.download_button(
                "📘 Télécharger le corrigé enseignant en PDF",
                data=pdf_correction.getvalue(),
                file_name="corrige_enseignant.pdf",
                mime="application/pdf",
                use_container_width=True,
                key="download_correction_enseignant"
            )
  
  


    
        # CHOIX DE L'EXERCICE POUR OBTENIR UN INDICE
        st.markdown("---")
        st.markdown("### 💡 Besoin d'un indice ?")

        numero = st.selectbox(
            "Choisissez l'exercice qui vous bloque :",
            [1, 2, 3],
            key="entrainement_exercice_indice"
        )

        if st.button(
            "💡 Obtenir un indice",
            use_container_width=True,
            key="btn_obtenir_indice"
        ):

            try:
                indices = st.session_state.entrainement_indices

                historique = indices.get(numero, [])

                with st.spinner("Recherche d'un indice..."):

                    prompt_indice = f"""
Tu es un professeur de mathématiques.

NIVEAU : {st.session_state.entrainement_niveau}
CHAPITRE : {st.session_state.entrainement_chapitre}

EXERCICES :
{st.session_state.entrainement_exercices}

L'élève est bloqué sur l'exercice numéro {numero}.

INDICES DÉJÀ DONNÉS :
{historique}

MISSION :

Donne UN nouvel indice progressif.

Aide l'élève à comprendre la prochaine étape.

Tu peux rappeler une propriété ou une formule
et poser une question pour orienter sa réflexion.

IMPORTANT :

- Ne donne jamais la réponse.
- Ne réalise pas les calculs.
- Ne révèle pas le résultat final.
- Ne répète pas les indices précédents.
- Adapte l'aide au niveau de l'élève.

Réponds en français.
"""

                    indice = _appeler_gemini(
                        prompt_indice,
                        contenu="Donne un nouvel indice pédagogique."
                    )

                    if indice and indice.strip():

                        historique.append(indice.strip())
                        indices[numero] = historique

                        st.session_state.entrainement_indices = indices

                    else:
                        st.error("Impossible de produire un indice.")

            except Exception as e:
                st.error(f"Erreur : {e}")

        # AFFICHAGE DES INDICES
        for numero_exercice, liste_indices in (
            st.session_state.entrainement_indices.items()
        ):

            st.markdown(
                f"#### 💡 Indices de l'exercice {numero_exercice}"
            )

            for i, indice in enumerate(liste_indices, 1):

                st.info(f"Indice {i} : {indice}")

        # CORRECTION COMPLÈTE
        st.markdown("---")
        st.markdown("### ✅ Correction des exercices d'entraînement")

        if st.button(
            "📘 Afficher la correction complète",
            use_container_width=True,
            key="btn_correction_entrainement"
        ):

            try:
                with st.spinner("Préparation des corrections..."):

                    prompt_correction = f"""
Tu es un professeur expérimenté de mathématiques.

NIVEAU : {st.session_state.entrainement_niveau}
CHAPITRE : {st.session_state.entrainement_chapitre}

EXERCICES À CORRIGER :

{st.session_state.entrainement_exercices}

MISSION :

Corrige intégralement les trois exercices.

Pour chaque exercice, présente obligatoirement :

1. RAPPEL DE L'ÉNONCÉ
2. RAPPEL DE COURS
3. MÉTHODE DE RÉSOLUTION
4. RÉSOLUTION DÉTAILLÉE
5. RÉPONSE FINALE
6. VÉRIFICATION DU RÉSULTAT

Explique chaque étape et chaque calcul.

Vérifie rigoureusement les résultats.

Adapte les explications au niveau scolaire.

NOTATION :
Utilise exclusivement $...$ pour les formules
mathématiques.

Réponds en français.
"""

                    correction = _appeler_gemini(
                        prompt_correction,
                        contenu="Corrige intégralement les trois exercices."
                    )

                    if correction and correction.strip():

                        st.session_state.entrainement_correction = correction

                    else:
                        st.error("La correction n'a pas pu être générée.")

            except Exception as e:
                st.error(f"Erreur de correction : {e}")

        if st.session_state.entrainement_correction:

            st.success("✅ Les corrections sont disponibles.")

            st.markdown(
                st.session_state.entrainement_correction
            )
                      

       
                
        
# ============================================================
# INTERFACE
# ============================================================

# Cas 1 : Remboursé
if est_rembourse:
    st.error(t("access_revoked"))
    st.subheader(t("access_revoked_msg", email=email_eleve))
    st.write(t("access_revoked_sub"))
    st.stop()

# Cas 2 : Non payé
elif not est_abonne:

    if "free_question_used" not in st.session_state:
        st.session_state.free_question_used = False

    if "email_verifie" not in st.session_state:
        st.session_state.email_verifie = None

    if "ouvrir_generateur_sujet" not in st.session_state:
        st.session_state.ouvrir_generateur_sujet = False

    # Vérification du cookie
    if not st.session_state.free_question_used and cookie_manager is not None:
        try:
            cookie_val = cookie_manager.get(cookie="free_question_used")
            if cookie_val == "1":
                st.session_state.free_question_used = True
        except Exception:
            pass

    # Présentation
    st.markdown(
        f"<h1 style='text-align: center; color: #1E3A8A;'>{t('hero_title')}</h1>",
        unsafe_allow_html=True
    )

    st.markdown(
        f"<p style='text-align: center; font-size: 1.2em; color: #4B5563;'>{t('hero_subtitle')}</p>",
        unsafe_allow_html=True
    )

    st.write("---")

    # Fonction d'affichage de l'offre Premium
    def afficher_offre_premium():

        col1, col2, col3 = st.columns(3)

        with col1:
            st.markdown(f"**{t('feature1_title')}**")
            st.caption(t("feature1_desc"))

        with col2:
            st.markdown(f"**{t('feature2_title')}**")
            st.caption(t("feature2_desc"))

        with col3:
            st.markdown(f"**{t('feature3_title')}**")
            st.caption(t("feature3_desc"))

        st.write("---")

        st.markdown(
            f"""
            <div style="background-color: #F3F4F6;
            padding: 20px; border-radius: 10px;
            border-left: 5px solid #10B981;
            margin-bottom: 20px;">
                <h4 style="margin: 0; color: #111827;">
                    {t('offer_title')}
                </h4>
                <p style="font-size: 1.8em; font-weight: bold;
                margin: 10px 0; color: #10B981;">
                    {t('offer_price')}
                    <span style="font-size: 0.5em;
                    color: #6B7280; font-weight: normal;">
                        {t('offer_price_sub')}
                    </span>
                </p>
                <ul style="margin-bottom: 0;
                padding-left: 20px; color: #374151;">
                    <li>{t('offer_bullet1')}</li>
                    <li>{t('offer_bullet2')}</li>
                    <li>{t('offer_bullet3')}</li>
                    <li>{t('offer_bullet4')}</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )

        if st.button(
            t("button_pay"),
            use_container_width=True,
            type="primary",
            key="btn_pay"
        ):
            try:
                checkout_session = stripe.checkout.Session.create(
                    line_items=[
                        {'price': ID_PRIX_UNIQUE, 'quantity': 1}
                    ],
                    mode='payment',
                    success_url=f"{URL_APP}?session_id={{CHECKOUT_SESSION_ID}}",
                    cancel_url=URL_APP,
                )

                st.markdown(
                    f"### [{t('button_pay_link')}]({checkout_session.url})"
                )
                st.caption(t("stripe_secure"))

                st.markdown(
                    f"<p style='font-size: 0.8em; color: #9CA3AF; "
                    f"text-align: center; margin-top: 10px;'>"
                    f"{t('legal_notice')}</p>",
                    unsafe_allow_html=True
                )

            except Exception as e:
                st.error(t("stripe_error", error=str(e)))

        st.write("---")
        st.markdown(f"##### {t('testimonials_title')}")
        st.info(t("testimonial_text"))
 

    # Cas A : Une correction est déjà en cours
    if "etape_actuelle" in st.session_state:

        if st.session_state.get("correction_terminee"):
            afficher_recapitulatif_final("correction_gratuite.pdf")

            st.success(t("free_question_used"))
            st.markdown(t("free_question_used_msg"))

            afficher_offre_premium()

        else:
            afficher_coach_interactif(
                st.session_state["dernier_enonce"]
            )

    # Cas B : Question gratuite déjà utilisée
    elif st.session_state.free_question_used:

        st.success(t("free_question_used"))
        st.markdown(t("free_question_used_msg"))

        afficher_offre_premium()

    # Cas C : Première visite, demande d'email
    elif not st.session_state.email_verifie:

        st.info("Veuillez saisir votre adresse e-mail pour continuer.")

        email_saisi = st.text_input(
            t("email_label"),
            key="email_saisi"
        )

        if st.button(
            t("email_continue_btn"),
            type="primary",
            use_container_width=True,
            key="btn_email"
        ):

            email_clean = email_saisi.strip().lower()

            if not email_valide(email_clean):
                st.error(t("email_invalid"))

            elif email_deja_utilise(email_clean):
                st.error(t("email_already_used")) 

            else:
                st.session_state.email_verifie = email_clean
                st.session_state.ouvrir_generateur_sujet = False
                st.rerun()

    # Cas D : Email vérifié, accès gratuit
    else:

        st.success(t("email_verified"))

        # Outils gratuits après vérification de l'email
        afficher_exercices_entrainement()

        afficher_generateur_sujet()

        # Afficher la question gratuite si le générateur est fermé
        if not st.session_state.get("ouvrir_generateur_sujet", False):

            st.markdown(f"#### {t('question_step_title')}")

            st.info(t("free_question_remaining"))
            st.write("---")

           
            mode_exercice = st.radio(
                "Comment souhaitez-vous envoyer votre exercice ?",
                [
                    "✍️ Écrire une question",
                    "📸 Scanner une photo",
                    "📄 Importer un PDF"
                ],
                horizontal=True,
                key="mode_exercice_gratuit"
            )

            exercice_gratuit = ""
            fichiers_image = None
            fichier_pdf = None

            if mode_exercice == "✍️ Écrire une question":

                exercice_gratuit = st.text_area(
                    t("free_question_label"),
                    height=150,
                    key="free_question_input"
                )

            elif mode_exercice == "📸 Scanner une photo":

                fichiers_image = st.file_uploader(
                    "📸 Photographiez ou importez votre exercice",
                    type=["png", "jpg", "jpeg", "webp"],
                    accept_multiple_files=True,
                    key="photo_question_gratuite"
                )

            elif mode_exercice == "📄 Importer un PDF":

                fichier_pdf = st.file_uploader(
                    "📄 Importez votre sujet de mathématiques",
                    type=["pdf"],
                    key="pdf_question_gratuite"
                )

            if st.button(
                t("free_question_button"),
                type="primary",
                use_container_width=True,
                key="btn_free"
            ):

                if mode_exercice == "✍️ Écrire une question":
                    if not exercice_gratuit.strip():
                        st.warning(t("warning_empty"))
                        st.stop()

                    enonce_final = exercice_gratuit

                else:
                    if mode_exercice == "📸 Scanner une photo":
                        if not fichiers_image:
                            st.warning("Veuillez ajouter une photo.")
                            st.stop()

                    if mode_exercice == "📄 Importer un PDF":
                        if fichier_pdf is None:
                            st.warning("Veuillez sélectionner un PDF.")
                            st.stop()

                    try:
                        with st.spinner("Lecture de votre document..."):

                            enonce_final = extraire_enonce_fichier(
                                fichiers_image=fichiers_image,
                                fichier_pdf=fichier_pdf
                            )

                        if not enonce_final or not enonce_final.strip():
                            st.error("Impossible de lire le document.")
                            st.stop()

                    except Exception as e:
                        st.error(f"Erreur lors de la lecture : {e}")
                        st.stop()

                sauvegarder_email(
                    st.session_state.email_verifie
                )

                st.session_state.free_question_used = True

                if cookie_manager is not None:
                    try:
                        cookie_manager.set(
                            "free_question_used",
                            "1",
                            expires_at=datetime.datetime.now()
                            + datetime.timedelta(days=365)
                        )
                    except Exception:
                        pass

                initialiser_session_pedago(enonce_final)
                st.rerun()


      


# Cas 3 : Payé
else:
    st.markdown(
        f"<h1 style='text-align: center; color: #10B981;'>{t('premium_activated')}</h1>",
        unsafe_allow_html=True
    )

    st.success(t("premium_msg", email=email_eleve))

    if "etape_actuelle" not in st.session_state:
        exercice = st.text_area(
            t("textarea_label"),

            
            height=150,
            key="premium_input"
        )

        if st.button(
            t("button_correct"),
            type="primary",
            use_container_width=True,
            key="btn_correct"
        ):
            if not exercice.strip():
                st.warning(t("warning_empty"))
            else:
                initialiser_session_pedago(exercice)
                st.rerun()

    else:
        if st.session_state.get("correction_terminee"):
            afficher_recapitulatif_final("correction_coach_math.pdf")
        else:
            afficher_coach_interactif(
                st.session_state['dernier_enonce']
            )
