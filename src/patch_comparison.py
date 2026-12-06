def patch(path, steps):
    s = open(path, encoding="utf-8-sig").read()
    todo, ok = [], True
    for label, old, new, marker in steps:
        if marker in s:
            print(f"  already done: {label}")
        elif s.count(old) == 1:
            todo.append((old, new))
            print(f"  will apply:   {label}")
        else:
            print(f"  FAILED:       {label} (anchor found {s.count(old)} times)")
            ok = False
    if ok:
        for old, new in todo:
            s = s.replace(old, new, 1)
        open(path, "w", encoding="utf-8").write(s)
    print(f"{path}: {'patched' if ok else 'NOT patched, nothing was written'}")
    return ok

r1 = patch("src/generate.py", [
    ("import", "from config import MODEL, PRICES",
     "from config import MODEL, PRICES\nfrom comparison import check_comparison", "from comparison import"),
    ("check the answer", "    in_tok = resp.usage.prompt_tokens",
     "    answer_text, verification = check_comparison(query, resp.choices[0].message.content)\n"
     "    in_tok = resp.usage.prompt_tokens", "answer_text, verification"),
    ("return the checked answer", '"answer": resp.choices[0].message.content,',
     '"answer": answer_text,\n        "verification": verification,', '"verification": verification'),
])
r2 = patch("src/cache.py", [
    ("import", "from guard import same_entities",
     "from guard import same_entities\nfrom comparison import check_comparison", "from comparison import"),
    ("do not store unverified comparisons", "# never cache refusals or empty answers",
     "# never cache refusals or empty answers\n"
     "        if result.get(\"verification\") in (\"corrected\", \"unverifiable\"):\n"
     "            return False        # never cache a comparison answer that could not be verified",
     'result.get("verification")'),
    ("re-check answers on a hit", "    if entry is not None and score >= threshold:",
     "    if entry is not None and score >= threshold:\n"
     "        _, status = check_comparison(query, entry[\"result\"][\"answer\"])\n"
     "        if status in (\"corrected\", \"unverifiable\"):\n"
     "            return None, q_vec",
     "_, status = check_comparison"),
])
print("\nall patched" if (r1 and r2) else "\nsomething failed, send me the lines above")
