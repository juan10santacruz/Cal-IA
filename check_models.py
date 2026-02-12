import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    print("Error: No se encontró GOOGLE_API_KEY en .env")
else:
    try:
        genai.configure(api_key=api_key)
        print("Modelos disponibles que soportan generateContent:")
        found = False
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
                found = True
        if not found:
            print("No se encontraron modelos compatibles.")
    except Exception as e:
        print(f"Error al listar modelos: {e}")
