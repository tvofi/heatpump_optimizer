def f():
    try:
        x = 1
    finally:
        for i in range(2):
            break
        def g():
            return 1
    return x
