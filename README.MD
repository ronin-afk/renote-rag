# ReNote AI RAG Backend Assignment

A robust FastAPI backend that enables users to register, log in, upload PDF/TXT documents, and engage in a Retrieval-Augmented Generation (RAG) chat grounded strictly in their own data.

## 🚀 Features

- **Secure Authentication**: User registration and login using JWT tokens.
- **Document Ingestion**: Supports PDF and TXT file formats.
- **Per-User Isolation**: A secure multi-tenant architecture ensures users can only query their own documents.
- **Persistent Storage**: Local SQLite for user data and ChromaDB for vector embeddings.
- **OpenAI Integration**: Utilizes OpenAI gpt-4o-mini for  cost-effective RAG.
- **Dockerized Environment**: Ready for deployment with a single `docker compose` command.

---

## 🛠️ Design & Tech Choices

- **FastAPI**: lightweight, fast, and suitable for clean REST APIs.
- **SQLite**: simple local database for a take-home assignment.
- **ChromaDB**: local vector database, low setup cost, works well for local development.
- **OpenAI text-embedding-3-small**: low-cost embedding model.
- **OpenAI gpt-4o-mini**: low-cost, low-latency chat model.
- **LangChain**: used for document loading, splitting, embeddings, and retrieval workflow.
- **JWT + bcrypt**: basic secure authentication setup.


---

## 📋 API Overview

| Method | Endpoint | Auth | Description |
|:--- |:--- |:--- |:--- |
| **POST** | `/register` | No | Create a new user account. |
| **POST** | `/login` | No | Authenticate and receive a JWT token. |
| **POST** | `/upload` | Yes | Upload and process a PDF/TXT file. |
| **POST** | `/chat` | Yes | Query your uploaded documents via RAG. |

---

# Local Setup Guide

Follow these steps to set up and run the backend application locally.

## Prerequisites

Before starting, ensure you have the following installed on your system:
* [Python 3.10+](https://python.org)
* [Docker](https://docker.com) and [Docker Compose](https://docker.com) (Optional, for containerised setup)

---

## Getting Started

### 1. Clone the Repository
Clone the project repository to your local machine and navigate into the project directory:
```bash
git clone https://github.com/ronin-afk/renote-rag.git
cd renote-rag-backend
```

### 2. Configure Environment Variables
Create a local configuration file by copying the provided environment template:
```bash
cp .env.example .env
```

### 3. Generate a JWT Secret Key
The application requires a unique, cryptographically secure key to sign authentication tokens. Generate a secure token using this Python command:
```bash
python3 -c "import secrets; print(secrets.token_urlsafe(32))"
```

**Action Required:** Copy the generated token string from your terminal. Open your newly created `.env` file and update the following fields with your actual credentials:
```env
OPENAI_API_KEY=your_gemini_api_key_here
JWT_SECRET_KEY=paste_the_generated_key_here
```

---

## Deployment Options

Choose **one** of the execution methods below to run the application.

###  Run with Docker Compose 
This method automatically configures your environment, isolates dependencies, and spins up the server inside a container.

```bash
sudo docker compose up --build
```

* **API Endpoint:** [http://localhost:8000](http://localhost:8000)
* **Interactive Swagger Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)

###  Run Without Docker (Native Host)
Use this method if you prefer running the application directly on your host machine using a Python virtual environment.

1. **Create and activate a virtual environment:**
   ```bash
   # On Linux/macOS
   python -m venv .venv
   source .venv/bin/activate

   # On Windows
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install project dependencies:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Start the development server:**
   ```bash
   uvicorn app.main:app --reload
   ```

* **API Endpoint:** [http://localhost:8000](http://localhost:8000)
* **Interactive Swagger Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)

## Limitations

- Uses local SQLite and local ChromaDB, suitable for local/demo usage.
- No frontend is included.
- No advanced rate limiting or production-grade observability.
- Requires an OpenAI API key.