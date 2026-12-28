import streamlit as st
from pypdf import PdfReader

st.title("ExpertIA PDF")
archivo = st.file_uploader("Sube tu PDF", type="pdf")

if archivo:
    lector = PdfReader(archivo)
    texto = "\n".join(p.extract_text() or "" for p in lector.pages)
    st.success(f"Leí {len(lector.pages)} páginas")
    st.text_area("Vista previa", texto[:2000], height=300)
