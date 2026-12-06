import json, re
from comparison import check_comparison, PATTERN

DEG = "\u00b0"
cases = [
 ("is mercury hotter than venus", f"Yes, Mercury experiences surface temperatures that can reach as high as 430{DEG}C, while Venus has an average surface temperature of 465{DEG}C.", "corrected"),
 ("Is Mercury hotter than Venus?", f"According to the context, Venus has an average surface temperature of 465{DEG}C, while Mercury experiences surface temperatures ranging from -180{DEG}C to 430{DEG}C. Therefore, Mercury is not hotter than Venus.", "na"),
 ("Is Mercury hotter than Venus?", f"No, Venus is hotter. Venus averages 465{DEG}C and Mercury peaks at 430{DEG}C.", "consistent"),
 ("Is Callisto larger than Mercury?", "Yes, Callisto is larger, with a diameter of 4,821 kilometres, compared to Mercury's diameter of 4,879 kilometres.", "corrected"),
 ("Is Venus hotter than Mercury?", f"Yes, Venus averages 465{DEG}C while Mercury peaks at 430{DEG}C.", "consistent"),
 ("Is Ganymede bigger or smaller than Mercury?", "Ganymede (5,268 km) is larger than Mercury (4,879 km).", "na"),
 ("Why is Mercury hotter than Venus?", "Because of its position.", "na"),
 ("Is Mars bigger than Earth?", "Yes, it is.", "unverifiable"),
 ("Is Mars smaller than Earth?", "Yes. Mars has a diameter of 6,792 kilometres, while Earth has 12,756 kilometres.", "consistent"),
 ("Is Jupiter smaller than Saturn?", "Yes, Jupiter is 142,984 kilometres across and Saturn is 120,536 kilometres across.", "corrected"),
 ("Is Pluto colder than Mars?", f"Yes, Pluto is about -230{DEG}C and Mars about -60{DEG}C.", "consistent"),
]
bad = 0
for q, a, want in cases:
    out, st = check_comparison(q, a)
    ok = st == want
    bad += not ok
    print("ok   " if ok else "WRONG", st, "|", q, ("-> " + out) if st == "corrected" else "")
print("failures:", bad)

items = json.load(open("eval_v2_full.json", encoding="utf-8-sig"))
touched = [i["question"] for i in items
           if PATTERN.match(i["question"]) and not re.search(r"\bor\b", i["question"], re.I)]
print("eval questions this check would touch:", len(touched), "(0 means baseline-4 and cache-3 stay valid)")
