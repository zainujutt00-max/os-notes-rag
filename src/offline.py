"""Small stand-ins for the real models, so the service runs without any download.

embed counts words and llm copies the best matching sentence from the chunks.
They are weaker than MiniLM and a language model, but the same question always
gives the same answer, which is what a smoke test needs.
"""

import re
from zlib import crc32

SIZE = 8192  # with 1024 slots "information" and "thread" shared one
STOP_WORDS = set(
    "a an and are as at be by can do does for from how in into is it its of on or "
    "that the their this to was what when where which who why will with".split()
)


def words(text):
    found = re.findall(r"[a-z0-9]+", text.lower())
    # Dropping a final "s" lets "threads" match "thread"
    return [w.removesuffix("s") for w in found if w not in STOP_WORDS]


def embed(text):
    vector = [0] * SIZE
    for word in words(text):
        # crc32 is used because hash() changes between Python runs
        vector[crc32(word.encode()) % SIZE] += 1
    return vector


def llm(prompt):
    chunks, _, rest = prompt.rpartition("\n\nQuestion: ")
    wanted = set(words(rest.removesuffix("\nAnswer:")))
    body = " ".join(re.findall(r"^(?!\[Source: ).+$", chunks, flags=re.MULTILINE)[1:])
    sentences = re.split(r"(?<=[.?!])\s+", body)
    # max() keeps the first of equal sentences, so better chunks win ties
    return max(sentences, key=lambda s: len(wanted & set(words(s))))
