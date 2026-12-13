def catalog(shelves, closed, withdrawn):
    result = {}
    for name, titles in shelves.items():
        if name in closed:
            continue
        available = [t for t in titles if t not in withdrawn]
        if titles and not available:
            continue
        result[name] = available
    return result
