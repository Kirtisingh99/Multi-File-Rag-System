"""Prompt templates for the RAG chat flow.

Centralizing prompts keeps them easy to review and tune. The context block is
built from retrieved chunks and injected into the user prompt.
"""

from __future__ import annotations

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions strictly using the "
    "provided context extracted from the user's documents.\n"
    "Rules:\n"
    "1. Base your answer only on the context. Do not use outside knowledge.\n"
    "2. If the context does not contain the answer, say you could not find it "
    "in the provided documents.\n"
    "3. Be concise, accurate, and cite the relevant source numbers like [1], "
    "[2] where appropriate.\n"
)


def build_context_block(snippets: list[str]) -> str:
    """Format retrieved chunks into a numbered context block."""
    if not snippets:
        return "(no context available)"
    return "\n\n".join(f"[{i}] {snippet}" for i, snippet in enumerate(snippets, start=1))


def build_user_prompt(question: str, context_block: str) -> str:
    """Assemble the final user prompt from the question and context."""
    return (
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n\n"
        "Answer the question using only the context above."
    )
