# Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks

**arXiv ID:** 2005.11401
**Submitted:** May 22, 2020 | **Last Revised:** April 12, 2021
**Venue:** NeurIPS 2020

**Authors:** Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, Vladimir Karpukhin, Naman Goyal, Heinrich Küttler, Mike Lewis, Wen-tau Yih, Tim Rocktäschel, Sebastian Riedel, Douwe Kiela

**Affiliations:** Facebook AI Research, University College London, New York University

---

## Abstract

Large pre-trained language models have been shown to store factual knowledge in their parameters, and achieve state-of-the-art results when fine-tuned on downstream NLP tasks. However, their ability to access and precisely manipulate knowledge is still limited, and hence on knowledge-intensive tasks, their performance lags behind task-specific architectures. Additionally, providing provenance for their decisions and updating their world knowledge remain open research problems. Pre-trained models with a differentiable access mechanism to explicit non-parametric memory can overcome this issue, but have so far been only investigated for extractive downstream tasks.

We explore a general-fine-tuning recipe for retrieval-augmented generation (RAG) — models which combine pre-trained parametric and non-parametric memory for language generation. We introduce RAG models where the parametric memory is a pre-trained seq2seq model and the non-parametric memory is a dense vector index of Wikipedia, accessed with a pre-trained neural retriever. We compare two RAG formulations, one which conditions on the same retrieved passages across the whole generated sequence, and another which can use different passages per token. We fine-tune and evaluate our models on a wide range of knowledge-intensive NLP tasks and set the state-of-the-art on three open domain QA tasks, outperforming parametric seq2seq models and task-specific retrieve-and-extract architectures. For language generation tasks, we find that RAG models generate more specific, diverse and factual language than a state-of-the-art parametric-only seq2seq baseline.

---

## 1. Introduction

Pre-trained neural language models have been shown to learn a substantial amount of in-depth knowledge from data. They can do so without any access to an external memory, as a parameterized implicit knowledge base. While this development is exciting, such models do have downsides: They cannot easily expand or revise their memory, can't straightforwardly provide insight into their predictions, and may produce "hallucinations". Hybrid models that combine parametric memory with non-parametric (i.e., retrieval-based) memories can address some of these issues because knowledge can be directly revised and expanded, and accessed knowledge can be inspected and interpreted.

Few prior works have investigated hybrid parametric/non-parametric models for seq2seq tasks, and most have used extractive models for downstream tasks. In this work, we bring hybrid parametric and non-parametric memory to generative seq2seq models, and investigate them for a wide variety of knowledge-intensive tasks.

We endow pre-trained, parametric-memory generation models with a non-parametric memory through a general-purpose fine-tuning approach which we refer to as retrieval-augmented generation (RAG). We build RAG models where the parametric memory is a pre-trained seq2seq transformer, and the non-parametric memory is a dense vector index of Wikipedia, accessed with a pre-trained neural retriever. We combine these components in a probabilistic model trained end-to-end.

---

## 2. Methods

### 2.1 Models

We explore two forms of RAG models, shown in Figure 1. Both use the same retriever (Dense Passage Retriever, DPR) and the same generator (BART), but differ in how they use the latent documents.

For a query x, we use Maximum Inner Product Search (MIPS) with a pre-trained bi-encoder (DPR) to find the top-K text passages from Wikipedia. For retrieval, we used the 21M passages from the December 2018 dump of English Wikipedia.

**RAG-Sequence Model:** Uses the same document to predict each target token. The model can be seen as generating from a "single best" document for a given question.

**RAG-Token Model:** Can predict each target token based on a different document. This allows the generator to choose content from several documents.

### 2.2 Training

We jointly train the retriever and generator components end-to-end. We train using only the gold standard answers, with no direct supervision on which documents should be retrieved. The model learns to retrieve documents that help it generate answers through latent variable marginalization.

---

## 3. Experiments

### 3.1 Open-domain Question Answering

We evaluate RAG on four open-domain QA datasets:
- Natural Questions (NQ)
- TriviaQA
- WebQuestions (WQ)
- CuratedTrec (CT)

Our RAG models achieve state-of-the-art results on all four datasets, significantly outperforming both parametric-only models and extract-then-read pipeline approaches.

