import streamlit as st
from google import genai
from google.genai import types

st.title("ExpertIA PDF")
rol = st.text_input("¿Cómo quieres que actúe?")
archivos = st.file_uploader("Sube tus PDF y fotos",
                            type=["pdf", "png", "jpg", "jpeg"],
                            accept_multiple_files=True)

if archivos:
    if sum(a.size for a in archivos) > 15_000_000:
        st.error("Entre todos pesan más de 15 MB. Quita alguno.")
        st.stop()
    st.success(f"Archivos cargados: {len(archivos)}")
    pregunta = st.chat_input("Pregunta sobre tus archivos")
    if pregunta:
        st.chat_message("user").write(pregunta)
        cliente = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
        partes = []
        for a in archivos:
            partes.append(f"Archivo: {a.name}")
            partes.append(types.Part.from_bytes(data=a.getvalue(),
                                                mime_type=a.type))
        reglas = (
            "Eres experto en el tema de los archivos. Responde en español. "
            "Di de cuál archivo sacas cada dato. Explica con ejemplos. "
            "Marca lo que sea 'fuera del documento'. No inventes. "
            f"Además, el usuario pide: {rol}"
        )
        with st.spinner("Pensando..."):
            respuesta = cliente.models.generate_content(
                model="gemini-3.8-flash",
                contents=partes + [pregunta],
                config=types.GenerateContentConfig(system_instruction=reglas),
            )
        st.chat_message("assistant").write(respuesta.text)
