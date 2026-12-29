import time
import streamlit as st
from google import genai
from google.genai import types

s = st.session_state
if "chats" not in s:
    s.chats = {"Chat 1": []}
    s.actual = "Chat 1"

def nuevo():
    s.actual = f"Chat {len(s.chats) + 1}"
    s.chats[s.actual] = []

st.sidebar.button("➕ Nueva conversación", on_click=nuevo)
st.sidebar.radio("Conversaciones", list(s.chats), key="actual")

st.title("ExpertIA PDF")
rol = st.text_input("¿Cómo quieres que actúe?")
chat = s.chats[s.actual]

for m in chat:
    with st.chat_message(m["quien"]):
        st.write(m["texto"])
        for f in m["archivos"]:
            st.caption(f"📎 {f.name}")

envio = st.chat_input("Escribe o adjunta archivos",
                      accept_file="multiple",
                      file_type=["pdf", "png", "jpg", "jpeg"])
if envio:
    texto = envio.text or "Analiza estos archivos"
    yo = {"quien": "user", "texto": texto, "archivos": envio.files}
    todo = chat + [yo]
    if sum(f.size for m in todo for f in m["archivos"]) > 15_000_000:
        st.error("Este chat pasa de 15 MB. Abre una conversación nueva.")
        st.stop()
    st.chat_message("user").write(texto)
    try:
        with st.spinner("Pensando..."):
            historial = []
            for m in todo:
                partes = [types.Part.from_bytes(data=f.getvalue(),
                                                mime_type=f.type)
                          for f in m["archivos"]]
                partes.append(types.Part.from_text(text=m["texto"]))
                quien = "user" if m["quien"] == "user" else "model"
                historial.append(types.Content(role=quien, parts=partes))
            cliente = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
            config = types.GenerateContentConfig(
                system_instruction="Eres experto en los archivos. "
                f"Responde en español y no inventes. {rol}")
            modelos = ["gemini-3.5-flash-lite",
                       "gemini-3.8-flash",
                       "gemini-3.1-flash-lite"]
            for modelo in modelos:
                try:
                    r = cliente.models.generate_content(
                        model=modelo, contents=historial, config=config)
                    break
                except Exception:
                    if modelo == modelos[-1]:
                        raise
                    time.sleep(3)
        chat += [yo, {"quien": "assistant", "texto": r.text, "archivos": []}]
        st.rerun()
    except Exception as e:
        st.error(f"Error: {e}")
