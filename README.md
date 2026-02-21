# RAG Chatbot

A Retrieval-Augmented Generation (RAG) chatbot that can answer questions based on uploaded documents.

## Features

- Document upload and processing (PDF, TXT, DOCX)
- Text chunking and embedding
- Vector storage and retrieval
- Chat interface with context-aware responses

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python app.py
```

3. Open http://localhost:5000 in your browser

## Usage

1. Upload documents through the web interface
2. Ask questions about the uploaded content
3. Get context-aware responses

## Project Structure

```
rag-chatbot/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # Project documentation
├── config/
│   └── settings.py       # Configuration settings
├── data/
│   ├── raw/             # Raw uploaded documents
│   └── processed/        # Processed text chunks
├── embeddings/
│   └── vector_store/     # ChromaDB vector storage
├── rag/                  # RAG pipeline components
├── llm/                  # Language model integration
├── routes/               # API routes
├── templates/            # HTML templates
├── static/               # CSS and JavaScript files
└── utils/                # Utility functions
```
