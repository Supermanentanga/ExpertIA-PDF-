import streamlit as st
from google import genai
from google.genai import types

st.title("ExpertIA PDF")
rol = st.text_input("¿Cómo quieres que actúe?")
archivos = st.file_uploader("Sube tus PDF y fotos",
                            type=["pdf", "png", "jpg", "jpeg"],
                            accept_multiple_files=True)

if "chat" not in st.session_state:
    st.session_state.chat = []
for quien, texto in st.session_state.chat:
    st.chat_message(quien).write(texto)

pregunta = st.chat_input("Escribe tu pregunta")
if pregunta:
    st.chat_message("user").write(pregunta)
    if not archivos:
        st.warning("Primero sube tus archivos.")
        st.stop()
    try:
        with st.spinner("Pensando..."):
            cliente = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
            partes = [types.Part.from_bytes(data=a.getvalue(),
                                            mime_type=a.type)
                      for a in archivos]
            r = cliente.models.generate_content(
                model="gemini-3.8-flash",
                contents=partes + [pregunta],
                config=types.GenerateContentConfig(
                    system_instruction="Eres experto en los archivos. "
                    f"Responde en español y no inventes. {rol}"),
            )
        st.session_state.chat += [("user", pregunta), ("assistant", r.text)]
        st.chat_message("assistant").write(r.text)
    except Exception as e:
        st.error(f"Error: {e}")
