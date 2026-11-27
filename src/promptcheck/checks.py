def contains(output, value):
    return value.lower() in output.lower()


def not_contains(output, value):
    return value.lower() not in output.lower()


def max_words(output, value):
    return len(output.split()) <= int(value)