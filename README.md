# 🚀 Blog Writing & Planning Agent

![UI Preview](./advanced_ui_verification_1775805172944.png)

A state-of-the-art, **Multi-Agent Planning and Generation System** built on **LangGraph** and **Streamlit**. Designed to automate the end-to-end creation of high-quality, deeply researched, and visually rich technical blog posts. 

At its core, this is a **Planning Agent**: it doesn't just write blindly. It features an Orchestrator node that deeply analyzes the topic, researches context, and develops a strict, multi-step execution plan before delegating sub-tasks to specialized parallel worker agents.

---

## ✨ Enterprise-Grade Features

*   **🧠 LangGraph Multi-Agent Workflows**: Employs a robust directed acyclic graph (DAG) structure to route execution through specialized AI agents (Router, Researcher, Orchestrator, Writer, and Editor).
*   **⚡ Blazing Fast Text Generation**: Powered by **Groq** (`llama-3.3-70b-versatile`). Generates extensive 3000+ word technical blogs in under 60 seconds with sophisticated parallel worker execution.
*   **🎨 Seamless Generative Imagery**: Automatically determines visual needs, generates highly contextual prompts, and renders in-line markdown images using the **HuggingFace Inference API** (`stabilityai/stable-diffusion-xl-base-1.0`).
*   **🌐 Real-Time RAG / Web Research**: Integrates **Tavily Search** to augment generation with live internet data, ensuring facts, trends, and tutorials are current and accurate.
*   **💎 Advanced UI/UX**: An immersive Streamlit frontend featuring particle animations, interactive UI timelines, glowing glassmorphic cards, and real-time streaming feedback loops.

---

## 🏗️ System Architecture

The core logic is modeled as a state machine where discrete nodes represent distinct "agents" triggering LLM sequences.

```mermaid
graph TD
    A[User Input] --> B[Router Node]
    B -->|Needs Fact-Checking| C[Research Node - Tavily]
    B -->|Closed Book| D[Orchestrator Node]
    C --> D
    
    D -->|Creates 3-5 sub-tasks| E((Fan-Out))
    
    E --> F1[Worker Agent 1]
    E --> F2[Worker Agent 2]
    E --> F3[Worker Agent 3]
    
    F1 --> G((Fan-In))
    F2 --> G
    F3 --> G
    
    G --> H[Reducer Subgraph]
    
    subgraph Reducer [Editor & Vision Pipeline]
        I[Merge Content] --> J[Decide Image Placements]
        J --> K[Generate & Save Images - SDXL]
    end
    
    H --> I
    K --> L[Final Markdown Output]
```

### Module Breakdown:
1.  **Router**: Analyzes the topic complexity and decides if it requires external context (Search) or if the model can answer from its weights.
2.  **Researcher**: Autonomously formulates search queries, extracts snippets using Tavily, and returns a verified "Evidence Pack".
3.  **Orchestrator**: Acts as the project manager. Takes the topic and evidence, creating a highly structured Outline consisting of self-contained writing tasks.
4.  **Workers (Parallel)**: Independent sub-agents that are spun up dynamically. Each worker focuses solely on writing its assigned task, ensuring high depth without losing context.
5.  **Reducer (Editor)**: Merges the parallel outputs. It contains a sub-graph that uses the LLM to strategically place image placeholders, writes prompts for the placeholders, generates the image bytes via HuggingFace, saves them to disk, and embeds the relative links in the Markdown.

---

## 🛠️ Tech Stack & Requirements

| Layer | Technology | Purpose |
|-------|------------|---------|
| **Core Framework** | `LangGraph` & `LangChain` | State management and agent compilation |
| **Frontend** | `Streamlit` & HTML/CSS | Glassmorphism UI and streaming data handling |
| **Language Model** | `ChatGroq` (`llama-3.3-70b-versatile`) | Instantaneous text reasoning and task routing |
| **Image Model** | `huggingface_hub` (`SDXL 1.0`) | High-fidelity image synthesis |
| **Search Engine** | `Tavily API` | Low-latency Web Research and RAG |

### API Keys Required
You must acquire the following free-tier API keys:
*   [Groq API Key](https://console.groq.com)
*   [HuggingFace Access Token](https://huggingface.co/settings/tokens) 
*   [Tavily Search API Key](https://tavily.com/) *(Optional but recommended)*

---

## 🚀 Installation & Local Environment

**1. Clone the repository**
```bash
git clone https://github.com/your-username/blog-writing-agent.git
cd blog-writing-agent
```

**2. Virtual Environment Setup**
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```

**3. Install Dependencies**
```bash
pip install -r requirements.txt
```
*(If you do not have a `requirements.txt`, install the packages manually: `pip install streamlit langchain-groq langgraph pydantic huggingface_hub python-dotenv tavily-python pandas`)*

**4. Configure Environment Variables**
Create a `.env` file in the root of the project to securely inject your keys:
```env
GROQ_API_KEY="gsk_"
Hugging_Face_API_KEY="hf_"
TAVILY_API_KEY="tvly-"
```

---

## 🖥️ Usage

Run the Streamlit server from your terminal:

```bash
streamlit run bwa_frontend.py
```

1. Access the application at **`http://localhost:8502`**.
2. Examine the elegant left-hand sidebar to enter your desired blog **Topic**.
3. Toggle the **Web Research** parameter if dealing with current events.
4. Hit **Generate Blog** and watch the real-time event stream compile your comprehensive markdown document!
5. The final output is automatically saved locally as a `.md` file, complete with `/images` embedded.

---

## 📂 Codebase Overview

*   `bwa_frontend.py` — **UI/UX Layer**: Handles the complex CSS injection for glassmorphism, Streamlit component rendering, and asynchronous generator consumption to draw the progress timeline.
*   `bwa_backend.py` — **AI Engine**: Defines the Pydantic schemas enforcing output structure, the Chat models, tools, and compiling of the `StateGraph` object. 

---

## 🤝 Contributing & Extension

The modularity of LangGraph allows for easy extension. Consider contributing by:
*   Adding an **SEO Analyzer Node** prior to final output.
*   Replacing `SDXL` with another visual model like Midjourney (via external API) or open-source equivalents locally.
*   Adding a node for **Auto-Publishing** to WordPress or Medium.

---
*Built with ❤️ utilizing the power of modern LLMs.*
