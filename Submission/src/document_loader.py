"""
Document Loader Module
Handles loading and parsing of various file formats: PDF, HTML, Markdown, CSV, TXT
"""

import os
from pathlib import Path
from typing import List, Dict
import pandas as pd
from bs4 import BeautifulSoup
from pypdf import PdfReader
import markdown


class DocumentLoader:
    """Loads and parses documents from various formats"""
    
    def __init__(self, dataset_path: str = "../dataset"):
        self.dataset_path = Path(dataset_path)
    
    def load_markdown(self, file_path: Path) -> str:
        """Load and return content from markdown file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading markdown {file_path}: {e}")
            return ""
    
    def load_html(self, file_path: Path) -> str:
        """Load and extract text from HTML file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                soup = BeautifulSoup(f.read(), 'html.parser')
                # Remove script and style elements
                for script in soup(["script", "style"]):
                    script.decompose()
                return soup.get_text(separator=' ', strip=True)
        except Exception as e:
            print(f"Error loading HTML {file_path}: {e}")
            return ""
    
    def load_pdf(self, file_path: Path) -> str:
        """Load and extract text from PDF file"""
        try:
            reader = PdfReader(file_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            print(f"Error loading PDF {file_path}: {e}")
            return ""
    
    def load_csv(self, file_path: Path) -> str:
        """Load CSV and convert to readable text format with better error handling"""
        # Try multiple parsing strategies
        strategies = [
            # Strategy 1: Standard pandas
            lambda: pd.read_csv(file_path),
            # Strategy 2: Error-tolerant with skip bad lines
            lambda: pd.read_csv(file_path, on_bad_lines='skip', engine='python'),
            # Strategy 3: Error-tolerant with warnings
            lambda: pd.read_csv(file_path, on_bad_lines='warn', engine='python'),
            # Strategy 4: Manual delimiter detection
            lambda: pd.read_csv(file_path, sep=None, engine='python', on_bad_lines='skip'),
        ]
        
        df = None
        for i, strategy in enumerate(strategies, 1):
            try:
                df = strategy()
                if df is not None and not df.empty:
                    break
            except Exception as e:
                if i == len(strategies):
                    print(f"Error loading CSV {file_path} after all strategies: {e}")
                    return ""
                continue
        
        if df is None or df.empty:
            print(f"Warning: CSV {file_path} is empty or could not be parsed")
            return ""
        
        # Create structured text representation
        text = f"CSV File: {file_path.name}\n"
        text += f"Columns: {', '.join(df.columns.tolist())}\n"
        text += f"Rows: {len(df)}\n\n"
        
        # For small CSVs, include full data; for large ones, include sample + summary
        if len(df) <= 100:
            text += "Full Data:\n"
            text += df.to_string(index=False)
        else:
            text += "Sample (first 50 rows):\n"
            text += df.head(50).to_string(index=False)
            text += f"\n\n... ({len(df) - 50} more rows) ...\n\n"
            # Add summary statistics for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                text += "Summary Statistics:\n"
                text += df[numeric_cols].describe().to_string()
        
        return text
    
    def load_txt(self, file_path: Path) -> str:
        """Load plain text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error loading TXT {file_path}: {e}")
            return ""
    
    def load_document(self, file_path: Path) -> Dict[str, str]:
        """
        Load a document based on its file extension
        Returns dict with 'content' and 'source' (relative path from dataset/)
        """
        # Get relative path from dataset folder
        try:
            rel_path = file_path.relative_to(self.dataset_path)
            source = str(rel_path).replace('\\', '/')  # Normalize path separators
        except:
            source = str(file_path.name)
        
        suffix = file_path.suffix.lower()
        
        if suffix == '.md':
            content = self.load_markdown(file_path)
        elif suffix == '.html':
            content = self.load_html(file_path)
        elif suffix == '.pdf':
            content = self.load_pdf(file_path)
        elif suffix == '.csv':
            content = self.load_csv(file_path)
        elif suffix == '.txt':
            content = self.load_txt(file_path)
        else:
            print(f"Unknown file type: {file_path}")
            content = ""
        
        return {
            'content': content,
            'source': source,
            'file_path': str(file_path),
            'doc_type': self._get_doc_type(source)  # Add document type for adaptive chunking
        }
    
    def _get_doc_type(self, source: str) -> str:
        """Determine document type from source path"""
        if 'financial' in source.lower():
            return 'financial'
        elif 'corporate' in source.lower():
            return 'corporate'
        elif 'technical' in source.lower():
            return 'technical'
        elif 'research' in source.lower():
            return 'research'
        elif 'news-media' in source.lower():
            return 'news-media'
        elif 'academic-papers' in source.lower():
            return 'academic-papers'
        else:
            return 'standard'
    
    def load_all_documents(self) -> List[Dict[str, str]]:
        """Load all documents from the dataset folder"""
        documents = []
        
        # Walk through all subdirectories
        for root, dirs, files in os.walk(self.dataset_path):
            for file in files:
                file_path = Path(root) / file
                doc = self.load_document(file_path)
                if doc['content']:  # Only add if content was successfully loaded
                    documents.append(doc)
        
        print(f"Loaded {len(documents)} documents")
        return documents
    
    def chunk_text(self, text: str, source: str = None, chunk_size: int = None, chunk_overlap: int = 200) -> List[str]:
        """
        Adaptive chunking based on document type
        - Financial/CSV: Larger chunks (2000 chars)
        - Short docs: Smaller chunks (500 chars)
        - Standard: Default (1000 chars)
        """
        try:
            from .config import Config
        except ImportError:
            from config import Config
        
        # Determine chunk size based on source type
        if chunk_size is None:
            if source:
                if 'financial' in source.lower() or source.endswith('.csv'):
                    chunk_size = Config.CHUNK_SIZE_FINANCIAL
                elif len(text) < 2000:  # Short documents
                    chunk_size = Config.CHUNK_SIZE_SHORT
                else:
                    chunk_size = Config.CHUNK_SIZE_STANDARD
            else:
                chunk_size = Config.CHUNK_SIZE_STANDARD
        
        if chunk_overlap is None:
            chunk_overlap = Config.CHUNK_OVERLAP
        
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # Try to break at sentence boundary if not at end
            if end < len(text):
                # Look for sentence endings
                for punct in ['. ', '.\n', '! ', '!\n', '? ', '?\n']:
                    last_punct = chunk.rfind(punct)
                    if last_punct > chunk_size * 0.7:  # Only break if not too early
                        chunk = chunk[:last_punct + 1]
                        end = start + len(chunk)
                        break
            
            chunks.append(chunk.strip())
            start = end - chunk_overlap  # Overlap for context
        
        return chunks

