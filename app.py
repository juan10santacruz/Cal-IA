import streamlit as st
import google.generativeai as genai
from PIL import Image
import os
from dotenv import load_dotenv
import json
from streamlit_paste_button import paste_image_button
import io

# Cargar variables de entorno si existen
load_dotenv()

# Configuración de la página
st.set_page_config(page_title="Contador de Calorías AI", page_icon="🍎", layout="centered")

st.title("🍎 Contador de Calorías AI")
st.markdown("""
Sube una foto de tu comida y la Inteligencia Artificial identificará los alimentos y calculará los macronutrientes por ti.
""")

# Función para obtener modelos disponibles
@st.cache_data
def get_available_models(api_key):
    try:
        genai.configure(api_key=api_key)
        models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                models.append(m.name)
        return models
    except:
        return ["models/gemini-2.0-flash-lite-preview-02-05", "models/gemini-flash-latest"]

# Configuración de la API en la barra lateral
with st.sidebar:
    st.header("Configuración")
    
    # Intentar obtener la API Key de las variables de entorno
    env_api_key = os.getenv("GOOGLE_API_KEY", "")
    
    api_key = st.text_input("Ingresa tu API Key de Google Gemini", value=env_api_key, type="password")
    st.markdown("[Obtén tu API Key gratis aquí](https://aistudio.google.com/app/apikey)")
    
    # Selector de Modelo
    model_options = ["models/gemini-2.0-flash-lite-preview-02-05", "models/gemini-flash-latest", "models/gemini-2.0-flash"]
    if api_key:
        available = get_available_models(api_key)
        if available:
            model_options = available
            
    selected_model = st.selectbox(
        "Selecciona el Modelo de IA",
        options=model_options,
        index=0 if "models/gemini-2.0-flash-lite-preview-02-05" in model_options else 0
    )
    
    st.divider()
    st.markdown("### ¿Cómo funciona?")
    st.markdown("1. Sube una foto de tu plato.")
    st.markdown("2. La IA analizará los ingredientes.")
    st.markdown("3. Obtendrás un estimado de calorías y macros.")

# Función para analizar la imagen
def analyze_image(image, api_key, model_name, user_description=""):
    try:
        genai.configure(api_key=api_key)
        # Usando el modelo seleccionado
        model = genai.GenerativeModel(model_name)
        
        prompt = f"""
        Actúa como un nutricionista experto. Analiza la imagen de comida proporcionada.
        
        Información adicional del usuario: "{user_description}"
        
        Instrucciones:
        1. Identifica cada alimento presente en el plato, utilizando la imagen y la información del usuario como guía.
        2. Si el usuario proporcionó cantidades o detalles específicos, úsalos para mejorar la precisión del cálculo.
        3. Estima el tamaño de las porciones y calcula el contenido nutricional.
        
        Debes responder EXCLUSIVAMENTE con un objeto JSON válido con la siguiente estructura, sin texto adicional ni bloques de código markdown:
        
        {{
            "alimentos_identificados": ["nombre_alimento_1", "nombre_alimento_2"],
            "analisis_detallado": [
                {{
                    "nombre": "Nombre del alimento",
                    "porcion_estimada": "Ej: 150g o 1 taza",
                    "calorias": 0,
                    "proteinas_g": 0,
                    "carbohidratos_g": 0,
                    "grasas_g": 0
                }}
            ],
            "total_nutricional": {{
                "calorias": 0,
                "proteinas_g": 0,
                "carbohidratos_g": 0,
                "grasas_g": 0
            }},
            "consejo_breve": "Un consejo corto sobre esta comida"
        }}
        """
        
        response = model.generate_content([prompt, image])
        
        # Limpiar la respuesta por si incluye bloques de código
        text_response = response.text.replace('```json', '').replace('```', '').strip()
        
        return json.loads(text_response)
    except Exception as e:
        st.error(f"Error al analizar la imagen: {str(e)}")
        return None

# Interfaz principal
st.write("### 📸 Sube o Pega tu Comida")

# Crear pestañas para subir o pegar
tab1, tab2 = st.tabs(["📁 Subir Archivo", "📋 Pegar del Portapapeles"])

image = None

with tab1:
    uploaded_file = st.file_uploader("Elige una foto de tu comida...", type=["jpg", "jpeg", "png"])
    if uploaded_file is not None:
        image = Image.open(uploaded_file)

with tab2:
    st.write("Presiona el botón de abajo y luego presiona Ctrl+V (o Cmd+V en Mac) en la ventana que aparece.")
    paste_result = paste_image_button(
        label="📋 Haz clic aquí para pegar imagen",
        background_color="#FF4B4B",
        hover_background_color="#FF7676",
        errors="ignore"
    )
    if paste_result.image_data is not None:
        image = paste_result.image_data

if image is not None:
    st.image(image, caption='Tu comida para analizar', use_container_width=True)
    
    st.write("### 📝 Describe tu comida (Opcional)")
    user_description = st.text_area(
        "Añade detalles para mejorar la precisión:",
        placeholder="Ej: Son 200g de pechuga de pollo, el arroz es integral, use aceite de oliva...",
        help="La IA usará esta información junto con la foto para calcular mejor las calorías."
    )
    
    analyze_button = st.button("🔍 Analizar Información Nutricional", type="primary")
    
    if analyze_button:
        if not api_key:
            st.warning("⚠️ Por favor ingresa tu API Key en la barra lateral para continuar.")
        else:
            with st.spinner('Analizando tu comida... esto puede tomar unos segundos...'):
                result = analyze_image(image, api_key, selected_model, user_description)
                
                if result:
                    st.success("¡Análisis completado!")
                    
                    # Mostrar resumen total en tarjetas métricas
                    st.subheader("📊 Resumen Total")
                    col1, col2, col3, col4 = st.columns(4)
                    
                    totals = result.get("total_nutricional", {})
                    
                    col1.metric("Calorías", f"{totals.get('calorias', 0)} kcal")
                    col2.metric("Proteínas", f"{totals.get('proteinas_g', 0)} g")
                    col3.metric("Carbos", f"{totals.get('carbohidratos_g', 0)} g")
                    col4.metric("Grasas", f"{totals.get('grasas_g', 0)} g")
                    
                    st.divider()
                    
                    # Mostrar desglose
                    st.subheader("📝 Desglose por Alimento")
                    for item in result.get("analisis_detallado", []):
                        with st.expander(f"🍽️ {item.get('nombre')} ({item.get('porcion_estimada')})"):
                            c1, c2, c3, c4 = st.columns(4)
                            c1.write(f"**Cal:** {item.get('calorias')}")
                            c2.write(f"**Prot:** {item.get('proteinas_g')}g")
                            c3.write(f"**Carb:** {item.get('carbohidratos_g')}g")
                            c4.write(f"**Gras:** {item.get('grasas_g')}g")
                    
                    if result.get("consejo_breve"):
                        st.info(f"💡 **Consejo:** {result.get('consejo_breve')}")

else:
    st.info("👆 Sube una foto para comenzar.")
