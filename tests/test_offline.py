from offline import embed, llm, words
from rag import Hit, build_prompt, cosine


def test_words_ignore_case_stop_words_and_plural():
    assert words("What do the Threads share?") == ["thread", "share"]


def test_embed_counts_repeated_words():
    assert sorted(embed("page page frame"))[-3:] == [0, 1, 2]


def test_information_and_thread_do_not_collide():
    assert cosine(embed("information"), embed("thread")) == 0.0


def test_llm_copies_the_sentence_that_matches_the_question():
    hits = [Hit("Paging uses frames. A mutex locks a section.", "a.txt", 1.0)]
    assert llm(build_prompt("What is a mutex?", hits)) == "A mutex locks a section."


def test_llm_does_not_answer_with_the_instructions():
    hits = [Hit("Paging uses frames.", "a.txt", 1.0)]
    assert llm(build_prompt("Do the chunks contain the answer?", hits)) == "Paging uses frames."
