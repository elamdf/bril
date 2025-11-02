import itertools

# operates on external state- can't replace with 'id'
non_local_ops = ['alloc']


# from example/
def flatten(ll):
    """Flatten an iterable of iterable to a single list."""
    return list(itertools.chain(*ll))
