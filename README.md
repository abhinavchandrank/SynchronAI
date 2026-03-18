# SynchronAI - AI-Powered Quiz Application

An intelligent quiz generation and learning platform powered by local AI models using Ollama.

## Features

- AI-Powered Quiz Generation using RAG (Retrieval Augmented Generation)
- Timed Quizzes with automatic timer for each question
- Score Tracking to review your performance
- AI Explanations for incorrect answers
- User Authentication with secure login system
- Knowledge Base with vector database for document storage

## Tech Stack

- **Frontend**: Streamlit
- **AI Models**: Ollama (Local LLMs)
- **Vector DB**: ChromaDB
- **Language**: Python 3.10+

## Requirements

### System Requirements
- **RAM**: 8 GB minimum (16 GB recommended)
- **Disk Space**: ~10 GB (for AI models)
- **GPU**: Optional (improves performance)
- **OS**: Windows, macOS, or Linux

### Software Requirements
- Python 3.10 or higher
- Ollama installed

## Installation

### Step 1: Install Ollama

Download and install Ollama from [ollama.ai](https://ollama.ai/download)

### Step 2: Download AI Models

```bash
# Embedding model (274 MB)
ollama pull nomic-embed-text:137m-v1.5-fp16

# Language model (1.9 GB)
ollama pull llama3.2:3b
```

### Step 3: Clone the Repository

```bash
git clone https://github.com/yourusername/SynchronAI.git
cd SynchronAI
```

### Step 4: Create Virtual Environment

```bash
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Mac/Linux
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
python main.py
```

The app will open in your browser at `http://localhost:8501`

## Configuration

### Using Different Models

Edit `main.py` to change the AI models:

```python
webapp = WebAppUI(
    embedding_model="nomic-embed-text:137m-v1.5-fp16",
    language_model="llama3.2:3b",
)
```

## Project Structure

```
SynchronAI/
├── main.py                 # Application entry point
├── requirements.txt        # Python dependencies
└── src/
    ├── engine/            # RAG engine and embeddings
    ├── metadata/          # Data models
    ├── webapp/            # Streamlit UI
    │   ├── subpages/     # Login, quiz, review pages
    │   └── _main.py      # Main webapp logic
    └── datasets/          # Local data storage
        ├── .chromadb/    # Vector database
        └── *.jsonl       # User data
```

## Security Notes

- User data is stored locally in `src/datasets/`
- All AI processing happens locally on your machine
- No data is sent to external servers
- Use the provided `.gitignore` to keep sensitive data safe

## Troubleshooting

### Model not found error
```bash
ollama list  # Check installed models
ollama pull llama3.2:3b  # Download if missing
```

### Out of memory issues
- Close other applications
- Ensure you have at least 8 GB free RAM
- Restart Ollama service

### Port already in use
```bash
python main.py --server.port 8502
```

## Acknowledgments

- [Ollama](https://ollama.ai) - Local AI model server
- [Streamlit](https://streamlit.io) - Web framework
- [ChromaDB](https://www.trychroma.com/) - Vector database

---

**Note**: This application runs entirely on your local machine. Your data never leaves your computer.
