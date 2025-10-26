# PDF Citations & Source Links

This document explains how the Gearhead AI app provides clickable PDF citations with direct links to manual pages.

## How It Works

### 1. Indexing Phase
When you run `build_index.py`, the system:
- Extracts text from each PDF page individually
- Tracks the exact page number for each text segment
- Stores page metadata in ChromaDB along with the content
- Creates a searchable vector database

### 2. Query Phase
When you ask a question:
1. Your question is sent to ChromaDB for semantic search
2. The system retrieves the 3 most relevant text chunks
3. Each chunk includes metadata: filename, page number, etc.
4. These chunks are added as context to your query

### 3. Response Phase
After Gearhead responds:
1. Citations are displayed in an expandable "📚 References & Sources" section
2. Each citation shows: `[#] Filename, Page X`
3. Citations are clickable links that open the PDF at the specific page

## Citation Format

### In the App
```
📚 References & Sources
  Manual Citations:
  [1] JLG_1250AJP_Service_Manual.pdf, Page 45
  [2] JLG_1250AJP_Service_Manual.pdf, Page 72
  [3] Genie_GS2632_Manual.pdf, Page 103
```

### As Links
Each citation is a clickable markdown link:
```markdown
[[1] JLG_1250AJP_Service_Manual.pdf, Page 45](file:///path/to/backend/pdfs/JLG_1250AJP_Service_Manual.pdf#page=45)
```

## Opening PDFs at Specific Pages

### File URL Format
The app generates links using the PDF Open Parameters specification:
```
file:///absolute/path/to/file.pdf#page=45
```

### Browser Behavior
- **Desktop Apps**: Most PDF viewers (Adobe, Preview, etc.) support `#page=` parameter
- **Web Browsers**: Some browsers block `file://` URLs for security
- **Alternative**: Manual navigation - note the page number and open manually

### Supported PDF Viewers
These viewers support direct page navigation:
- Adobe Acrobat Reader
- macOS Preview
- Foxit Reader
- PDF.js (Firefox)
- Chrome PDF Viewer (if configured)

## Example Workflow

### User Query
```
"My JLG boom lift won't raise. How do I diagnose the hydraulic system?"
```

### Behind the Scenes
1. ChromaDB searches for "boom lift hydraulic diagnose"
2. Finds relevant sections in JLG manual, pages 45, 72, and 103
3. Sends these sections to Gearhead as context
4. Gearhead generates response based on actual manual content

### Response with Citations
```
Gearhead: To diagnose the hydraulic system on your JLG boom lift, follow these steps:

1. Check hydraulic fluid level - should be between MIN and MAX marks
2. Inspect hydraulic hoses for leaks or damage
3. Test the hydraulic pump pressure (should be 3000 PSI)
4. Check relief valve settings...

📚 References & Sources
  [1] JLG_1250AJP_Service_Manual.pdf, Page 45
  [2] JLG_1250AJP_Service_Manual.pdf, Page 72
  [3] Genie_GS2632_Manual.pdf, Page 103
```

### Clicking a Citation
When you click `[1] JLG_1250AJP_Service_Manual.pdf, Page 45`:
- Your PDF viewer opens
- Jumps directly to page 45
- Shows the exact manual section Gearhead referenced

## Metadata Stored per Chunk

Each indexed chunk includes:
```json
{
  "filename": "JLG_1250AJP_Service_Manual.pdf",
  "path": "/path/to/backend/pdfs/JLG_1250AJP_Service_Manual.pdf",
  "page_number": 45,
  "page_start": 45,
  "page_end": 45,
  "chunk_num": 12,
  "chunk_size": 987,
  "num_pages": 250,
  "indexed_date": "2025-10-26T02:00:00",
  "title": "JLG 1250AJP Service Manual",
  "author": "JLG Industries"
}
```

## Customizing Citation Display

### Change Number of Citations
In `app.py`, modify the `search_knowledge_base` call:
```python
# Show 5 citations instead of 3
search_results = search_knowledge_base(user_input, n_results=5)
```

