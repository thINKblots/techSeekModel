#!/usr/bin/env python3
"""
PDF Indexing Script for Gearhead AI Assistant
Uses ChromaDB to create a vector database from PDF manuals and documentation
"""

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import pypdf
from pathlib import Path
import argparse
import sys
from typing import List, Dict, Tuple
from datetime import datetime
import hashlib
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('indexing.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class PDFIndexer:
    """Handles PDF document indexing into ChromaDB"""

    def __init__(
        self,
        pdf_directory: str = "pdfs",
        chroma_directory: str = "chroma_db",
        collection_name: str = "equipment_manuals",
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """
        Initialize the PDF indexer

        Args:
            pdf_directory: Directory containing PDF files to index
            chroma_directory: Directory to store ChromaDB data
            collection_name: Name of the ChromaDB collection
            chunk_size: Size of text chunks in characters
            chunk_overlap: Overlap between chunks in characters
        """
        self.pdf_directory = Path(pdf_directory)
        self.chroma_directory = Path(chroma_directory)
        self.collection_name = collection_name
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Create directories if they don't exist
        self.pdf_directory.mkdir(exist_ok=True)
        self.chroma_directory.mkdir(exist_ok=True)

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(self.chroma_directory),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Use default embedding function (all-MiniLM-L6-v2)
        self.embedding_function = embedding_functions.DefaultEmbeddingFunction()

        # Get or create collection
        try:
            self.collection = self.client.get_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function
            )
            logger.info(f"Using existing collection: {self.collection_name}")
        except Exception:
            self.collection = self.client.create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function,
                metadata={"description": "Equipment manuals and documentation"}
            )
            logger.info(f"Created new collection: {self.collection_name}")

    def extract_text_from_pdf(self, pdf_path: Path) -> Tuple[List[Tuple[str, int]], Dict]:
        """
        Extract text from a PDF file with page tracking

        Args:
            pdf_path: Path to PDF file

        Returns:
            Tuple of (list of (page_text, page_num), metadata)
        """
        try:
            reader = pypdf.PdfReader(str(pdf_path))
            pages_with_text = []

            # Extract metadata
            metadata = {
                "filename": pdf_path.name,
                "path": str(pdf_path),
                "num_pages": len(reader.pages),
                "indexed_date": datetime.now().isoformat()
            }

            # Add PDF metadata if available
            if reader.metadata:
                if reader.metadata.title:
                    metadata["title"] = reader.metadata.title
                if reader.metadata.author:
                    metadata["author"] = reader.metadata.author
                if reader.metadata.subject:
                    metadata["subject"] = reader.metadata.subject

            # Extract text from all pages with page numbers
            total_chars = 0
            for page_num, page in enumerate(reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        pages_with_text.append((page_text, page_num))
                        total_chars += len(page_text)
                except Exception as e:
                    logger.warning(f"Error extracting page {page_num} from {pdf_path.name}: {e}")

            logger.info(f"Extracted {total_chars} characters from {pdf_path.name} ({len(pages_with_text)} pages)")
            return pages_with_text, metadata

        except Exception as e:
            logger.error(f"Error reading PDF {pdf_path.name}: {e}")
            return [], {}

    def chunk_text_by_pages(self, pages_with_text: List[Tuple[str, int]], metadata: Dict) -> List[Tuple[str, Dict]]:
        """
        Split text into overlapping chunks while tracking page numbers

        Args:
            pages_with_text: List of (page_text, page_num) tuples
            metadata: Metadata to attach to each chunk

        Returns:
            List of (chunk_text, chunk_metadata) tuples
        """
        chunks = []

        if not pages_with_text:
            return chunks

        chunk_num = 0

        # Process each page
        for page_text, page_num in pages_with_text:
            # Split page into chunks if it's too large
            page_length = len(page_text)

            if page_length <= self.chunk_size:
                # Entire page fits in one chunk
                chunk_metadata = metadata.copy()
                chunk_metadata.update({
                    "chunk_num": chunk_num,
                    "page_number": page_num,
                    "page_start": page_num,
                    "page_end": page_num,
                    "chunk_size": page_length
                })
                chunks.append((page_text, chunk_metadata))
                chunk_num += 1
            else:
                # Split page into multiple chunks
                start = 0
                while start < page_length:
                    end = min(start + self.chunk_size, page_length)
                    chunk = page_text[start:end]

                    chunk_metadata = metadata.copy()
                    chunk_metadata.update({
                        "chunk_num": chunk_num,
                        "page_number": page_num,
                        "page_start": page_num,
                        "page_end": page_num,
                        "chunk_size": len(chunk),
                        "page_chunk": True  # Indicates chunk is part of a larger page
                    })

                    chunks.append((chunk, chunk_metadata))
                    chunk_num += 1
                    start = end - self.chunk_overlap if end < page_length else page_length

        logger.info(f"Created {len(chunks)} chunks from {metadata.get('filename', 'document')}")
        return chunks

    def generate_chunk_id(self, filename: str, chunk_num: int) -> str:
        """
        Generate a unique ID for a chunk

        Args:
            filename: Name of source file
            chunk_num: Chunk number

        Returns:
            Unique ID string
        """
        # Create hash from filename and chunk number
        content = f"{filename}_{chunk_num}"
        return hashlib.md5(content.encode()).hexdigest()

    def index_pdf(self, pdf_path: Path) -> int:
        """
        Index a single PDF file

        Args:
            pdf_path: Path to PDF file

        Returns:
            Number of chunks indexed
        """
        logger.info(f"Indexing: {pdf_path.name}")

        # Extract text with page numbers
        pages_with_text, metadata = self.extract_text_from_pdf(pdf_path)

        if not pages_with_text:
            logger.warning(f"No text extracted from {pdf_path.name}, skipping")
            return 0

        # Chunk text by pages
        chunks = self.chunk_text_by_pages(pages_with_text, metadata)

        if not chunks:
            logger.warning(f"No chunks created from {pdf_path.name}, skipping")
            return 0

        # Prepare data for ChromaDB
        documents = [chunk[0] for chunk in chunks]
        metadatas = [chunk[1] for chunk in chunks]
        ids = [
            self.generate_chunk_id(pdf_path.name, chunk[1]["chunk_num"])
            for chunk in chunks
        ]

        # Add to collection in batches
        batch_size = 100
        for i in range(0, len(documents), batch_size):
            batch_docs = documents[i:i + batch_size]
            batch_metas = metadatas[i:i + batch_size]
            batch_ids = ids[i:i + batch_size]

            try:
                self.collection.add(
                    documents=batch_docs,
                    metadatas=batch_metas,
                    ids=batch_ids
                )
                logger.info(f"Added batch {i // batch_size + 1} ({len(batch_docs)} chunks)")
            except Exception as e:
                logger.error(f"Error adding batch to collection: {e}")

        logger.info(f"Successfully indexed {pdf_path.name} - {len(chunks)} chunks")
        return len(chunks)

    def index_all_pdfs(self) -> Dict:
        """
        Index all PDFs in the PDF directory

        Returns:
            Dictionary with indexing statistics
        """
        pdf_files = list(self.pdf_directory.glob("*.pdf"))

        if not pdf_files:
            logger.warning(f"No PDF files found in {self.pdf_directory}")
            return {
                "total_files": 0,
                "total_chunks": 0,
                "successful": 0,
                "failed": 0
            }

        logger.info(f"Found {len(pdf_files)} PDF files to index")

        stats = {
            "total_files": len(pdf_files),
            "total_chunks": 0,
            "successful": 0,
            "failed": 0,
            "files": []
        }

        for pdf_path in pdf_files:
            try:
                num_chunks = self.index_pdf(pdf_path)
                if num_chunks > 0:
                    stats["successful"] += 1
                    stats["total_chunks"] += num_chunks
                    stats["files"].append({
                        "filename": pdf_path.name,
                        "chunks": num_chunks,
                        "status": "success"
                    })
                else:
                    stats["failed"] += 1
                    stats["files"].append({
                        "filename": pdf_path.name,
                        "chunks": 0,
                        "status": "no_content"
                    })
            except Exception as e:
                logger.error(f"Failed to index {pdf_path.name}: {e}")
                stats["failed"] += 1
                stats["files"].append({
                    "filename": pdf_path.name,
                    "chunks": 0,
                    "status": "error",
                    "error": str(e)
                })

        return stats

    def search(self, query: str, n_results: int = 5) -> Dict:
        """
        Search the indexed documents

        Args:
            query: Search query
            n_results: Number of results to return

        Returns:
            Dictionary with search results
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results
            )
            return results
        except Exception as e:
            logger.error(f"Search error: {e}")
            return {}

    def get_stats(self) -> Dict:
        """
        Get collection statistics

        Returns:
            Dictionary with collection stats
        """
        try:
            count = self.collection.count()
            return {
                "collection_name": self.collection_name,
                "total_chunks": count,
                "database_path": str(self.chroma_directory)
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}

    def reset_collection(self):
        """Delete all documents from the collection"""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Deleted collection: {self.collection_name}")

            # Recreate collection
            self.collection = self.client.create_collection(
                name=self.collection_name,
                embedding_function=self.embedding_function,
                metadata={"description": "Equipment manuals and documentation"}
            )
            logger.info(f"Recreated collection: {self.collection_name}")
        except Exception as e:
            logger.error(f"Error resetting collection: {e}")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Index PDF files into ChromaDB for Gearhead AI Assistant"
    )
    parser.add_argument(
        "--pdf-dir",
        default="pdfs",
        help="Directory containing PDF files (default: pdfs)"
    )
    parser.add_argument(
        "--db-dir",
        default="chroma_db",
        help="Directory for ChromaDB storage (default: chroma_db)"
    )
    parser.add_argument(
        "--collection",
        default="equipment_manuals",
        help="Collection name (default: equipment_manuals)"
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=1000,
        help="Chunk size in characters (default: 1000)"
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=200,
        help="Chunk overlap in characters (default: 200)"
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Reset collection before indexing"
    )
    parser.add_argument(
        "--search",
        type=str,
        help="Search query to test the index"
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Show collection statistics"
    )

    args = parser.parse_args()

    # Initialize indexer
    indexer = PDFIndexer(
        pdf_directory=args.pdf_dir,
        chroma_directory=args.db_dir,
        collection_name=args.collection,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap
    )

    # Handle reset
    if args.reset:
        logger.info("Resetting collection...")
        indexer.reset_collection()

    # Handle search
    if args.search:
        logger.info(f"Searching for: {args.search}")
        results = indexer.search(args.search)
        print("\n=== Search Results ===")
        if results.get("documents"):
            for i, (doc, meta) in enumerate(zip(results["documents"][0], results["metadatas"][0]), 1):
                print(f"\n--- Result {i} ---")
                print(f"File: {meta.get('filename', 'Unknown')}")
                print(f"Page info: Chunk {meta.get('chunk_num', 'N/A')}")
                print(f"Content preview: {doc[:200]}...")
        else:
            print("No results found")
        return

    # Handle stats
    if args.stats:
        stats = indexer.get_stats()
        print("\n=== Collection Statistics ===")
        for key, value in stats.items():
            print(f"{key}: {value}")
        return

    # Index PDFs
    logger.info("Starting PDF indexing...")
    start_time = datetime.now()

    stats = indexer.index_all_pdfs()

    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()

    # Print summary
    print("\n" + "=" * 60)
    print("INDEXING SUMMARY")
    print("=" * 60)
    print(f"Total PDFs found: {stats['total_files']}")
    print(f"Successfully indexed: {stats['successful']}")
    print(f"Failed: {stats['failed']}")
    print(f"Total chunks created: {stats['total_chunks']}")
    print(f"Duration: {duration:.2f} seconds")
    print("=" * 60)

    if stats['files']:
        print("\nDetailed Results:")
        for file_info in stats['files']:
            status_icon = "✓" if file_info['status'] == 'success' else "✗"
            print(f"{status_icon} {file_info['filename']}: {file_info['chunks']} chunks ({file_info['status']})")

    print(f"\nDatabase location: {indexer.chroma_directory}")
    print(f"Collection name: {indexer.collection_name}")
    print("\nIndexing complete! Check indexing.log for details.")


if __name__ == "__main__":
    main()
