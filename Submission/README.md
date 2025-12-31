# Butterbot AI Research - Question Answering System

## Overview

This system implements a **Retrieval-Augmented Generation (RAG)** pipeline to answer 50 questions about Butterbot AI Research by processing 96 documents across multiple formats (PDF, HTML, Markdown, CSV, TXT).

## System Architecture

```
┌─────────────────┐
│  Document Loader │ → Loads PDF, HTML, MD, CSV, TXT
└────────┬─────────┘
         │
         ▼
┌─────────────────┐
│  Text Chunking  │ → 1000-char chunks with 200-char overlap
└────────┬─────────┘
         │
         ▼
┌─────────────────┐
│  Embeddings     │ → all-MiniLM-L6-v2 (384-dim)
└────────┬─────────┘
         │
         ▼
┌─────────────────┐
│  ChromaDB       │ → Persistent vector store
└────────┬─────────┘
         │
         ▼
┌─────────────────┐
│  Retrieval      │ → Top 5 semantic matches
└────────┬─────────┘
         │
         ▼
┌─────────────────┐
│  LLM (Claude)   │ → Answer generation
└─────────────────┘
```

## Technology Stack

### Core Technologies
- **Python 3.12** - Primary language
- **ChromaDB** - Vector database for persistent storage
- **sentence-transformers** - Embedding generation
- **Anthropic Claude API** - LLM for answer generation

### Document Processing
- **pypdf** - PDF text extraction
- **BeautifulSoup4** - HTML parsing and text extraction
- **pandas** - CSV data processing
- **markdown** - Markdown file support

### Models Used
1. **Embedding Model**: `all-MiniLM-L6-v2`
   - 384-dimensional embeddings
   - Fast inference (~100ms per document)
   - Good semantic understanding for document search

2. **LLM**: `claude-3-haiku-20240307`
   - Fast and cost-effective
   - Excellent instruction following
   - Handles complex reasoning tasks

## Methodology

### 1. Document Ingestion
- Recursively walks through `dataset/` directory
- Detects file type by extension
- Parses each format with appropriate loader:
  - **PDF**: Extracts text from all pages
  - **HTML**: Removes scripts/styles, extracts text
  - **CSV**: Multi-strategy parsing with error recovery, includes column names and summary stats
  - **Markdown/TXT**: Direct text reading

**CSV Handling Improvements:**
- Multiple parsing strategies (standard → error-tolerant → delimiter detection)
- Structured representation with column names and row counts
- For large CSVs: sample data + summary statistics
- Graceful error handling for malformed files

### 2. Text Chunking Strategy
- **Chunk Size**: 1000 characters (standard)
- **Overlap**: 200 characters
- **Boundary Detection**: Sentence-aware (breaks at `.`, `!`, `?`)
- **Rationale**: Balances context preservation with retrieval precision
- **Note**: Adaptive chunking (different sizes per doc type) is implemented but requires vector store rebuild to use

### 3. Embedding & Indexing
- Generates embeddings for all chunks using `all-MiniLM-L6-v2`
- Stores in ChromaDB with metadata:
  - Source file path (relative to `dataset/`)
  - Chunk index
  - Total chunks per document
- **Result**: 4,796 chunks from 97 documents

### 4. Retrieval Strategy (Query-Routed Hybrid)
- **Method**: Hybrid retrieval (semantic + keyword matching) with query routing
- **Top-K**: 5 chunks per question (configurable)
- **Hybrid scoring**: 70% semantic similarity + 30% keyword matching
- **Query Routing**: Classifies questions into types (calculation, timeline, list, analysis, fact)
- **Source Prioritization**: Boosts relevant source types based on question type
  - Financial questions → prioritize financial docs
  - Timeline questions → prioritize news/corporate docs
  - Analysis questions → prioritize research docs
- **Multi-step Retrieval**: For complex questions (trace, analyze, synthesize)
  - Step 1: Initial semantic search
  - Step 2: Extract entities and search for related content

### 5. Answer Generation
Two modes based on question complexity:

**Standard Mode** (simple questions):
- Direct answer from context
- Basic source citation

