API_BASE = "http://127.0.0.1:8000"

import streamlit as st
import requests

st.title("公司私有文档 RAG 问答")

# 多文件上传：allow_multiple
uploaded_files = st.file_uploader(
    "上传 PDF / TXT / DOCX（可多选）",
    type=["pdf", "txt", "docx"],
    accept_multiple_files=True,       # 这行：允许一次选多个
)

if uploaded_files:
    if st.button("批量入库"):          # 这行：点按钮才触发
        total = 0
        for f in uploaded_files:       # 这行：逐个文件循环
            files = {"file": (f.name, f.getvalue())}       # 这行：包成 requests 格式
            r = requests.post(f"{API_BASE}/upload", files=files)  # 这行：POST /upload
            if r.status_code == 200:   # 这行：成功就累加块数
                total += r.json().get("chunks", 0)
            else:
                st.error(f"{f.name} 入库失败：{r.text}")     # 这行：失败显示原文
        st.success(f"入库完成，共 {total} 块")               # 这行：显示总块数

# 聊天历史
if "messages" not in st.session_state:
    st.session_state.messages = []

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.write(m["content"])

if prompt := st.chat_input("问点什么"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    r = requests.post(f"{API_BASE}/chat", json={"question": prompt})  # 这行：调 /chat
    reply = r.json().get("reply", "（后端没返回）")
    st.session_state.messages.append({"role": "assistant", "content": reply})
    with st.chat_message("assistant"):
        st.write(reply)