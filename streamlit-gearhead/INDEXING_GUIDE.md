# PDF Indexing Guide for Gearhead AI

This guide explains how to use `build_index.py` to index equipment manuals and documentation for the Gearhead AI assistant.

## Overview

The `build_index.py` script creates a vector database using ChromaDB from PDF files. This enables semantic search and retrieval-augmented generation (RAG) for the Gearhead AI model.

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `chromadb`: Vector database for document storage
- `pypdf`: PDF text extraction
- `streamlit` & `ollama`: For the main app

### 2. Create PDF Directory

```bash
mkdir pdfs
```

Place your equipment manuals and documentation PDFs in this directory.

## Basic Usage

### Index All PDFs

```bash
python build_index.py
```

This will:
- Scan the `pdfs/` directory
- Extract text from all PDF files
- Split content into chunks
- Create embeddings and store in ChromaDB
- Save to `chroma_db/` directory

### View Collection Statistics

```bash
python build_index.py --stats
```

Shows:
- Collection name
- Total chunks indexed
- Database location

### Search the Index

```bash
python build_index.py --search "hydraulic system troubleshooting"
```

Test the index by running a search query.

## Advanced Options

### Custom Directories

```bash
python build_index.py --pdf-dir /path/to/manuals --db-dir /path/to/database
```

### Custom Collection Name

```bash
python build_index.py --collection my_equipment_docs
```

### Adjust Chunking

```bash
python build_index.py --chunk-size 1500 --chunk-overlap 300
```

- `--chunk-size`: Characters per chunk (default: 1000)
- `--chunk-overlap`: Overlap between chunks (default: 200)

### Reset and Reindex

```bash
python build_index.py --reset
```

Deletes existing collection and starts fresh.

## Full Command Reference

```bash
usage: build_index.py [-h] [--pdf-dir PDF_DIR] [--db-dir DB_DIR]
                      [--collection COLLECTION] [--chunk-size CHUNK_SIZE]
                      [--chunk-overlap CHUNK_OVERLAP] [--reset]
                      [--search SEARCH] [--stats]

Options:
  --pdf-dir PDF_DIR           Directory with PDF files (default: pdfs)
  --db-dir DB_DIR             ChromaDB storage directory (default: chroma_db)
  --collection COLLECTION     Collection name (default: equipment_manuals)
  --chunk-size CHUNK_SIZE     Chunk size in characters (default: 1000)
  --chunk-overlap CHUNK_OVERLAP  Overlap in characters (default: 200)
  --reset                     Delete and recreate collection
  --search SEARCH             Test search query
  --stats                     Show collection statistics
  -h, --help                  Show help message
```

## How It Works

### 1. Text Extraction

The script uses `pypdf` to extract text from each PDF page:
- Preserves page numbers for reference
- Extracts metadata (title, author, subject)
- Handles multi-page documents

### 2. Text Chunking

Content is split into overlapping chunks:
- **Chunk Size**: Default 1000 characters (adjustable)
- **Overlap**: Default 200 characters (prevents context loss)
- **Metadata**: Each chunk includes source file, page info, position

### 3. Embedding & Storage

ChromaDB creates vector embeddings:
- Uses `all-MiniLM-L6-v2` sentence transformer (default)
- Stores documents with metadata
- Enables semantic similarity search

### 4. Unique IDs

Each chunk gets a unique hash ID:
- Based on filename and chunk number
- Prevents duplicates
- Enables updates

## Example Workflow

### Complete Indexing Process

```bash
# 1. Create directory and add PDFs
mkdir pdfs
cp ~/Downloads/*.pdf pdfs/

# 2. Index all PDFs
python build_index.py

# 3. Verify indexing
python build_index.py --stats

# 4. Test search
python build_index.py --search "boom lift won't raise"
```

### Update Index with New PDFs

```bash
# Add new PDFs to directory
cp ~/new_manuals/*.pdf pdfs/

# Re-run indexing (only new PDFs are added)
python build_index.py
```

### Fresh Start

```bash
# Delete everything and reindex
python build_index.py --reset
```

## Output Files

### Generated Files

- `chroma_db/`: Vector database directory
  - Contains embeddings and metadata
  - Persists across runs

- `indexing.log`: Detailed logging
  - Tracks progress
  - Records errors
  - Useful for troubleshooting

### Example Output

```
2025-10-25 22:00:00 - INFO - Found 5 PDF files to index
2025-10-25 22:00:01 - INFO - Indexing: JLG_1250AJP_Manual.pdf
2025-10-25 22:00:02 - INFO - Extracted 45000 characters from JLG_1250AJP_Manual.pdf (120 pages)
2025-10-25 22:00:03 - INFO - Created 48 chunks from JLG_1250AJP_Manual.pdf
...

============================================================
INDEXING SUMMARY
============================================================
Total PDFs found: 5
Successfully indexed: 5
Failed: 0
Total chunks created: 234
Duration: 12.45 seconds
============================================================

Detailed Results:
✓ JLG_1250AJP_Manual.pdf: 48 chunks (success)
✓ Genie_GS2632_Service.pdf: 52 chunks (success)
✓ Bobcat_S650_Manual.pdf: 61 chunks (success)
✓ CAT_320_Excavator.pdf: 43 chunks (success)
✓ JCB_Skid_Steer.pdf: 30 chunks (success)
```

## Troubleshooting

### No PDFs Found

**Problem**: `No PDF files found in pdfs`

**Solution**:
```bash
ls pdfs/  # Verify PDFs are present
```

### Empty Content

**Problem**: `No text extracted from file.pdf`

**Solution**:
- PDF may be image-based (scanned)
- Consider using OCR tool first
- Check if PDF is corrupted

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'chromadb'`

**Solution**:
```bash
pip install -r requirements.txt
```

### Permission Errors

**Problem**: Cannot write to directory

**Solution**:
```bash
chmod 755 pdfs chroma_db
```

## Integration with Gearhead App

To integrate the indexed knowledge base with your Streamlit app, you'll need to:

1. Query ChromaDB in your app
2. Pass relevant chunks to Ollama as context
3. Implement RAG pipeline

Example integration code snippet:

```python
from chromadb import PersistentClient

# In your app
client = PersistentClient(path="chroma_db")
collection = client.get_collection("equipment_manuals")

# Search for relevant context
results = collection.query(
    query_texts=[user_question],
    n_results=3
)

# Add to Ollama prompt
context = "\n".join(results["documents"][0])
enhanced_prompt = f"Context: {context}\n\nQuestion: {user_question}"
```

## Best Practices

1. **Organize PDFs by category** (manuals, service guides, etc.)
2. **Use descriptive filenames** for better tracking
3. **Test search after indexing** to verify quality
4. **Keep PDFs updated** and reindex periodically
5. **Monitor indexing.log** for errors
6. **Adjust chunk size** based on document type:
   - Technical manuals: 1000-1500 chars
   - Service bulletins: 500-1000 chars
   - Long procedures: 1500-2000 chars

## Performance Tips

- Larger chunk sizes = fewer chunks = faster search
- Smaller chunk sizes = more precise retrieval
- More overlap = better context preservation
- Batch processing handles large PDF collections efficiently

## Next Steps

After indexing, you can:
1. Integrate with the Streamlit app
2. Build a RAG query system
3. Add filters (by make, model, document type)
4. Implement hybrid search (keyword + semantic)
