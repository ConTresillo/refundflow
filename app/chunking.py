"""Deterministic, word-window chunking for the local RAG demonstration."""

from __future__ import annotations

from dataclasses import dataclass

MIN_CHUNK_WORDS = 8
MAX_CHUNK_WORDS = 128
MAX_CHUNK_OVERLAP_WORDS = 32


@dataclass(frozen=True)
class ChunkingConfig:
    """Validated word-count settings; no tokenizer or model is implied."""

    size_words: int
    overlap_words: int


@dataclass(frozen=True)
class WordChunk:
    """One normalized chunk and its half-open word range in the source."""

    ordinal: int
    word_start: int
    word_end: int
    overlap_words: int
    text: str


def validate_chunking_config(size_words: int, overlap_words: int) -> ChunkingConfig:
    """Validate bounded settings shared by preview and the real indexer."""

    if isinstance(size_words, bool) or not isinstance(size_words, int):
        raise TypeError("chunk size must be an integer word count")
    if isinstance(overlap_words, bool) or not isinstance(overlap_words, int):
        raise TypeError("chunk overlap must be an integer word count")
    if not MIN_CHUNK_WORDS <= size_words <= MAX_CHUNK_WORDS:
        raise ValueError(
            f"chunk size must be between {MIN_CHUNK_WORDS} and {MAX_CHUNK_WORDS} words"
        )
    max_overlap = min(MAX_CHUNK_OVERLAP_WORDS, size_words // 2)
    if not 0 <= overlap_words <= max_overlap:
        raise ValueError(f"overlap must be between 0 and {max_overlap} words for this size")
    return ChunkingConfig(size_words=size_words, overlap_words=overlap_words)


def chunk_words(text: str, config: ChunkingConfig) -> tuple[WordChunk, ...]:
    """Split normalized whitespace tokens into deterministic overlapping windows."""

    if not isinstance(text, str):
        raise TypeError("chunk input must be text")
    config = validate_chunking_config(config.size_words, config.overlap_words)
    words = text.split()
    if not words:
        return ()
    stride = config.size_words - config.overlap_words
    chunks: list[WordChunk] = []
    start = 0
    while start < len(words):
        end = min(start + config.size_words, len(words))
        chunks.append(
            WordChunk(
                ordinal=len(chunks) + 1,
                word_start=start,
                word_end=end,
                overlap_words=min(config.overlap_words, start),
                text=" ".join(words[start:end]),
            )
        )
        if end == len(words):
            break
        start += stride
    return tuple(chunks)