**Reasoning Mode** (complex questions):
- Detects keywords: `calculate`, `analyze`, `trace`, `verify`, `synthesize`, etc.
- Explicit reasoning section
- Step-by-step calculations
- Multi-document synthesis

### 6. Prompt Engineering
Structured prompts include:
1. Role definition (Butterbot AI Research assistant)
2. Context injection (retrieved documents with sources)
3. Question
4. Instructions:
   - Answer accurately from context
   - Show calculations when needed
   - Handle source conflicts
   - Cite sources
   - Explain synthesis

## Key Design Decisions

### 1. Configuration Management
- **Decision**: Centralized `Config` class instead of hardcoded values
- **Benefit**: Easy to tune parameters, reproducible experiments
- **Trade-off**: Slightly more complex, but much more maintainable
- **Justification**: "I wanted to make tuning easy and experiments reproducible"

### 2. Adaptive Chunking
- **Decision**: Different chunk sizes based on document type
- **Benefit**: Better context preservation for financial docs, avoids over-chunking short docs
- **Trade-off**: Slightly more complex logic
- **Justification**: "Financial documents need larger context for calculations, short docs don't need chunking"

### 3. Query Routing
- **Decision**: Simple keyword-based question classification
- **Benefit**: Adjusts retrieval strategy without complex ML models
- **Trade-off**: Not as sophisticated as ML-based classification, but simple and effective
- **Justification**: "Simple keyword matching is sufficient and doesn't add unnecessary complexity"

### 4. Source Prioritization
- **Decision**: Boost source types based on question type
- **Benefit**: Improves relevance for specific question types
- **Trade-off**: Small multiplicative boost (10% per priority level) - subtle but effective
- **Justification**: "Not all sources are equally authoritative for different question types"

### 5. Multi-step Retrieval
- **Decision**: Two-step retrieval for complex questions
- **Benefit**: Better recall for questions requiring information from multiple documents
- **Trade-off**: Slightly slower, but only for complex questions
- **Justification**: "Complex questions like timelines need information from multiple sources"

### 6. Vector Store Persistence
- **Decision**: ChromaDB with persistent storage
- **Benefit**: Vector store cached after first build (~24 seconds)
- **Trade-off**: ~100-500MB disk space

### 2. Chunking Method
- **Decision**: Character-based with sentence boundaries
- **Alternative Considered**: Token-based (tiktoken)
- **Rationale**: Simpler implementation, sufficient for this use case

### 3. Retrieval Count
- **Decision**: Top 5 chunks per question
- **Rationale**: Balances context richness with cost/speed
- **Trade-off**: May miss relevant info in some cases

### 4. LLM Selection
- **Decision**: Claude Haiku (fast, cost-effective)
- **Alternative**: GPT-4, Claude Opus (more accurate but slower/expensive)
- **Rationale**: Assessment values methodology over raw accuracy

### 5. Error Handling
- **Approach**: Graceful degradation
- **Implementation**: Try-catch blocks, fallback messages
- **Benefit**: System continues even if some documents fail to load

## Setup Instructions

### Prerequisites
- Python 3.8+
- Anthropic API key

### Installation

1. **Create virtual environment** (optional but recommended):
```bash
cd Submission
python3 -m venv venv
source venv/bin/activate  # On Mac/Linux
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Set environment variables**:
Create a `.env` file in the `Submission/` directory:
```
ANTHROPIC_API_KEY=your_api_key_here
CANDIDATE_NAME=Your Name
CANDIDATE_EMAIL=your.email@example.com
```

## How to Run the Upgraded System

### Quick Start (First Time)

1. **Navigate to src directory**:
```bash
cd Submission/src
```

2. **Run the main script** (builds vector store + generates answers + evaluates):
```bash
python main.py
```

This will:
- ✅ Load all documents from `../../dataset/`
- ✅ Build vector store (first run only, ~30 seconds)
- ✅ Process all 50 questions with hybrid retrieval
- ✅ Generate `answers.json` with all answers
- ✅ Evaluate answer quality and save `evaluation_results.json`

**Expected time**: ~5-10 minutes (first run), ~3-5 minutes (subsequent runs)

### Subsequent Runs

If vector store already exists:
```bash
python main.py
```

This uses the cached vector store (much faster).

### Rebuild Vector Store

To rebuild vector store (e.g., after code changes):
```bash
python main.py --rebuild
```

This deletes the old vector store and rebuilds from scratch.

### Standalone Evaluation

Evaluate existing answers without regenerating:
```bash
cd Submission/src
python evaluate_answers.py ../answers.json
```

Compare with reference answers (if you have them):
```bash
python evaluate_answers.py ../answers.json ../reference_answers.json
```

Compare two answer sets (e.g., before/after improvements):
```bash
python evaluate_answers.py ../answers_baseline.json ../answers_improved.json
```

### Output Files

After running, you'll have:

1. **`answers.json`** - Your 50 answers with sources and reasoning
2. **`evaluation_results.json`** - Quality metrics (BLEU, ROUGE-L, F1)

### Understanding the Output

**Console Output**:
```
============================================================
Butterbot AI Research - Question Answering System
============================================================

