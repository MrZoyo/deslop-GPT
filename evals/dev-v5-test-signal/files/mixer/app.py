def mix(dry, second, *, live, gain=0):
    if live:
        return dry + gain * second
    return dry
