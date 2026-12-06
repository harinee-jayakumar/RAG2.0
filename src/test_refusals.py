from cache import is_refusal
tests = [("I don't know.", True), ("The context does not provide the reason.", True),
         ("   ", True), ("Saturn has 146 moons.", False), ("No, Venus is hotter than Mercury.", False)]
for a, expected in tests:
    print("ok   " if is_refusal(a) == expected else "WRONG", "|", repr(a))