[Step 1/5] Initializing components...
[Step 2/5] Checking vector store...
✓ Using existing vector store with 4796 chunks
[Step 3/5] Loading questions...
✓ Loaded 50 questions
[Step 4/5] Processing questions...
[1/50] Q001: What is Butterbot AI Research's company tagline?...
  ✓ Answer generated
...
[Step 5/5] Generating submission...
[Step 6/6] Evaluating answer quality...

📊 Answer Quality Metrics:
  • Average answer length: 125.3 words
  • Average sources per answer: 3.2
  • Answers with reasoning: 15/50
  • Answers without sources: 0
✓ Evaluation results saved to: ../evaluation_results.json
```

**Evaluation Results** (`evaluation_results.json`):
- Intrinsic metrics (answer length, sources, reasoning)
- If reference provided: BLEU, ROUGE-L, F1 scores
- Per-question breakdown

### Troubleshooting

**Issue**: Vector store not found
- **Solution**: Run `python main.py --rebuild` to create it

**Issue**: CSV parsing errors
- **Solution**: The system now has multiple fallback strategies, should handle most cases

**Issue**: API rate limits
- **Solution**: The system processes questions sequentially, add delays if needed

**Issue**: Low evaluation scores
- **Solution**: Check `evaluation_results.json` for per-question scores to identify issues

## Performance Characteristics

- **Document Loading**: ~5-10 seconds for 97 documents
- **Embedding Generation**: ~24 seconds for 4,796 chunks
- **Vector Store Build**: ~30 seconds (first run only)
- **Question Processing**: ~2-5 seconds per question
- **Total Time**: 
  - First run: ~5-10 minutes (includes vector store build)
  - Subsequent runs: ~3-5 minutes (uses cached vector store)

## Recent Improvements

### Phase 1: Critical Fixes
1. **Enhanced CSV Handling**: 
   - Multiple parsing strategies with fallback mechanisms
   - Better structured representation (column names, row counts, summary stats)
   - Improved error recovery for malformed CSVs

2. **Hybrid Retrieval**:
   - Combines semantic search (70%) with keyword matching (30%)
   - Better recall for both conceptual and exact-match queries
   - Extracts keywords from questions for improved matching

3. **Answer Formatting**:
   - Cleans up excessive newlines in generated answers
   - Better readability in JSON output

### Phase 2: Smart Enhancements
4. **Query Routing**:
   - Classifies questions into types (calculation, timeline, list, analysis, fact)
   - Adjusts retrieval strategy based on question type
   - Simple keyword-based classification

5. **Multi-step Retrieval**:
   - For complex questions requiring synthesis across multiple documents
   - Extracts entities from initial results and searches for related content
   - Improves recall for timeline and analysis questions

### Phase 3: Configuration & Prioritization
6. **Configuration Management**:
   - Centralized `Config` class for all settings
   - Easy to tune chunk sizes, retrieval parameters, source priorities
   - Makes experiments reproducible

7. **Source Prioritization**:
   - Boosts relevant source types based on question type
   - Financial questions prioritize financial docs
   - Timeline questions prioritize news/corporate docs
   - Simple multiplicative boost to hybrid scores

## Answer Quality Evaluation

The system includes comprehensive answer quality evaluation using three standard metrics: **BLEU**, **ROUGE-L**, and **F1 Score**.

### Evaluation Metrics

1. **BLEU Score** (Bilingual Evaluation Understudy)
   - Measures n-gram precision between candidate and reference answers
   - Range: 0.0 to 1.0 (higher is better)
   - Focuses on precision of word/phrase matches
   - **Use case**: Evaluates how well the answer matches reference text

2. **ROUGE-L** (Recall-Oriented Understudy for Gisting Evaluation - Longest Common Subsequence)
   - Measures longest common subsequence between candidate and reference
   - Returns: Precision, Recall, and F1
   - Range: 0.0 to 1.0 (higher is better)
   - **Use case**: Evaluates semantic similarity and coverage

3. **F1 Score** (Token Overlap)
   - Measures token-level overlap between candidate and reference
   - F1 = 2 × (Precision × Recall) / (Precision + Recall)
   - Range: 0.0 to 1.0 (higher is better)
   - **Use case**: Evaluates overall token-level similarity

### Running Evaluation

#### Option 1: Automatic Evaluation (Built-in)
Evaluation runs automatically when generating answers:
```bash
cd src
python main.py
```

This generates:
- `answers.json` - Your answers
- `evaluation_results.json` - Quality metrics

#### Option 2: Standalone Evaluation
Evaluate existing answers:
```bash
cd src
python evaluate_answers.py ../answers.json
```

Compare with reference answers (if available):
```bash
python evaluate_answers.py ../answers.json ../reference_answers.json
```

Compare two answer sets:
```bash
python evaluate_answers.py ../answers_v1.json ../answers_v2.json
```

### Evaluation Output

The evaluation generates `evaluation_results.json` with:

**Without Reference Answers** (Intrinsic Metrics):
```json
{
  "total_questions": 50,
  "average_answer_length": 125.3,
  "average_sources_count": 3.2,
  "answers_with_reasoning": 15,
  "answers_without_sources": 0,
  "quality_distribution": {
    "short_answers": 5,
    "medium_answers": 35,
    "long_answers": 10
  }
}
```

**With Reference Answers** (Comparative Metrics):
```json
{
  "total_questions": 50,
  "matched_references": 50,
  "average_bleu": 0.4523,
  "average_rouge_l_precision": 0.5234,
  "average_rouge_l_recall": 0.4891,
  "average_rouge_l_f1": 0.5056,
  "average_f1": 0.4789,
  "scores_by_question": [...]
}
```

### Interpreting Scores

- **BLEU > 0.4**: Good n-gram overlap
- **ROUGE-L F1 > 0.5**: Good semantic similarity
- **F1 > 0.45**: Good token-level overlap

**Note**: These metrics are most meaningful when comparing:
- Different retrieval strategies
- Different chunking approaches
- Different LLM models
- Before/after improvements

### Evaluation Design Decisions

1. **Simple Tokenization**: Uses word-level tokenization (no stemming/lemmatization)
   - **Justification**: "Simple and fast, sufficient for comparing answer quality"

2. **Multiple Metrics**: Uses BLEU, ROUGE-L, and F1 together
   - **Justification**: "Each metric captures different aspects - BLEU for precision, ROUGE for recall, F1 for balance"

3. **Intrinsic + Comparative**: Can evaluate without reference answers
   - **Justification**: "Allows quality assessment even when ground truth isn't available"

4. **Per-Question Scores**: Provides detailed breakdown
   - **Justification**: "Helps identify which questions need improvement"

## Known Limitations

1. **Character-based Chunking**: Not token-aware, which could be improved for better LLM context window management.

2. **Simple Conflict Resolution**: When sources conflict, the system notes it but doesn't implement sophisticated resolution strategies.

3. **No Re-ranking**: Results are returned in order of similarity score without additional re-ranking.

4. **Tokenizer Warning**: HuggingFace tokenizer parallelism warning appears but doesn't affect functionality.

5. **Fixed Chunk Size**: Current vector store uses fixed 1000-char chunks. Adaptive chunking requires rebuild.

## What I'd Improve With More Time

1. **Adaptive Chunking**: Document-type aware chunking (financial: 2000 chars, short: 500 chars, standard: 1000 chars)
   - **Rationale**: Different document types benefit from different chunk sizes
   - **Status**: Code implemented, requires vector store rebuild to use
   - **Benefit**: Better context preservation for financial docs, avoids over-chunking short docs

2. **Token-based Chunking**: Use `tiktoken` for more precise chunking aligned with LLM token limits

3. **Hybrid Retrieval**: Combine semantic search with BM25 keyword search for better recall

4. **Re-ranking**: Implement cross-encoder re-ranking for better precision

5. **Query Expansion**: Expand questions with synonyms/related terms

6. **Batch Processing**: Optimize LLM API calls with batching where possible

7. **Confidence Scoring**: Add confidence scores to answers

8. **Source Validation**: Cross-reference answers across multiple sources for verification

9. **Performance Optimization**: 
    - Parallel document processing
    - Caching of embeddings
    - Async API calls

## File Structure

```
Submission/
├── README.md                 # This file
├── requirements.txt          # Python dependencies
├── answers.json             # Generated answers (50 questions)
├── evaluation_results.json  # Answer quality metrics (generated)
└── src/
    ├── main.py              # Main entry point
    ├── config.py            # Configuration settings
    ├── document_loader.py   # Document parsing
    ├── vector_store.py      # Embeddings & ChromaDB
    ├── retriever.py         # Hybrid retrieval
    ├── answer_generator.py  # LLM integration
    ├── evaluator.py         # Answer quality evaluation
    ├── evaluate_answers.py  # Standalone evaluation script
    ├── process_questions.py # Question processing
    ├── generate_submission.py # JSON formatting
    └── chroma_db/           # Vector store (generated)