### Customize Citation Format
Modify the `format_citations` function in `app.py`:
```python
def format_citations(sources: list) -> str:
    citations = []
    for i, source in enumerate(sources, 1):
        filename = source.get('filename', 'Unknown')
        page = source.get('page_number', 1)

        # Custom format
        citation_text = f"📄 Source {i}: {filename} (p.{page})"

        pdf_link = get_pdf_link(filename, page)
        if pdf_link:
            citation_text = f"[{citation_text}]({pdf_link})"

        citations.append(citation_text)

    return "\n".join(citations)
```

## Troubleshooting Citations

### Citations Not Appearing
**Problem**: No "📚 References & Sources" section

**Possible Causes**:
1. ChromaDB not initialized - check for warning message
2. No PDFs indexed - run `build_index.py`
3. Query doesn't match any indexed content
4. ChromaDB path incorrect

**Solution**:
```bash
cd backend
python build_index.py --stats  # Check if PDFs are indexed
python build_index.py --search "test query"  # Test search
```

### PDF Links Don't Work
**Problem**: Clicking citation doesn't open PDF

**Possible Causes**:
1. Browser blocks `file://` URLs (security feature)
2. PDF viewer not configured as default
3. PDF file moved or deleted

**Solutions**:
1. **Use Desktop App**: Download and run Streamlit in desktop mode
2. **Manual Navigation**: Note page number, open PDF manually
3. **Configure Browser**:
   - Firefox: Set `privacy.file_unique_origin` to `false`
   - Chrome: Launch with `--allow-file-access-from-files` flag

### Wrong Page Opens
**Problem**: PDF opens but to wrong page

**Possible Causes**:
1. PDF has different page numbering (e.g., Roman numerals in front matter)
2. Page parameter not supported by viewer

**Solution**: Page numbers are based on actual PDF page index, not printed page numbers

## Best Practices

1. **Keep PDFs Organized**: Use clear, descriptive filenames
2. **Regular Reindexing**: When PDFs are updated, reindex with `--reset`
3. **Test Citations**: After indexing, test a few queries to verify citations work
4. **Document Sources**: Keep track of which manuals are indexed
5. **Backup Database**: ChromaDB data is in `backend/chroma_db/`

## Advanced: Web-Accessible PDFs

If you want citations to work in web browsers, host PDFs on a web server:

### Option 1: Local Web Server
```python
# Modify get_pdf_link function in app.py
def get_pdf_link(filename: str, page_num: int) -> str:
    # Serve PDFs via HTTP
    return f"http://localhost:8000/pdfs/{filename}#page={page_num}"
```

Then run a simple HTTP server:
```bash
cd backend
python -m http.server 8000
```

### Option 2: Cloud Storage
Upload PDFs to cloud storage (S3, Google Cloud, etc.) and modify links accordingly.

## Citation Quality

### Improving Relevance
1. **Better Chunking**: Adjust `--chunk-size` in indexing
2. **More Context**: Increase `n_results` in search
3. **Manual Filtering**: Filter results by equipment make/model

### Reducing False Citations
- Keep PDFs focused on equipment manuals only
- Use descriptive PDF filenames that include make/model
- Remove general documentation that might cause confusion

## Example Integration

Here's how the citation system integrates end-to-end:

```
User: "Boom won't extend on my JLG 1250"

  ↓ (Query sent to ChromaDB)

ChromaDB: Returns 3 most relevant chunks:
  - Chunk from JLG_1250AJP_Service_Manual.pdf, Page 45
  - Chunk from JLG_1250AJP_Service_Manual.pdf, Page 72
  - Chunk from JLG_Common_Faults.pdf, Page 12

  ↓ (Context + query sent to Ollama)

Gearhead: Generates response using manual content

  ↓ (Response + citations stored)

Display:
  - Response text
  - 📚 References & Sources (expandable)
    - [1] JLG_1250AJP_Service_Manual.pdf, Page 45 [link]
    - [2] JLG_1250AJP_Service_Manual.pdf, Page 72 [link]
    - [3] JLG_Common_Faults.pdf, Page 12 [link]
```

## Future Enhancements

Possible improvements to the citation system:
1. **Preview on Hover**: Show snippet of PDF page
2. **Inline Citations**: Add [1], [2] markers in response text
3. **Citation Confidence**: Show relevance scores
4. **Multi-Page Spans**: Link to page ranges instead of single pages
5. **Image Support**: Include diagrams from manuals
