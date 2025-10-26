# Quick Start Guide - PDF Citations

Get up and running with clickable PDF citations in 5 minutes!

## Step 1: Install Dependencies (1 min)

```bash
cd /Users/mdillon/Documents/techSeekModel/streamlit-gearhead
pip install -r requirements.txt
```

## Step 2: Index Your PDFs (2 min)

```bash
# PDFs are already in backend/pdfs/
cd backend
python build_index.py
```

You should see output like:
```
2025-10-26 - INFO - Found 354 PDF files to index
2025-10-26 - INFO - Indexing: JLG_1250AJP_Manual.pdf
2025-10-26 - INFO - Created 48 chunks from JLG_1250AJP_Manual.pdf
...
============================================================
INDEXING SUMMARY
============================================================
Total PDFs found: 354
Successfully indexed: 354
Total chunks created: 5,234
Duration: 45.23 seconds
============================================================
```

## Step 3: Verify Indexing (30 sec)

```bash
# Check stats
python build_index.py --stats

# Test search
python build_index.py --search "hydraulic troubleshooting"
```

## Step 4: Run the App (1 min)

```bash
cd ..
streamlit run app.py
```

Browser opens at `http://localhost:8501`

## Step 5: Test Citations (30 sec)

1. **Enter Equipment Details** (sidebar):
   - Make: JLG
   - Model: 1250AJP
   - Serial: (optional)

2. **Ask a Question**:
   ```
   My boom lift won't raise. How do I diagnose this?
   ```

3. **See the Response** with citations:
   ```
   Gearhead:
   To diagnose your JLG boom that won't raise, check:

   1. Hydraulic fluid level...
   2. Pump operation...
   3. Control valve...

   📚 References & Sources ▼
     [1] JLG_1250AJP_Service_Manual.pdf, Page 45
     [2] JLG_1250AJP_Service_Manual.pdf, Page 72
     [3] JLG_Hydraulic_Guide.pdf, Page 23
   ```

4. **Click a Citation** - PDF opens to that exact page!

## Visual Example

### Before (No Citations)
```
┌─────────────────────────────────────────┐
│ You: Boom won't raise                   │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ Gearhead:                                │
│ Check hydraulic fluid, pump, valves...  │
│                                          │
│ (No way to verify this info)            │
└─────────────────────────────────────────┘
```

### After (With Citations)
```
┌─────────────────────────────────────────┐
│ You: Boom won't raise                   │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ Gearhead:                                │
│ Check hydraulic fluid, pump, valves...  │
│                                          │
│ 📚 References & Sources ▼               │
│   [1] JLG_Manual.pdf, Page 45 🔗        │
│   [2] JLG_Manual.pdf, Page 72 🔗        │
│   [3] Hydraulic_Guide.pdf, Page 23 🔗   │
│                                          │
│ (Click any citation to verify!)         │
└─────────────────────────────────────────┘
```

## Common Questions

### Q: What if ChromaDB isn't found?
**A**: App still works, but without citations. Run indexing step.

### Q: What if PDF links don't open?
**A**: Browser security may block `file://` URLs. Note the page number and open PDF manually.

### Q: Can I add more PDFs later?
**A**: Yes! Just add PDFs to `backend/pdfs/` and run `build_index.py` again.

### Q: How do I reindex everything?
**A**: `python build_index.py --reset`

## Troubleshooting

### "No PDF files found"
```bash
# Check if PDFs exist
ls backend/pdfs/

# If empty, add PDFs
cp ~/Downloads/*.pdf backend/pdfs/
```

### "ChromaDB not available"
```bash
# Reinstall ChromaDB
pip install chromadb --upgrade

# Try indexing again
cd backend
python build_index.py
```

### "Import errors"
```bash
# Reinstall all dependencies
pip install -r requirements.txt --upgrade
```

## Next Steps

- Read [CITATIONS.md](CITATIONS.md) for detailed citation documentation
- Read [FEATURE_SUMMARY.md](FEATURE_SUMMARY.md) for technical details
- Read [INDEXING_GUIDE.md](INDEXING_GUIDE.md) for advanced indexing options

## Tips for Best Results

1. **Organize PDFs by Equipment**
   - Name files: `Make_Model_Type.pdf`
   - Example: `JLG_1250AJP_Service.pdf`

2. **Test Different Queries**
   - Specific: "JLG 1250AJP hydraulic pressure specs"
   - General: "How to troubleshoot boom lift"

3. **Check Citations**
   - Verify AI interpretation matches manual
   - Learn where info is in manuals

4. **Use Equipment Details**
   - Always fill in Make/Model in sidebar
   - Helps narrow search results

5. **Save Important Chats**
   - Use "Save" button to export with citations
   - Reference later for similar issues

## That's It!

You now have a fully functional RAG-powered AI assistant with clickable PDF citations!

Every answer Gearhead provides will be backed by actual equipment manuals, with direct links to verify the information.

Happy troubleshooting! 🔧
