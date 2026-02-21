from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import os
import json
from rag.rag_chain import RAGChain
from rag.document_loader import DocumentLoader
from rag.text_splitter import TextSplitter
from config.settings import Config

chat_bp = Blueprint('chat', __name__)

# Initialize RAG components
rag_chain = RAGChain()
document_loader = DocumentLoader()
text_splitter = TextSplitter()

def allowed_file(filename):
    """Check if the file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

@chat_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload and process a document."""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'File type not allowed. Allowed types: {Config.ALLOWED_EXTENSIONS}'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
        file.save(file_path)
        
        # Load and process document
        document = document_loader.load_document(file_path)
        chunks = text_splitter.split_text(document['content'], document['metadata'])
        
        # Add to RAG system
        success = rag_chain.add_documents(chunks)
        
        # Save chunks to processed folder
        chunks_file = os.path.join(Config.PROCESSED_FOLDER, f"{filename}_chunks.json")
        os.makedirs(Config.PROCESSED_FOLDER, exist_ok=True)
        with open(chunks_file, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
        
        return jsonify({
            'message': 'File uploaded and processed successfully',
            'filename': filename,
            'chunks_created': len(chunks),
            'stats': text_splitter.get_chunk_statistics(chunks)
        })
    
    except Exception as e:
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@chat_bp.route('/chat', methods=['POST'])
def chat():
    """Process a chat query."""
    try:
        data = request.get_json()
        if not data or 'query' not in data:
            return jsonify({'error': 'No query provided'}), 400
        
        query = data['query']
        n_results = data.get('n_results', Config.MAX_RETRIEVED_DOCS)
        
        # Process query using RAG
        result = rag_chain.process_query(query, n_results)
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': f'Error processing query: {str(e)}'}), 500

@chat_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get RAG system statistics."""
    try:
        stats = rag_chain.get_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': f'Error getting stats: {str(e)}'}), 500

@chat_bp.route('/clear', methods=['DELETE'])
def clear_documents():
    """Clear all documents from the RAG system."""
    try:
        success = rag_chain.clear_documents()
        if success:
            # Clear processed files
            if os.path.exists(Config.PROCESSED_FOLDER):
                for file in os.listdir(Config.PROCESSED_FOLDER):
                    file_path = os.path.join(Config.PROCESSED_FOLDER, file)
                    if os.path.isfile(file_path):
                        os.remove(file_path)
            
            return jsonify({'message': 'Documents cleared successfully'})
        else:
            return jsonify({'error': 'Failed to clear documents'}), 500
    except Exception as e:
        return jsonify({'error': f'Error clearing documents: {str(e)}'}), 500

@chat_bp.route('/documents', methods=['GET'])
def list_documents():
    """List uploaded documents."""
    try:
        documents = []
        if os.path.exists(Config.UPLOAD_FOLDER):
            for filename in os.listdir(Config.UPLOAD_FOLDER):
                file_path = os.path.join(Config.UPLOAD_FOLDER, filename)
                if os.path.isfile(file_path):
                    documents.append({
                        'filename': filename,
                        'size': os.path.getsize(file_path),
                        'modified': os.path.getmtime(file_path)
                    })
        
        return jsonify({'documents': documents})
    except Exception as e:
        return jsonify({'error': f'Error listing documents: {str(e)}'}), 500
