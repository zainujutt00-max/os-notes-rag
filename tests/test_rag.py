import pytest

from rag import Answer, Hit, answer, build_index, build_prompt, chunk_text, cosine, retrieve

VECTORS = {"q": [1, 0], "same": [1, 0], "same2": [2, 0], "mid": [1, 1], "other": [0, 1]}


def fake_embed(text):
    return VECTORS[text]


def make_index(*names):
    return [{"text": n, "source": f"{n}.txt", "vector": VECTORS[n]} for n in names]


def no_llm(prompt):
    raise AssertionError("llm must not be called")


def test_chunks_share_overlap():
    assert chunk_text("abcdefgh", 4, 2) == ["abcd", "cdef", "efgh"]


def test_last_chunk_is_not_inside_previous():
    assert chunk_text("abcde", 4, 2) == ["abcd", "cde"]


def test_zero_overlap_and_size_one():
    assert chunk_text("abc", 1, 0) == ["a", "b", "c"]


def test_empty_text():
    assert chunk_text("", 4, 1) == []


@pytest.mark.parametrize("size,overlap", [(0, 0), (-1, 0), (4, -1), (4, 4), (4, 5)])
def test_bad_settings(size, overlap):
    with pytest.raises(ValueError, match=r"^need size > 0 and 0 <= overlap < size$"):
        chunk_text("abc", size, overlap)


def test_cosine_values():
    assert cosine([3, 4], [3, 4]) == pytest.approx(1.0)
    assert cosine([1, 0], [0, 1]) == 0.0
    assert cosine([1, 0], [-1, 0]) == pytest.approx(-1.0)


def test_cosine_small_vector_is_not_zero():
    assert cosine([0.5], [0.5]) == pytest.approx(1.0)


def test_cosine_zero_vector():
    assert cosine([0, 0], [1, 1]) == 0.0
    assert cosine([1, 1], [0, 0]) == 0.0


def test_cosine_length_mismatch():
    with pytest.raises(ValueError):
        cosine([1], [1, 2])


def test_build_index():
    index = build_index({"d.txt": "samemid"}, lambda t: [len(t)], 4, 0)
    assert index == [
        {"text": "same", "source": "d.txt", "vector": [4]},
        {"text": "mid", "source": "d.txt", "vector": [3]},
    ]


def test_retrieve_best_first_and_ties_keep_order():
    hits = retrieve("q", make_index("mid", "same2", "same", "other"), fake_embed)
    assert [h.text for h in hits] == ["same2", "same", "mid"]


def test_retrieve_default_k_is_three():
    assert len(retrieve("q", make_index(*["same"] * 4), fake_embed)) == 3


def test_retrieve_score_equal_to_min_is_kept():
    hits = retrieve("q", make_index("same"), fake_embed, min_score=1.0)
    assert hits == [Hit("same", "same.txt", 1.0)]


@pytest.mark.parametrize("score,found", [(0.3, 1), (0.29, 0), (0.99, 1)])
def test_retrieve_default_min_score(score, found):
    vectors = {"q": [1.0, 0.0], "d": [score, (1 - score**2) ** 0.5]}
    index = [{"text": "d", "source": "d.txt", "vector": vectors["d"]}]
    assert len(retrieve("q", index, vectors.get)) == found


def test_prompt_exact():
    prompt = build_prompt("Why?", [Hit("A", "a.txt", 1), Hit("B", "b.txt", 1)])
    assert prompt == (
        "Answer only from the chunks below. "
        "If they do not contain the answer, say I don't know.\n\n"
        "[Source: a.txt]\nA\n\n[Source: b.txt]\nB\n\nQuestion: Why?\nAnswer:"
    )


def test_answer_gives_text_and_unique_sources():
    prompts = []

    def fake_llm(prompt):
        prompts.append(prompt)
        return "ok"

    result = answer("q", make_index("same", "same"), fake_embed, fake_llm)
    assert result == Answer("ok", ["same.txt"])
    assert "Question: q" in prompts[0] and "[Source: same.txt]" in prompts[0]


def test_answer_passes_k_and_min_score():
    index = make_index("same", "mid")
    assert answer("q", index, fake_embed, lambda p: "ok", k=1).sources == ["same.txt"]
    assert answer("q", index, fake_embed, lambda p: "ok", min_score=0.9).sources == ["same.txt"]


def test_answer_default_k_is_three():
    # Four chunks match. The fourth best is "mid", so k=4 would add mid.txt.
    index = make_index("mid", "same", "same2", "same")
    result = answer("q", index, fake_embed, lambda p: "ok")
    assert result.sources == ["same.txt", "same2.txt"]


def test_answer_unknown_does_not_call_llm():
    assert answer("q", make_index("other"), fake_embed, no_llm) == Answer("I don't know", [])
