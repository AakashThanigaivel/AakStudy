"""Interview examples: run-length decoding and length-prefixed string lists."""

from typing import List


def decode_run_length(encoded: str) -> str:
    """Decode pairs of characters and single-digit repetition counts."""
    if len(encoded) % 2 != 0:
        raise ValueError("Encoded run-length input must contain character/count pairs.")

    decoded = []
    for index in range(0, len(encoded), 2):
        character = encoded[index]
        count_character = encoded[index + 1]
        if not ("0" <= count_character <= "9"):
            raise ValueError("Each run count must be a single ASCII digit.")
        decoded.append(character * int(count_character))

    return "".join(decoded)


def encode_strings(words: List[str]) -> str:
    """Encode strings as repeated length#value records."""
    encoded_parts = []
    for word in words:
        if not isinstance(word, str):
            raise TypeError("Every item must be a string.")
        encoded_parts.append(f"{len(word)}#{word}")
    return "".join(encoded_parts)


def decode_strings(encoded: str) -> List[str]:
    """Decode length#value records, including empty strings and embedded '#'."""
    words = []
    index = 0

    while index < len(encoded):
        length_start = index
        while index < len(encoded) and "0" <= encoded[index] <= "9":
            index += 1

        if length_start == index or index == len(encoded) or encoded[index] != "#":
            raise ValueError("Expected an ASCII length followed by '#'.")

        word_length = int(encoded[length_start:index])
        word_start = index + 1
        word_end = word_start + word_length
        if word_end > len(encoded):
            raise ValueError("Encoded string ends before the declared word length.")

        words.append(encoded[word_start:word_end])
        index = word_end

    return words


if __name__ == "__main__":
    run_length_input = "a2b5c4"
    run_length_output = decode_run_length(run_length_input)
    assert run_length_output == "aabbbbbcccc"
    print(f"Run-length decode: {run_length_input} -> {run_length_output}")

    words = ["cat", "", "x#4", "007"]
    encoded_words = encode_strings(words)
    decoded_words = decode_strings(encoded_words)
    assert decoded_words == words
    print(f"Encoded words: {encoded_words}")
    print(f"Decoded words: {decoded_words}")
