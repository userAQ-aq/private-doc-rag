# ============ 顶部常量，方便改 ============
DEEPSEEK_API_KEY = "你的deepseek有效api_key"          # ← 本地跑填真key，传GitHub前换回占位符
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
ZHIPU_API_KEY = "你的智谱有效api_key"             # ← 同上
CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "docs"
CHUNK_SIZE = 300
CHUNK_OVERLAP = 50
TOP_K = 2

import os
from langchain_community.document_loaders import PyPDFLoader, TextLoader, Docx2txtLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import ZhipuAIEmbeddings
from openai import OpenAI

llm_client = OpenAI(api_key=DEEPSEEK_API_KEY, base_url=DEEPSEEK_BASE_URL)
# 这行：创建 DeepSeek 对话客户端

embeddings = ZhipuAIEmbeddings(api_key=ZHIPU_API_KEY)
# 这行：创建智谱 Embedding 客户端，负责文字转向量

def load_docs(file_path: str):
    """按后缀选加载器：PDF / TXT / DOCX。"""
    lower = file_path.lower()
    if lower.endswith(".pdf"):
        loader = PyPDFLoader(file_path)               # 这行：PDF 加载器
    elif lower.endswith(".docx"):
        loader = Docx2txtLoader(file_path)            # 这行：Word(.docx) 加载器
    else:
        loader = TextLoader(file_path, encoding="utf-8")  # 这行：TXT 加载器
    return loader.load()                              # 这行：读文件，返回 Document 列表

def split_docs(docs):
    """切块，块间重叠，防止断句丢上下文。"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )
    return splitter.split_documents(docs)             # 这行：返回小块列表

def build_vector_store(chunks):
    """把小块存进 Chroma，已存在就追加。"""
    return Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_PATH,
        collection_name=COLLECTION_NAME,
    )

def ingest_file(file_path: str):
    """单文件入库：读→切→存。返回块数。"""
    docs = load_docs(file_path)        # 这行：读
    chunks = split_docs(docs)          # 这行：切
    build_vector_store(chunks)         # 这行：存
    return len(chunks)                 # 这行：返回块数

def retrieve(question: str):
    """从向量库检索最相关 TOP_K 块。"""
    store = Chroma(
        persist_directory=CHROMA_PATH,
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
    )
    return store.similarity_search(question, k=TOP_K)  # 这行：拿问题检索，返回 k 块

def answer(question: str) -> str:
    """检索 + 拼 context + DeepSeek 回答。"""
    hits = retrieve(question)                             # 这行：先检索
    context = "\n\n".join([d.page_content for d in hits]) # 这行：命中块拼成上下文
    messages = [
        {"role": "system", "content": "你是基于文档回答的助手。只根据资料回答，资料没有就说不知道。\n\n资料：\n" + context},
        {"role": "user", "content": question},
    ]
    resp = llm_client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
    )
    return resp.choices[0].message.content                # 这行：取回答文本