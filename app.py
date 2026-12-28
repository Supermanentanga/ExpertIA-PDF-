import streamlit as st
from google import genai
from google.genai import types

st.markdown("""
<style>
[data-testid="stFileUploaderDropzone"] button * {display: none;}
[data-testid="stFileUploaderDropzone"] button::after {content: "⬆ Subir";}
[data-testid="stFileUploaderDropzoneInstructions"] {display: none;}
</style>
""", unsafe_allow_html=True)

st.title("ExpertIA PDF")
archivo = st.file_uploader("Sube un PDF o una foto",
                           type=["pdf", "png", "jpg", "jpeg"])

if archivo:
    if archivo.size > 15_000_000:
        st.error("El archivo es muy grande (máximo 15 MB).")
        st.stop()
    if archivo.type.startswith("image"):
        st.image(archivo)
    st.success("Archivo cargado")

    pregunta = st.chat_input("Pregunta sobre tu archivo")
    if pregunta:
        st.chat_message("user").write(pregunta)
        cliente = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        reglas = (
            "Eres experto en el tema del archivo. Responde en español, "
            "con ejemplos. No inventes y avisa cuando agregues "
            "información que no está en el archivo."
        )
        parte = types.Part.from_bytes(data=archivo.getvalue(),
                                      mime_type=archivo.type)
        with st.spinner("Pensando..."):
            respuesta = cliente.models.generate_content(
                model="gemini-3.8-flash",
                contents=[parte, pregunta],
                config=types.GenerateContentConfig(system_instruction=reglas),
            )
        st.chat_message("assistant").write(respuesta.text)
