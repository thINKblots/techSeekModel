# Gearhead AI Assistant - Streamlit App

A comprehensive Streamlit application for interacting with the Gearhead AI model - your expert equipment diagnostics and troubleshooting assistant.

## Features

### Sidebar
- **Make Dropdown**: Select from 20+ equipment manufacturers
- **Model Input**: Enter the specific equipment model
- **Serial Number Input**: Track equipment by serial number
- All inputs persist through sessions

### Main Interface
- **Dark/Light Mode Toggle**: Theme switcher at the top right
- **New Chat**: Clear conversation and start fresh
- **Save**: Save chat history to JSON file with equipment details
- **Print**: Download chat as formatted Markdown file
- **Persistent Text Input**: Input box maintains state through reruns
- **Voice Input**: Placeholder for future voice capability
- **Chat History**: Full conversation display with styled messages

### RAG-Powered Knowledge Base
- **Automatic Manual Search**: Searches indexed PDF manuals for relevant information
- **Contextual Responses**: AI responses backed by actual equipment documentation
- **Source Citations**: Each response includes clickable links to specific PDF pages
- **Reference Viewer**: Expandable section showing all manual sources used
- **Page-Level Accuracy**: Links open PDFs directly to the cited page number

### Smart Features
- Equipment context automatically included in queries
- RAG (Retrieval-Augmented Generation) for accurate, source-backed answers
- Chat history with user/assistant message styling
- Session state persistence
- Timestamp-based file saving
- Professional equipment manufacturer list

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Index your PDF manuals (optional but recommended):
```bash
cd backend
python build_index.py
```
See [INDEXING_GUIDE.md](INDEXING_GUIDE.md) for detailed indexing instructions.

3. Make sure Ollama is running with the gearhead model:
```bash
ollama list  # Verify gearhead model is installed
ollama serve  # Start Ollama if not already running
```

## Usage

Run the Streamlit app from the main directory:
```bash
streamlit run app.py
```

The app will open in your default browser at `http://localhost:8501`

## How to Use

1. **Set Equipment Details** (optional but recommended):
   - Select the equipment make from the dropdown
   - Enter the model number
   - Enter the serial number

2. **Ask Questions**:
   - Type your diagnostic or troubleshooting question
   - Equipment details are automatically included in context
   - The app automatically searches PDF manuals for relevant information
   - Click Send or press Ctrl+Enter

3. **View Citations**:
   - After each response, expand "📚 References & Sources"
   - Click on any citation link to open the PDF at the exact page
   - Citations show: `[#] Filename, Page X`

4. **Manage Conversations**:
   - **New Chat**: Start a fresh conversation
   - **Save**: Save current chat with equipment info and citations to JSON
   - **Print**: Download chat as Markdown file

5. **Customize Appearance**:
   - Click the 🌓 Theme button to toggle dark/light mode

## Equipment Makes Supported

The app includes a curated list of major equipment manufacturers:
- Bobcat, Caterpillar, Case, Genie, JLG, JCB
- John Deere, Komatsu, Kubota, Skyjack
- Toyota, Yale, Terex, Manitou, Doosan
- Hyundai, Volvo, Hitachi, Liebherr, and more

## File Structure

```
streamlit-gearhead/
├── app.py                  # Main Streamlit application with RAG
├── requirements.txt        # Python dependencies
├── README.md              # This file
├── INDEXING_GUIDE.md      # PDF indexing documentation
├── backend/
│   ├── build_index.py     # PDF indexing script
│   ├── chroma_db/         # Vector database storage
│   └── pdfs/              # PDF manuals directory
└── chat_saves/            # Saved chat sessions
```

## Troubleshooting

**Issue**: "Error communicating with Gearhead"
- Ensure Ollama is running: `ollama serve`
- Verify gearhead model exists: `ollama list`
- Check model is loaded: `ollama run gearhead "test"`

**Issue**: "ChromaDB not available"
- Index your PDFs: `cd backend && python build_index.py`
- App will still work without ChromaDB, but without manual citations

**Issue**: PDF links don't open
- Ensure PDFs are in `backend/pdfs/` directory
- Links use `file://` protocol - may require desktop PDF viewer
- Some browsers block local file access for security

**Issue**: Import errors
- Install dependencies: `pip install -r requirements.txt`

## Technical Details

- Built with Streamlit
- RAG implementation using ChromaDB vector database
- Uses Ollama Python client for LLM interaction
- PDF processing with pypdf library
- Session state management for persistence
- Custom CSS for dark/light themes
- Chat history stored in session and exportable to files
- Page-level PDF citations with direct links
