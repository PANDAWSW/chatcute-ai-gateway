# ChatCute AI Gateway 🐾✨

> 🌟 轻量化高并发多轮 AI 聊天网关，内置记忆、会打字的 AI 可爱陪聊~

---

## 📋 项目简介

**ChatCute AI Gateway** 是一个面向多轮对话应用场景设计的高效开源 AI 聊天网关，具备上下文记忆流能力与流畅的实时对话体验。  
项目采用 Python 的 FastAPI 异步框架开发，内嵌响应式可爱 UI，无需繁杂前端技术栈即可本地体验自然对话机器人。  
底层对接 [DeepSeek](https://deepseek.com) 大模型 API，所有对话状态持久化存储于 SQLite，保障连续会话体验。（好吧，我知道大家想说，要用DeepSeek的话为什么我不去官网？确实，其实一开始我是想接gemini的，毕竟国内访问google还是相对比较麻烦，但是服务器在阿里云，所以就拿DeepSeek来练手了）

---

## 🚀 核心特性

- 💡 **异步高并发**  
  基于 FastAPI 的异步、非阻塞架构，轻松支撑大量即时会话，无惧高并发访问压力。

- 📡 **流式 SSE 输出**  
  原生支持 Server-Sent Events (SSE)，实时推送 AI 回复，让“打字机”对话流畅可见，交互沉浸感强。

- 🗂️ **对话持久化记忆**  
  内置 SQLite 本地数据库，完整保存和恢复多轮对话历史，轻量高效，即装即用。

- 🛠️ **极简可爱 UI**  
  采用原生 HTML+JS 响应式实现，去繁从简，无大型前端框架依赖，一行命令本地体验。

- 🤖 **对接 DeepSeek API**  
  默认使用 DeepSeek 高性能大模型，提供自然流畅的中文/英文双语对话能力。

---

## ⚡ 快速启动指南

1. **克隆源码**
    ```bash
    git clone https://github.com/yourname/chatcute-ai-gateway.git
    cd chatcute-ai-gateway
    ```

2. **创建 Python 虚拟环境**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # Windows 下为 venv\Scripts\activate
    ```

3. **安装依赖**
    ```bash
    pip install -r requirements.txt
    ```

4. **配置 API Key**
    - 在项目根目录下新建 `.env` 文件，内容如下（请将 `YOUR_DEEPSEEK_API_KEY` 替换为你的真实密钥）：
        ```
        DEEPSEEK_API_KEY=YOUR_DEEPSEEK_API_KEY
        ```

5. **启动服务（推荐 0.0.0.0:8888 端口）**
    ```bash
    uvicorn main:app --host 0.0.0.0 --port 8888
    ```

6. **本地访问聊天 UI**
    - 打开浏览器访问 [http://localhost:8888/](http://localhost:8888/)

---

## 🖼️ 项目截图

![UI预览](./static/preview.png)

---

## 📝 鸣谢与说明

- 灵感 & 技术致敬： [FastAPI](https://fastapi.tiangolo.com/)、[DeepSeek](https://deepseek.com/)

---

> ❤️ **ChatCute 让 AI 聊天变得轻松、可爱、高效！欢迎 Star & Fork，您的支持就是我前进的动力！**