# 公司私有文档 RAG 问答系统

基于本地私有文档（PDF / TXT / DOCX）的检索增强问答系统。

## 功能
- 支持多文件上传：PDF / TXT / DOCX
- 文本切分（chunk_size=300, overlap=50）后存入 Chroma 向量库
- 问题检索 Top-2 相关片段，拼接上下文交给 DeepSeek 回答
- FastAPI 提供 /upload 和 /chat 接口，Streamlit 前端演示

## 技术栈
Python / FastAPI / Streamlit / Chroma / 智谱 Embedding / DeepSeek

## 架构流程
上传文件 → 解析 → 切块 → 向量化入库 → 检索 → 拼 context → LLM 回答

## 运行方式
1. 安装依赖：`pip install -r requirements.txt`
2. 配置环境变量 `DEEPSEEK_API_KEY`、`ZHIPU_API_KEY`
3. 启动后端：`python main_api.py`
4. 启动前端：`streamlit run app_streamlit.py`
5. 浏览器打开 `http://localhost:8501`

> 本项目不包含任何真实 API Key。

## 演示截图
![演示1](demo1.png)
![演示2](demo2.png)
![演示3](demo3.png)