**Results (Exact Match %):**

| Model | NQ | TriviaQA | WQ | CT |
|-------|----|----|----|----|
| T5-11B | 36.6 | - | 44.7 | - |
| REALM | 40.4 | - | 40.7 | 46.8 |
| **RAG-Sequence** | **44.5** | **56.8** | **45.2** | **60.0** |
| **RAG-Token** | 44.1 | 56.2 | 44.5 | 59.4 |

### 3.2 Abstractive Question Answering

For MSMARCO NLG, a dataset requiring generation of natural language answers from retrieved documents, RAG models achieve state-of-the-art performance, demonstrating their ability to synthesize information from multiple passages.

### 3.3 Jeopardy Question Generation

On Jeopardy question generation, RAG models show strong performance, generating more factual and specific questions compared to BART-large baseline.

### 3.4 Fact Verification

On the FEVER fact verification task, RAG achieves competitive accuracy (70.4%) although specialized models still perform better, showing room for improvement on multi-hop reasoning tasks.

---

## 4. Analysis

### 4.1 Retrieval Quality

We analyze the quality of documents retrieved by RAG. We find that higher retrieval accuracy correlates with better generation quality, and that RAG learns to retrieve documents relevant to the task through end-to-end training.

### 4.2 Generation Diversity and Factuality

We conduct human evaluations comparing RAG-generated text with BART-large baseline. Human evaluators find RAG outputs to be more factual (84% vs 69%) and more specific (82% vs 68%).

### 4.3 Effect of Retrieving More Documents

We experiment with varying K (number of retrieved documents). Performance generally improves with more documents up to K=10, then plateaus or slightly decreases, likely due to increased computational cost and noise.

### 4.4 RAG vs "Closed-Book" QA

RAG substantially outperforms closed-book models (parametric-only models without retrieval) across all tasks, demonstrating the value of explicit non-parametric memory.

---

## 5. Related Work

We discuss connections to:
- Open-domain question answering systems
- Memory-augmented neural networks
- Knowledge-grounded generation
- Retrieve-and-edit approaches

RAG differs from prior hybrid approaches in that it's (1) trained end-to-end, (2) uses retrieval for seq2seq generation rather than just extraction, and (3) uses dense retrieval rather than sparse methods like BM25 or TF-IDF.

---

## 6. Limitations

While RAG shows strong performance, some limitations remain:

1. **Computational cost**: RAG requires maintaining a large document index and performing retrieval for each example, increasing computational overhead.

2. **Retrieval errors**: When the retriever fails to find relevant documents, generation quality suffers. The model can sometimes "hallucinate" when retrieved documents don't contain sufficient information.

3. **Multi-hop reasoning**: On tasks requiring complex reasoning chains across multiple documents (like FEVER), RAG still lags behind specialized systems.

4. **Index staleness**: The Wikipedia index is static. Updating it requires re-indexing, though this is more tractable than retraining the entire parametric model.

---

## 7. Conclusion

We have presented RAG models, a versatile fine-tuning approach for retrieval-augmented generation that achieves state-of-the-art results on knowledge-intensive NLP tasks. RAG models combine the strengths of parametric and non-parametric memory, leading to generation that is more factual, specific, and diverse than parametric-only seq2seq models.

Future work could explore:
- Integrating RAG with larger pre-trained models
- Applying RAG to additional generation tasks
- Improving multi-hop reasoning capabilities
- Dynamic index updating mechanisms

---

## Acknowledgments

We thank members of the UCL NLP and Facebook AI Research teams for helpful discussions and feedback.

---

**References:** The paper cites extensive prior work in question answering, information retrieval, and neural generation.

---

**Note:** This paper has become highly influential in the field of retrieval-augmented generation, inspiring numerous follow-up works and practical applications. The core insight—that combining parametric neural models with non-parametric retrieval can improve factuality and knowledge access—has proven broadly applicable across many domains.

**Butterbot AI Research Connection:** While Butterbot's ATLAS project focuses on adaptive context management for efficiency, the RAG paradigm of combining retrieval with generation informs our DataForge product's approach to synthetic data generation and our Omniscope product's document understanding capabilities.