import tiktoken

_enc = tiktoken.get_encoding("cl100k_base")

def tokens_of(text):
    return _enc.encode(text)

def decode(tokens):
    return _enc.decode(tokens)