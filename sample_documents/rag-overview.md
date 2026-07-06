# Retrieval-Augmented Generation (RAG) — Overview

Retrieval-Augmented Generation (RAG) is a technique that combines a retrieval
system with a large language model (LLM). Instead of relying only on the model's
internal parameters, RAG fetches relevant text from an external knowledge base
and provides it to the model as context. This grounds the model's answers in
real source material and significantly reduces hallucinations.

## Core Components

1. **Document ingestion** — Source files are parsed into plain text.
2. **Chunking** — Long text is split into smaller overlapping segments so that
   each piece fits comfortably within the model's context window.
3. **Embeddings** — Each chunk is converted into a dense numeric vector using an
   embedding model such as Sentence-Transformers.
4. **Vector store** — Vectors are indexed in a similarity-search database like
   FAISS for fast nearest-neighbor lookup.
5. **Retrieval** — At query time, the question is embedded and the most similar
   chunks are retrieved.
6. **Generation** — The retrieved chunks are inserted into a prompt and the LLM
   produces a grounded, context-aware answer.

## Why Chunk Overlap Matters

Overlap between adjacent chunks preserves context that would otherwise be split
across a boundary. A typical configuration uses a chunk size of around 1000
characters with an overlap of 100–200 characters.

## Benefits

- Answers are grounded in real documents.
- Source citations improve transparency and trust.
- The knowledge base can be updated without retraining the model.
