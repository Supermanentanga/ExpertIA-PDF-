import streamlit as st
from google import genai
from google.genai import types

st.title("ExpertIA PDF")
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
                    "Responde en español y no inventes."),
            )
        st.chat_message("assistant").write(respuesta.text)
