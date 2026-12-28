import streamlit as st
from google import genai
from google.genai import types

st.title("ExpertIA PDF")
rol = st.text_input("¿Cómo quieres que actúe?")
archivo = st.file_uploader("Sube un PDF o una foto",
                           type=["pdf", "png", "jpg", "jpeg"])

if archivo:
    st.success("Archivo cargado")
    pregunta = st.chat_input("Pregunta sobre tu archivo")
    if pregunta:
        st.chat_message("user").write(pregunta)
        cliente = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        parte = types.Part.from_bytes(data=archivo.getvalue(),
                                      mime_type=archivo.type)
        with st.spinner("Pensando..."):
            respuesta = cliente.models.generate_content(
                model="gemini-3.8-flash",
                contents=[parte, pregunta],
                config=types.GenerateContentConfig(
                    system_instruction="Eres experto en el tema del archivo. "
"Identifica la especialidad y responde como un profesional. "
"Responde en español. Básate primero en el archivo. "
"Desarrolla y explica las ideas con ejemplos. "
"Si añades conocimiento general, márcalo como 'fuera del documento'. "
"Si no sabes algo, dilo y no lo inventes. "
f"Además, el usuario pide: {rol}"),
            )
        st.chat_message("assistant").write(respuesta.text)
