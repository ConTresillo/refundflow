import pytest

from app.chunking import ChunkingConfig, chunk_words, validate_chunking_config


def test_word_chunking_returns_stable_boundaries_and_overlap():
    config = ChunkingConfig(size_words=8, overlap_words=2)

    chunks = chunk_words("one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen", config)

    assert [(item.word_start, item.word_end) for item in chunks] == [(0, 8), (6, 14), (12, 17)]
    assert [item.overlap_words for item in chunks] == [0, 2, 2]
    assert chunks[0].text == "one two three four five six seven eight"
    assert chunks[1].text.startswith("seven eight nine")
    assert chunks[-1].text == "thirteen fourteen fifteen sixteen seventeen"


def test_chunking_config_rejects_invalid_bounds():
    for size, overlap in [(7, 0), (129, 0), (16, 9), (16, -1)]:
        with pytest.raises(ValueError):
            validate_chunking_config(size, overlap)
    with pytest.raises(TypeError):
        validate_chunking_config(True, 0)


def test_empty_and_short_text_stay_one_chunk():
    config = ChunkingConfig(size_words=8, overlap_words=2)

    assert chunk_words("", config) == ()
    chunks = chunk_words("one two three", config)
    assert len(chunks) == 1
    assert (chunks[0].word_start, chunks[0].word_end, chunks[0].text) == (0, 3, "one two three")
