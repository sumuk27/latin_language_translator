import streamlit as st
from PIL import Image
from pipeline import process_text
from ocr import image_to_text
from chat import ask_ai, translate

st.title("Indian Language AI")

choice = st.radio("Input type", ["Text", "Image"])

text = ""
if choice == "Text":
    text = st.text_area("Type or paste text here")
else:
    file = st.file_uploader("Upload an image", type=["png", "jpg", "jpeg"])
    if file:
        img = Image.open(file)
        st.image(img)
        img.save("temp_upload.png")
        text = image_to_text("temp_upload.png")

if text:
    result = process_text(text)
    st.subheader("Extracted text")
    st.write(result["text"])
    st.subheader("Scripts found")
    st.write(result["scripts"])
    st.subheader("Language")
    st.write(result["language"])
if text:
    st.divider()
    st.subheader("Translate")
    target = st.selectbox("Translate to", ["English", "Telugu", "Kannada", "Tamil", "Malayalam"])
    if st.button("Translate"):
        with st.spinner("Translating..."):
            st.write(translate(text, target))
reply_lang = st.sidebar.selectbox(
    "Reply language",
    ["Same as my message", "English", "Telugu", "Kannada", "Tamil", "Malayalam"],
)

st.divider()
st.subheader("Ask the AI")

if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

question = st.chat_input("Ask a question...")
if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    answer = ask_ai(question, text, reply_lang)
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)