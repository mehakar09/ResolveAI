# ResolveAI – RAG-Based Customer Support Assistant

ResolveAI is a Retrieval-Augmented Generation (RAG)-based customer support assistant that retrieves relevant company policy information using semantic search and combines it with customer and ticket details to suggest suitable support resolutions.

The project uses Sentence Transformers to generate text embeddings, PostgreSQL with pgvector to store and search policy information, and FastAPI to expose backend APIs.

## Features

- **Policy Document Processing:** Reads company policy documents in Markdown format and splits them into smaller sections and chunks.
- **Text Embeddings:** Generates vector embeddings using the `all-MiniLM-L6-v2` Sentence Transformer model.
- **Vector Storage:** Stores policy chunks and their embeddings in PostgreSQL using pgvector.
- **Semantic Search:** Retrieves relevant policy sections based on the similarity between a customer issue and stored policy content.
- **Customer Context Retrieval:** Fetches related customer, order and support ticket information.
- **Resolution Recommendations:** Uses rule-based logic to suggest possible support actions, along with relevant policy evidence.
- **REST APIs:** Provides endpoints for managing customers, products, orders, support tickets and resolutions through FastAPI.

## Tech Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend Framework | FastAPI |
| Database | PostgreSQL |
| Vector Search | pgvector |
| Embedding Model | Sentence Transformers (`all-MiniLM-L6-v2`) |
| ORM | SQLAlchemy |
| Data Processing | Pandas |
| Containerization | Docker |

## How It Works

1. **Document Ingestion:** Company policy documents are read from the policy directory.
2. **Text Processing:** Documents are divided into sections and smaller chunks.
3. **Embedding Generation:** Each chunk is converted into a numerical vector using Sentence Transformers.
4. **Storage:** Policy chunks and their embeddings are stored in PostgreSQL using pgvector.
5. **Customer Query:** A customer support ticket provides the issue description and relevant ticket details.
6. **Semantic Retrieval:** The issue is converted into an embedding, and the most relevant policy chunks are retrieved using cosine similarity.
7. **Recommendation:** Customer context and retrieved policy evidence are combined with rule-based logic to suggest a possible resolution.

## Project Structure

```text
ResolveAI/
│
├── backend/
│   └── app/
│       ├── api/             # FastAPI endpoints
│       ├── core/            # Core configuration
│       ├── database/        # Database connection
│       ├── models/          # SQLAlchemy models
│       ├── schemas/         # Request and response schemas
│       ├── services/        # Business logic and RAG components
│       ├── create_tables.py
│       └── main.py
│
├── data/
│   └── raw/
│       ├── customers/
│       ├── orders/
│       ├── policies/
│       ├── products/
│       ├── resolutions/
│       └── tickets/
│
├── scripts/
│   ├── embed_and_store.py
│   ├── generate_dataset.py
│   └── load_dataset.py
│
├── .env.example
├── .gitignore
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/mehakar09/ResolveAI.git
cd ResolveAI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows**
```bash
venv\Scripts\activate
```

**macOS/Linux**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Set your PostgreSQL connection string:

```env
DATABASE_URL=postgresql://resolveai:YOUR_PASSWORD@localhost:5433/resolveai
```

Replace `YOUR_PASSWORD` with your local database password.

### 5. Start PostgreSQL using Docker

```bash
docker compose up -d
```

### 6. Create database tables

```bash
python -m backend.app.create_tables
```

### 7. Load the datasets

```bash
python scripts/load_dataset.py
```

### 8. Process policies and generate embeddings

```bash
python scripts/embed_and_store.py
```

This processes the policy documents, generates embeddings and stores the resulting chunks in the database.

### 9. Start the FastAPI server

```bash
uvicorn backend.app.main:app --reload
```

Open the API documentation in your browser:

`http://127.0.0.1:8000/docs`

## Important Note

ResolveAI currently uses rule-based logic for resolution recommendations. Retrieved policy sections are included as supporting evidence. It does not currently use an LLM to generate customer responses.

The project uses sample customer, product, order and support ticket data for demonstration purposes. Recommendations should be reviewed against the applicable company policy before being used in a real customer support setting.
