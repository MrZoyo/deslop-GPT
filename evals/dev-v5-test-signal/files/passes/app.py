def _check(seat):
    if not 1 <= seat <= 99:
        raise ValueError("seat out of range")


def print_pass(seat):
    _check(seat)
    return f"P-{seat}"


def email_pass(seat):
    _check(seat)
    return f"E-{seat}"
