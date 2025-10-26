import streamlit as st
import ollama
from datetime import datetime
import json
from pathlib import Path
import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import urllib.parse

# Page configuration
st.set_page_config(
    page_title="Gearhead AI Assistant",
    page_icon="='",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = True

if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

if 'current_input' not in st.session_state:
    st.session_state.current_input = ""

if 'make' not in st.session_state:
    st.session_state.make = ""

if 'model' not in st.session_state:
    st.session_state.model = ""

if 'serial' not in st.session_state:
    st.session_state.serial = ""

if 'message_counter' not in st.session_state:
    st.session_state.message_counter = 0

if 'chroma_client' not in st.session_state:
    st.session_state.chroma_client = None

if 'chroma_collection' not in st.session_state:
    st.session_state.chroma_collection = None

# Initialize ChromaDB
@st.cache_resource
def init_chromadb():
    """Initialize ChromaDB connection"""
    try:
        chroma_path = Path("backend/chroma_db")
        if chroma_path.exists():
            client = chromadb.PersistentClient(
                path=str(chroma_path),
                settings=Settings(anonymized_telemetry=False)
            )
            embedding_function = embedding_functions.DefaultEmbeddingFunction()
            collection = client.get_collection(
                name="equipment_manuals",
                embedding_function=embedding_function
            )
            return client, collection
    except Exception as e:
        st.warning(f"ChromaDB not available: {e}")
        return None, None

# Load ChromaDB
st.session_state.chroma_client, st.session_state.chroma_collection = init_chromadb()

def get_pdf_link(filename: str, page_num: int) -> str:
    """Generate a file:// link to open PDF at specific page"""
    pdf_path = Path("backend/pdfs") / filename
    if pdf_path.exists():
        # Create file URL with page number (works in most PDF viewers)
        file_url = pdf_path.absolute().as_uri()
        # Add page parameter (PDF open parameter)
        return f"{file_url}#page={page_num}"
    return None

def search_knowledge_base(query: str, n_results: int = 3) -> dict:
    """Search ChromaDB for relevant manual sections"""
    if st.session_state.chroma_collection is None:
        return None

    try:
        results = st.session_state.chroma_collection.query(
            query_texts=[query],
            n_results=n_results
        )
        return results
    except Exception as e:
        st.error(f"Error searching knowledge base: {e}")
        return None

def format_citations(sources: list) -> str:
    """Format citation sources with links"""
    if not sources:
        return ""

    citations = []
    for i, source in enumerate(sources, 1):
        filename = source.get('filename', 'Unknown')
        page_num = source.get('page_number', source.get('page_start', 1))

        # Create citation text
        citation_text = f"**[{i}]** {filename}, Page {page_num}"

        # Add PDF link
        pdf_link = get_pdf_link(filename, page_num)
        if pdf_link:
            citation_text = f"[{citation_text}]({pdf_link})"

        citations.append(citation_text)

    return "\n".join(citations)

# Equipment manufacturers list
EQUIPMENT_MAKES = [
    "Select Make",
    "Bobcat",
    "Caterpillar",
    "Case",
    "Genie",
    "JLG",
    "JCB",
    "John Deere",
    "Komatsu",
    "Kubota",
    "Skyjack",
    "Toyota",
    "Yale",
    "Terex",
    "Manitou",
    "Doosan",
    "Hyundai",
    "Volvo",
    "Hitachi",
    "Liebherr",
    "Other"
]

# Dark mode CSS
def apply_theme():
    if st.session_state.dark_mode:
        st.markdown("""
        <style>
            .stApp {
                background-color: #0E1117;
                color: #FAFAFA;
            }
            .stTextInput > div > div > input {
                background-color: #262730;
                color: #FAFAFA;
                border: 1px solid #4A4A4A;
            }
            .stTextArea > div > div > textarea {
                background-color: #262730;
                color: #FAFAFA;
                border: 1px solid #4A4A4A;
            }
            .stSelectbox > div > div > div {
                background-color: #262730;
                color: #FAFAFA;
            }
            .chat-message {
                padding: 1rem;
                border-radius: 0.5rem;
                margin-bottom: 1rem;
                border: 1px solid #4A4A4A;
            }
            .user-message {
                background-color: #1E3A5F;
            }
            .assistant-message {
                background-color: #262730;
            }
            .stButton > button {
                background-color: #262730;
                color: #FAFAFA;
                border: 1px solid #4A4A4A;
            }
            .stButton > button:hover {
                background-color: #3A3A4A;
                border-color: #6A6A6A;
            }
        </style>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <style>
            .stApp {
                background-color: #FFFFFF;
                color: #000000;
            }
            .stTextInput > div > div > input {
                background-color: #F0F2F6;
                color: #000000;
                border: 1px solid #CCCCCC;
            }
            .stTextArea > div > div > textarea {
                background-color: #F0F2F6;
                color: #000000;
                border: 1px solid #CCCCCC;
            }
            .stSelectbox > div > div > div {
                background-color: #F0F2F6;
                color: #000000;
            }
            .chat-message {
                padding: 1rem;
                border-radius: 0.5rem;
                margin-bottom: 1rem;
                border: 1px solid #CCCCCC;
            }
            .user-message {
                background-color: #E3F2FD;
            }
            .assistant-message {
                background-color: #F5F5F5;
            }
            .stButton > button {
                background-color: #F0F2F6;
                color: #000000;
                border: 1px solid #CCCCCC;
            }
            .stButton > button:hover {
                background-color: #E0E2E6;
                border-color: #AAAAAA;
            }
        </style>
        """, unsafe_allow_html=True)

apply_theme()

# Sidebar
with st.sidebar:
    st.title("Equipment Info")

    # Make dropdown
    make = st.selectbox(
        "Make",
        EQUIPMENT_MAKES,
        index=EQUIPMENT_MAKES.index(st.session_state.make) if st.session_state.make in EQUIPMENT_MAKES else 0,
        key="make_select"
    )
    st.session_state.make = make

    # Model input
    model_input = st.text_input(
        "Model",
        value=st.session_state.model,
        key="model_input",
        placeholder="e.g., S650, 320, etc."
    )
    st.session_state.model = model_input

    # Serial input
    serial_input = st.text_input(
        "Serial Number",
        value=st.session_state.serial,
        key="serial_input",
        placeholder="Equipment serial number"
    )
    st.session_state.serial = serial_input

    st.divider()

    # Display current equipment info
    if st.session_state.make and st.session_state.make != "Select Make":
        st.markdown("### Current Equipment")
        st.markdown(f"**Make:** {st.session_state.make}")
        if st.session_state.model:
            st.markdown(f"**Model:** {st.session_state.model}")
        if st.session_state.serial:
            st.markdown(f"**Serial:** {st.session_state.serial}")

# Main app header
col1, col2 = st.columns([6, 1])

with col1:
    st.title("Gearhead AI")
    st.caption("Expert Equipment Diagnostics & Troubleshooting")

with col2:
    # Dark mode toggle at top right
    if st.button("Theme", key="theme_toggle", help="Toggle dark/light mode"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Action buttons below title
col1, col2, col3, col4 = st.columns([1, 1, 1, 3])

def new_chat():
    st.session_state.chat_history = []
    st.session_state.current_input = ""
    st.session_state.message_counter = 0

def save_chat():
    if st.session_state.chat_history:
        # Create saves directory if it doesn't exist
        saves_dir = Path("chat_saves")
        saves_dir.mkdir(exist_ok=True)

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chat_{timestamp}.json"
        filepath = saves_dir / filename

        # Prepare chat data
        chat_data = {
            "timestamp": timestamp,
            "equipment": {
                "make": st.session_state.make,
                "model": st.session_state.model,
                "serial": st.session_state.serial
            },
            "messages": st.session_state.chat_history
        }

        # Save to file
        with open(filepath, 'w') as f:
            json.dump(chat_data, f, indent=2)

        st.success(f"Chat saved to {filename}")
    else:
        st.warning("No chat history to save")

def print_chat():
    if st.session_state.chat_history:
        # Create a printable version
        print_content = f"""
# Gearhead AI Chat Session
**Date:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

## Equipment Information
- **Make:** {st.session_state.make}
- **Model:** {st.session_state.model}
- **Serial:** {st.session_state.serial}

## Conversation
"""
        for msg in st.session_state.chat_history:
            role = "User" if msg["role"] == "user" else "Gearhead"
            print_content += f"\n {role}\n{msg['content']}\n"

        st.download_button(
            label="Download Chat",
            data=print_content,
            file_name=f"gearhead_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md",
            mime="text/markdown",
            key="download_chat"
        )
    else:
        st.warning("No chat history to print")

with col1:
    if st.button("New Chat", use_container_width=True):
        new_chat()
        st.rerun()

with col2:
    if st.button("Save", use_container_width=True):
        save_chat()

with col3:
    print_chat()

st.divider()

# Chat display area
chat_container = st.container()

with chat_container:
    if st.session_state.chat_history:
        for message in st.session_state.chat_history:
            if message["role"] == "user":
                st.markdown(f'<div class="chat-message user-message"><strong>You:</strong><br>{message["content"]}</div>', unsafe_allow_html=True)
            else:
                # Display assistant message
                st.markdown(f'<div class="chat-message assistant-message"><strong>Gearhead:</strong><br>{message["content"]}</div>', unsafe_allow_html=True)

                # Display citations if available
                if "citations" in message and message["citations"]:
                    with st.expander("📚 References & Sources", expanded=False):
                        st.markdown("**Manual Citations:**")
                        citation_text = format_citations(message["citations"])
                        st.markdown(citation_text)
    else:
        st.info("👋 Hi, I'm Gearhead! Ask me anything about equipment diagnostics and troubleshooting.")

st.divider()

# Input area
st.markdown("### Ask Gearhead ###")

# Text input (persistent)
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_area(
        "Type your question here...",
        value=st.session_state.current_input,
        key=f"text_input_{st.session_state.message_counter}",
        height=100,
        placeholder="e.g., My scissor lift won't raise. How do I diagnose this?"
    )

with col2:
    st.markdown("<br>", unsafe_allow_html=True)
    send_button = st.button("Send", use_container_width=True, type="primary")

    # Voice input placeholder (browser-based)
    st.markdown("<br>", unsafe_allow_html=True)
    voice_placeholder = st.button("Voice", use_container_width=True, disabled=True, help="Voice input coming soon")

# Process input
if send_button and user_input.strip():
    # Add equipment context if available
    equipment_context = ""
    if st.session_state.make and st.session_state.make != "Select Make":
        equipment_context = f"\n\nEquipment Details:\n- Make: {st.session_state.make}"
        if st.session_state.model:
            equipment_context += f"\n- Model: {st.session_state.model}"
        if st.session_state.serial:
            equipment_context += f"\n- Serial: {st.session_state.serial}"

    # Add user message to history
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_input
    })

    # Call Ollama API with RAG
    with st.spinner("🔍 Searching manuals and consulting Gearhead..."):
        try:
            # Search knowledge base for relevant context
            rag_context = ""
            citations = []

            if st.session_state.chroma_collection is not None:
                search_results = search_knowledge_base(user_input, n_results=3)

                if search_results and search_results.get("documents"):
                    # Build context from retrieved documents
                    rag_context = "\n\nRelevant Manual Sections:\n"
                    for i, (doc, meta) in enumerate(zip(
                        search_results["documents"][0],
                        search_results["metadatas"][0]
                    ), 1):
                        rag_context += f"\n[Source {i}] {meta.get('filename', 'Unknown')}, Page {meta.get('page_number', 'N/A')}:\n{doc}\n"
                        citations.append(meta)

            # Combine all context
            full_input = user_input + equipment_context + rag_context

            # Prepare messages for Ollama
            messages_for_ollama = []
            for msg in st.session_state.chat_history[:-1]:
                # Only include content, not citations
                messages_for_ollama.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

            messages_for_ollama.append({"role": "user", "content": full_input})

            # Call Ollama
            response = ollama.chat(
                model='gearhead',
                messages=messages_for_ollama
            )

            assistant_message = response['message']['content']

            # Add assistant response to history with citations
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": assistant_message,
                "citations": citations if citations else []
            })

            # Clear input and increment counter
            st.session_state.current_input = ""
            st.session_state.message_counter += 1

            st.rerun()

        except Exception as e:
            st.error(f"Error communicating with Gearhead: {str(e)}")
            st.info("Make sure Ollama is running and the 'gearhead' model is available.")

# Footer
st.divider()
st.caption("Powered by Gearhead AI • Built with Streamlit")
