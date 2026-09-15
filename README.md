# AI GitHub Repository Analyzer

> Analyze, understand and explore any public GitHub repository with AI.

A full-stack web application that performs deep analysis of public GitHub repositories — including code structure analysis, language detection, dependency mapping, quality scoring, and AI-powered insights with RAG-based chat.

---

## 🎯 Overview

Enter any public GitHub repository URL, and the AI GitHub Repository Analyzer will:

1. **Fetch repository metadata** from the GitHub API (stars, forks, description, etc.)
2. **Clone and scan** the repository's file structure
3. **Detect programming languages** and calculate distribution
4. **Analyze Python code** using AST (functions, classes, imports, complexity)
5. **Extract dependencies** from requirements.txt, pyproject.toml, package.json, etc.
6. **Score code quality** (0-100) based on complexity, documentation, and issues
7. **Generate AI project overview** and architecture explanation
8. **Enable AI-powered chat** with the codebase using RAG (FAISS + embeddings)

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📊 Repository Statistics | Total files, LOC, functions, classes, imports |
| 🌐 Language Detection | Pie chart with language distribution |
| 🗂️ Project Structure | Interactive tree view of the file structure |
| 🔬 Python AST Analysis | Functions, classes, async, decorators, complexity |
| 📦 Dependency Analysis | Parse requirements.txt, pyproject.toml, package.json |
| ✅ Code Quality Score | 0-100 score with categorized issues (HIGH/MEDIUM/LOW) |
| 🤖 AI Project Overview | AI-generated explanation of what the project does |
| 🏗️ Architecture Explanation | AI-inferred architecture with ASCII diagrams |
| 📄 File Explanation | Select any file and get an AI explanation |
| 💬 RAG Chat | Ask questions about the codebase with context retrieval |

---

## 🏗️ Architecture

```
User Browser
    ↓
Streamlit Frontend (port 8501)
    ↓ HTTP
FastAPI Backend (port 8000)
    ├── GitHub REST API (metadata)
    ├── Git Clone (temp directory)
    ├── Python AST (code analysis)
    ├── Radon (complexity metrics)
    ├── FAISS (vector search)
    ├── sentence-transformers (embeddings)
    ├── OpenAI API (AI insights + chat)
    └── SQLite (analysis cache)
```

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, FastAPI, Pydantic |
| Frontend | Streamlit, Plotly |
| Code Analysis | Python AST, Radon |
| AI/LLM | OpenAI API (GPT-4o-mini) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| Vector Search | FAISS |
| Database | SQLite |
| Deployment | Docker, Docker Compose |

---

## 📁 Project Structure

```
ai-github-analyzer/
├── backend/
│   ├── main.py                    # FastAPI entry point
│   ├── config.py                  # Settings from .env
│   ├── routes/
│   │   ├── repository.py         # /api/repository/* endpoints
│   │   └── chat.py               # /api/chat endpoint
│   ├── schemas/
│   │   └── repository.py         # Pydantic models
│   └── services/
│       ├── github_service.py     # GitHub API + cloning
│       ├── repository_scanner.py # File scanning
│       ├── code_analyzer.py      # AST analysis orchestrator
│       ├── dependency_analyzer.py # Dependency parsing
│       ├── ai_service.py         # OpenAI integrations
│       └── rag_service.py        # FAISS + RAG chat
├── analyzer/
│   ├── ast_analyzer.py           # Python AST visitor
│   ├── metrics.py                # Quality scoring
│   └── file_detector.py          # Language detection
├── frontend/
│   └── app.py                    # Streamlit dashboard
├── tests/
│   ├── test_url_validation.py
│   ├── test_ast_analyzer.py
│   ├── test_dependency_analyzer.py
│   ├── test_language_detection.py
│   └── test_code_metrics.py
├── data/                         # Runtime data (gitignored)
├── .env.example                  # Environment template
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

---

## 📦 Installation

### Prerequisites

- Python 3.10+
- Git
- OpenAI API key (for AI features)

### Setup

```bash
# Clone this repository
git clone https://github.com/your-username/ai-github-analyzer.git
cd ai-github-analyzer

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create data directory
mkdir data
```

---

## 🔐 Environment Variables

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes (for AI features) | OpenAI API key |
| `GITHUB_TOKEN` | No | GitHub personal access token (increases rate limits) |
| `OPENAI_MODEL` | No | Model to use (default: `gpt-4o-mini`) |
| `BACKEND_URL` | No | Backend URL (default: `http://localhost:8000`) |
| `MAX_REPO_SIZE_MB` | No | Max repo size to analyze (default: `500`) |

