# Document Persistence Implementation

This document describes the MongoDB-based persistent storage system implemented for the RAG (Retrieval-Augmented Generation) system in AURA.

## Overview

The document persistence system solves the issue where uploaded documents were lost when navigating between components or restarting the application. Documents and their vectorized representations are now stored in MongoDB and automatically loaded when the RAG system initializes.

## Key Features

- **Persistent Storage**: Documents survive application restarts and component switches
- **User Association**: Documents are linked to specific users for privacy and organization
- **Vector Persistence**: TF-IDF vectorizers and vectors are serialized and stored for consistent retrieval
- **Async Operations**: All database operations are asynchronous for optimal performance
- **Fallback Support**: System continues to work even if database connection fails

## Architecture

### Database Models (`app/models/document.py`)

1. **StoredDocument**: Main document storage model

   - `doc_id`: Unique document identifier
   - `user_id`: Associated user (for multi-user support)
   - `filename`: Original filename
   - `content`: Full document text
   - `chunks`: Text segments for RAG processing
   - `metadata`: Additional document information
   - `created_at`: Timestamp

2. **DocumentVector**: Vectorizer and vector storage

   - `doc_id`: Links to StoredDocument
   - `user_id`: User association
   - `vectorizer_data`: Serialized TF-IDF vectorizer
   - `vectors_data`: Serialized document vectors
   - `created_at`: Timestamp

3. **DocumentChunk**: Individual text segments
   - `chunk_id`: Unique chunk identifier
   - `text`: Chunk content
   - `start_pos` / `end_pos`: Position in original document

### Database Service (`app/database/document_db.py`)

The `DocumentDatabase` class provides:

- **Connection Management**: Async MongoDB connection with Motor driver
- **Document Operations**: Save/load complete documents with chunks
- **Vector Operations**: Persist and retrieve vectorizers and document vectors
- **User Filtering**: Load documents specific to a user
- **Error Handling**: Graceful fallback when database is unavailable

Key Methods:

- `save_document()`: Store document with chunks and metadata
- `load_document()`: Retrieve specific document by ID
- `load_user_documents()`: Get all documents for a user
- `save_vectors()` / `load_vectors()`: Handle vectorizer persistence

### RAG Service Integration

Updated `RAGSystem` class (`app/services/rag_service.py`):

1. **Initialization**: `initialize()` method loads user documents from database
2. **Document Addition**: `add_document()` saves to both memory and database
3. **Automatic Loading**: Documents restored when system starts
4. **User Context**: All operations support user_id for multi-user scenarios

## Usage

### Environment Setup

Add to your `.env` file:

```bash
# MongoDB Configuration
MONGODB_URL=mongodb://localhost:27017
MONGODB_DATABASE_NAME=aura_documents
MONGODB_COLLECTION_DOCUMENTS=documents
MONGODB_COLLECTION_VECTORS=document_vectors

# Groq API Key
GROQ_API_KEY=your_groq_api_key_here
```

### Dependencies

Install required packages:

```bash
pip install motor pymongo pydantic pydantic-settings
```

### API Changes

Document endpoints now include user context:

```python
# Upload document with user association
await rag_system.add_document(
    content=text,
    filename="document.pdf",
    doc_id=doc_id,
    user_id="user123"
)

# Query with user context for proper document loading
result = await rag_system.ask_question(
    doc_id=doc_id,
    question="What is this about?",
    user_id="user123"
)
```

### Testing

Run the persistence test:

```bash
cd backend
python test_persistence.py
```

This test:

1. Adds a document to the database
2. Queries the document
3. Creates a new RAG system instance
4. Verifies the document persists and is queryable

## Database Schema

### Collections

1. **documents**: Stores complete documents with chunks

   ```javascript
   {
     _id: ObjectId,
     doc_id: "uuid-string",
     user_id: "user-identifier",
     filename: "document.pdf",
     content: "full document text...",
     chunks: [
       {
         chunk_id: "chunk-uuid",
         text: "chunk text...",
         start_pos: 0,
         end_pos: 100
       }
     ],
     metadata: {
       upload_time: "2024-01-01T00:00:00",
       content_length: 5000,
       // ... other metadata
     },
     created_at: ISODate()
   }
   ```

2. **document_vectors**: Stores vectorizers and vectors
   ```javascript
   {
     _id: ObjectId,
     doc_id: "uuid-string",
     user_id: "user-identifier",
     vectorizer_data: BinData, // Pickled TF-IDF vectorizer
     vectors_data: BinData,    // Pickled document vectors
     created_at: ISODate()
   }
   ```

## Benefits

1. **Data Persistence**: Documents survive application restarts
2. **Better UX**: Users don't lose work when switching components
3. **Scalability**: Supports multiple users with isolated documents
4. **Performance**: In-memory caching with database backup
5. **Reliability**: Graceful degradation if database is unavailable

## Future Enhancements

- **Document Versioning**: Track changes to documents over time
- **Bulk Operations**: Batch document loading and saving
- **Search Indexing**: MongoDB text search for faster document discovery
- **Cleanup Jobs**: Remove old or orphaned documents
- **Compression**: Reduce storage size for large document collections
- **Replication**: Database clustering for high availability

## Troubleshooting

### Common Issues

1. **MongoDB Connection**: Ensure MongoDB is running on `localhost:27017`
2. **Database Permissions**: Check user has read/write access to collections
3. **Memory Usage**: Large document collections may need memory optimization
4. **Serialization Errors**: Ensure pickle can serialize custom objects

### Monitoring

Check logs for:

- Document save/load operations
- Database connection status
- Vector serialization warnings
- User document counts

The system logs all database operations and provides detailed error messages for troubleshooting.
