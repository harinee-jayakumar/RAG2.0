from pathlib import Path

DATA_DIR = Path("data")

def load_text():
    texts = {}
    for f in DATA_DIR.glob("*"):
        if f.suffix in (".txt", ".md"):
            texts[f.name] = f.read_text(encoding="utf-8")
    return texts

def fixed_chunks(text, size=500, overlap=50):
    chunks, start = [], 0
    while start < len(text):
        chunks.append(text[start:start + size])
        start += size - overlap
    return chunks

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

if __name__ == "__main__":
    text = load_text()["solar_system.txt"]
    for name, fn in [("fixed", fixed_chunks), ("heading", heading_chunks)]:
        chunks = fn(text)
        print(f"\n=== {name}: {len(chunks)} chunks ===")
        for i, c in enumerate(chunks):
            print(f"[{i}] ({len(c)} chars) {c[:70]!r} ... {c[-40:]!r}")
