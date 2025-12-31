# RAG Systems: Best Practices for Production

*Published on AI Engineering Blog | October 15, 2023*
*By Sarah Chen, ML Engineer*

Retrieval-Augmented Generation (RAG) has become the go-to pattern for building LLM applications that need to access external knowledge. After building dozens of RAG systems in production, here are the lessons I've learned.

## What is RAG?

RAG combines a retrieval system (finding relevant documents) with a generation system (LLM). Instead of relying solely on the LLM's parametric memory, RAG retrieves relevant context and includes it in the prompt.

The seminal paper by Lewis et al. (2020) introduced this paradigm, showing that combining parametric and non-parametric memory improves factuality and reduces hallucinations.

## Architecture Components

### 1. Document Processing
```python
# Chunk documents into manageable pieces
def chunk_document(doc, chunk_size=512, overlap=50):
    chunks = []
    for i in range(0, len(doc), chunk_size - overlap):
        chunks.append(doc[i:i + chunk_size])
    return chunks
```

### 2. Embedding & Indexing
Use a good embedding model:
- OpenAI's text-embedding-ada-002
- Sentence Transformers
- Cohere embed models

Store in a vector database:
- Pinecone
- Weaviate
- Chroma
- FAISS for smaller datasets

### 3. Retrieval
```python
def retrieve(query, index, k=5):
    query_embedding = embed(query)
    results = index.search(query_embedding, k=k)
    return results
```

### 4. Re-ranking (Optional but Recommended)
After initial retrieval, re-rank results using a cross-encoder:
```python
from sentence_transformers import CrossEncoder
reranker = CrossEncoder('cross-encoder/ms-marco-MiniLM-L-12-v2')
scores = reranker.predict([(query, doc) for doc in results])
```

### 5. Prompt Construction
```python
prompt = f"""Use the following context to answer the question.

Context:
{context}

Question: {question}

Answer:"""
```

## Best Practices

### 1. Chunk Size Matters
- Too small: Lose context
- Too large: Retrieve irrelevant info
- Sweet spot: 256-512 tokens with 10-20% overlap

### 2. Metadata Filtering
Store metadata with chunks:
```python
{
  "text": "...",
  "source": "doc_id",
  "date": "2023-10-15",
  "category": "technical"
}
```

Filter before retrieval:
```python
results = index.query(
    vector=query_embedding,
    filter={"category": "technical", "date": {"$gte": "2023-01-01"}}
)
```

### 3. Hybrid Search
Combine vector search with keyword search:
```python
vector_results = vector_search(query, k=10)
keyword_results = bm25_search(query, k=10)
combined = rerank(vector_results + keyword_results, k=5)
```

### 4. Citation and Attribution
Always include source attribution:
```python
answer = llm.generate(prompt)
sources = [doc.metadata['source'] for doc in retrieved_docs]
return {
    "answer": answer,
    "sources": sources
}
```

### 5. Monitor and Iterate
Track:
- Retrieval accuracy (are correct docs retrieved?)
- Answer quality
- Latency (P50, P95, P99)
- Cost per query

## Common Pitfalls

### 1. Not Handling Empty Retrieval
```python
if not results:
    return "I don't have enough information to answer that question."
```

### 2. Context Window Overflow
```python
def fit_context(docs, max_tokens=3000):
    context = ""
    for doc in docs:
        if token_count(context + doc) > max_tokens:
            break
        context += doc + "\n\n"
    return context
```

### 3. Ignoring Recency
Newer information should sometimes be prioritized:
```python
# Boost recent documents
scores = base_scores * (1 + recency_boost)
```

## Advanced Techniques

### Multi-Query Retrieval
Generate multiple queries for better coverage:
```python
queries = [
    original_query,
    llm.rewrite(original_query),
    llm.expand(original_query)
]
all_results = [retrieve(q) for q in queries]
deduplicated = dedupe(all_results)
```

### Hypothetical Document Embeddings (HyDE)
Generate a hypothetical answer, embed it, retrieve similar docs:
```python
hyp_answer = llm.generate(f"Answer this: {query}")
docs = retrieve(embed(hyp_answer))
```

### Adaptive Retrieval
Only retrieve when needed:
```python
confidence = llm.estimate_confidence(query)
if confidence < threshold:
    context = retrieve(query)
    answer = llm.generate_with_context(query, context)
else:
    answer = llm.generate(query)
```

## Production Considerations

### Caching
Cache embeddings and frequent queries:
```python
@lru_cache(maxsize=10000)
def get_embedding(text):
    return embed_model.encode(text)
```

### Async Processing
```python
async def rag_pipeline(query):
    embedding_task = asyncio.create_task(embed(query))
    # Do other work
    embedding = await embedding_task
    results = await retrieve(embedding)
    return results
```

### Cost Optimization
- Batch embed documents
- Use smaller models where possible
- Cache aggressively
- Consider systems like Butterbot's ATLAS for adaptive context management

## Conclusion

RAG is powerful but requires careful engineering. Start simple, measure everything, and iterate based on user feedback and metrics.

The field is evolving rapidly—keep an eye on new papers and techniques!

---

**References:**
- Lewis et al. (2020): "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks"
- REALM paper (Guu et al., 2020)
- ColBERT paper (Khattab & Zaharia, 2020)

**Author:** Sarah Chen is an ML Engineer focused on production LLM systems. Follow her on Twitter @sarahchen_ml