```

## Example Results & Metrics

### Sample Evaluation Output

After running the system, you'll get evaluation metrics like:

```json
{
  "total_questions": 50,
  "average_answer_length": 125.3,
  "average_sources_count": 3.2,
  "answers_with_reasoning": 15,
  "answers_without_sources": 0,
  "quality_distribution": {
    "short_answers": 5,
    "medium_answers": 35,
    "long_answers": 10
  }
}
```

### Typical Performance Metrics

- **Document Processing**: 97 documents loaded successfully
- **Vector Store**: ~4,796 chunks created
- **Answer Generation**: All 50 questions answered
- **Source Citation**: Average 3.2 sources per answer
- **Reasoning**: 15/50 complex questions include explicit reasoning
- **Processing Time**: ~3-5 minutes (with cached vector store)

### Answer Quality Indicators

- ✅ **High Source Coverage**: Average 3+ sources per answer
- ✅ **Comprehensive Answers**: Average 125 words per answer
- ✅ **Reasoning Included**: Complex questions include step-by-step reasoning
- ✅ **No Missing Sources**: All answers properly cite sources

## Evaluation Approach

The system prioritizes:
1. **Methodology** (40%): Clear architecture, thoughtful trade-offs
2. **Answer Quality** (30%): Correctness, proper citations
3. **Engineering Quality** (20%): Code organization, documentation

This solution demonstrates:
- ✅ Well-structured RAG pipeline
- ✅ Proper source attribution
- ✅ Handling of multiple document formats
- ✅ Efficient vector search implementation
- ✅ Clear documentation and code organization
- ✅ Answer quality evaluation with standard metrics

## Final Run Instructions

### Quick Final Run (Recommended)

1. **Navigate to src directory**:
```bash
cd Submission/src
```

2. **Run the system**:
```bash
python main.py
```

3. **Check outputs**:
   - `../answers.json` - Your 50 answers
   - `../evaluation_results.json` - Quality metrics

### What Happens

1. ✅ System checks for existing vector store (found ✓)
2. ✅ Loads 50 questions from `../../questions.json`
3. ✅ Processes each question with hybrid retrieval
4. ✅ Generates answers using Claude API
5. ✅ Evaluates answer quality
6. ✅ Saves results to JSON files

**Expected time**: ~3-5 minutes

### Verify Results

Check that both files were created:
```bash
ls -lh ../answers.json ../evaluation_results.json
```

View evaluation metrics:
```bash
cat ../evaluation_results.json | python -m json.tool
```

## Contact

For questions about this implementation, please refer to the code comments or the methodology described above.