---

## 🚀 Running Locally

### Start the backend

```bash
# From the project root
uvicorn backend.main:app --reload --port 8000
```

### Start the frontend (in a new terminal)

```bash
streamlit run frontend/app.py
```

### Open in browser

Navigate to `http://localhost:8501`

---

## 🐳 Docker Setup

### Using Docker Compose (recommended)

```bash
# Build and start both services
docker-compose up --build

# Access the application
# Frontend: http://localhost:8501
# Backend API: http://localhost:8000/docs
```

### Using Docker directly

```bash
# Build
docker build -t ai-github-analyzer .

# Run
docker run -p 8501:8501 -p 8000:8000 --env-file .env ai-github-analyzer
```

---

## 🎮 Example Usage

1. Open `http://localhost:8501`
2. Enter a GitHub URL: `https://github.com/BistNaveenSingh/AskDoc-AI`
3. Click **Analyze Repository**
4. Explore the 7 dashboard tabs:
   - **Overview** — Stats, language chart, repo details
   - **Structure** — File tree visualization
   - **Code Analysis** — Functions, classes, complexity
   - **Dependencies** — Detected packages
   - **Code Quality** — Score + categorized issues
   - **AI Insights** — Project overview + architecture
   - **Ask AI** — Chat with the codebase

---

## 📸 Screenshots

*Coming soon — run the application to see the dashboard!*

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `POST` | `/api/repository/analyze` | Analyze a repository |
| `GET` | `/api/repository/{owner}/{repo}` | Get cached analysis |
| `GET` | `/api/repository/{owner}/{repo}/statistics` | Get statistics |
| `POST` | `/api/chat` | Chat with a repository |
| `POST` | `/api/explain-file` | Get AI file explanation |

Full interactive docs: `http://localhost:8000/docs` (Swagger UI)

---

## 🧪 Running Tests

```bash
python -m pytest tests/ -v
```

---

## ☁️ AWS EC2 Deployment

```bash
# SSH into your EC2 instance
ssh -i your-key.pem ec2-user@your-instance-ip

# Install Docker
sudo yum update -y
sudo yum install -y docker
sudo service docker start
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone and deploy
git clone https://github.com/your-username/ai-github-analyzer.git
cd ai-github-analyzer
cp .env.example .env
# Edit .env with your API keys
nano .env

# Start the application
docker-compose up -d

# Open port 8501 in your security group
# Access: http://your-instance-ip:8501
```

---

## 🔮 Future Improvements

- PostgreSQL for persistent storage
- User authentication and analysis history
- Support for private repositories
- Multi-language AST analysis (JavaScript, Java, Go)
- Repository comparison feature
- Webhook-based automatic re-analysis
- Caching layer with Redis
- Export analysis as PDF report
- CI/CD pipeline quality integration

---

## ⚠️ Limitations

- Only Python files receive full AST analysis
- Repositories over 500MB are rejected by default
- AI features require an OpenAI API key
- Rate-limited by GitHub API (60 req/hr without token)
- FAISS index is in-memory (lost on restart)
- No support for private repositories without a token

---

## 👤 Author

Built as a capstone project demonstrating full-stack Python development, code analysis, and AI/RAG integration.

---

## 📄 License

MIT License
