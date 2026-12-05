from pathlib import Path

DATA_DIR = Path("data")

def load_text():
    texts = {}
    for f in sorted(DATA_DIR.glob("*")):
        if f.suffix in (".txt", ".md"):
            texts[f.name] = f.read_text(encoding="utf-8-sig")
    return texts

def fixed_chunks(text, size=500, overlap=50):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks

# Old heading-aware chunker for solar_system.txt, kept so compare.py still works.
HEADINGS = {
    "Mercury", "Venus", "Earth", "Mars", "Jupiter", "Saturn", "Uranus", "Neptune",
    "The Asteroid Belt and the Frost Line",
    "The Inner Solar System: Terrestrial Worlds",
    "The Outer Solar System: Gas and Ice Giants",
    "Trans-Neptunian Realms and the Outer Boundary",
    "Architecture and Origins of the Solar System",
}

def heading_chunks(text):
    chunks, current = [], []
    for line in text.splitlines():
        if line.strip() in HEADINGS and current:
            chunks.append("\n".join(current).strip())
            current = []
        current.append(line)
    chunks.append("\n".join(current).strip())
    return [c for c in chunks if c]

# New chunker: any short line that does not end in punctuation is a heading.
def is_heading(line):
    s = line.strip()
    return bool(s) and len(s) <= 80 and s[-1] not in ".!?,;"

def split_document(text):
    chunks, current, has_body = [], [], False
    for line in text.splitlines():
        if is_heading(line) and has_body:
            chunks.append("\n".join(current).strip())
            current, has_body = [], False
        if line.strip() and not is_heading(line):
            has_body = True
        current.append(line)
    chunks.append("\n".join(current).strip())
    return [c for c in chunks if c]

def all_chunks():
    return [(name, c) for name, text in load_text().items() for c in split_document(text)]

if __name__ == "__main__":
    total, tiny = 0, []
    for name, text in load_text().items():
        ch = split_document(text)
        total += len(ch)
        print(f"{name:24s} chunks={len(ch):2d}  smallest={min(len(c) for c in ch)} chars")
        tiny += [(name, c[:50]) for c in ch if len(c) < 150]
    print(f"\ntotal chunks: {total}")
    for name, c in tiny:
        print("short chunk:", name, repr(c))
