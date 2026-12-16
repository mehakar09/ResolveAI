
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
POLICY_DIR = PROJECT_ROOT / "data" / "raw" / "policies"

MAX_CHUNK_CHARS = 1000


def extract_metadata(text, file_path):
    """Extract basic policy metadata from a Markdown file."""

    title_match = re.search(r"^#\s+(.+)$", text, re.MULTILINE)
    policy_id_match = re.search(
        r"^Policy ID:\s*(.+)$", text, re.MULTILINE
    )
    version_match = re.search(
        r"^Version:\s*(.+)$", text, re.MULTILINE
    )
    effective_date_match = re.search(
        r"^Effective Date:\s*(.+)$", text, re.MULTILINE
    )

    return {
        "title": (
            title_match.group(1).strip()
            if title_match else file_path.stem
        ),
        "policy_id": (
            policy_id_match.group(1).strip()
            if policy_id_match else None
        ),
        "version": (
            version_match.group(1).strip()
            if version_match else None
        ),
        "effective_date": (
            effective_date_match.group(1).strip()
            if effective_date_match else None
        ),
    }


def split_into_sections(text):
    """Split a policy at Markdown headings, retaining each heading."""

    sections = []
    current_heading = "General"
    current_lines = []

    for line in text.splitlines():
        if line.startswith("## "):
            if current_lines:
                sections.append(
                    (current_heading, "\n".join(current_lines).strip())
                )

            current_heading = line[3:].strip()
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_lines:
        sections.append(
            (current_heading, "\n".join(current_lines).strip())
        )

    return sections


def chunk_section(section_text, max_chars=MAX_CHUNK_CHARS):
    """Split a section into paragraph-based chunks."""

    paragraphs = [
        paragraph.strip()
        for paragraph in section_text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:
        candidate = (
            f"{current_chunk}\n\n{paragraph}"
            if current_chunk else paragraph
        )

        if len(candidate) <= max_chars:
            current_chunk = candidate
            continue

        if current_chunk:
            chunks.append(current_chunk)

        # Handle an unusually long paragraph without losing its content.
        if len(paragraph) > max_chars:
            for start in range(0, len(paragraph), max_chars):
                chunks.append(paragraph[start:start + max_chars])
            current_chunk = ""
        else:
            current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def process_policy_file(file_path):
    """Read one policy and produce metadata-rich chunks."""

    text = file_path.read_text(encoding="utf-8")
    metadata = extract_metadata(text, file_path)

    processed_chunks = []
    chunk_index = 0

    for heading, section_text in split_into_sections(text):
        chunks = chunk_section(section_text)

        for chunk in chunks:
            processed_chunks.append({
                "document_title": metadata["title"],
                "source": file_path.name,
                "document_type": "policy",
                "chunk_index": chunk_index,
                "content": chunk,
                "policy_id": metadata["policy_id"],
                "version": metadata["version"],
                "effective_date": metadata["effective_date"],
                "section": heading,
            })

            chunk_index += 1

    return processed_chunks


def process_all_policies():
    """Process every Markdown policy in the policy directory."""

    if not POLICY_DIR.exists():
        raise FileNotFoundError(
            f"Policy directory not found: {POLICY_DIR}"
        )

    files = sorted(POLICY_DIR.glob("*.md"))

    if not files:
        raise FileNotFoundError(
            f"No Markdown policy files found in {POLICY_DIR}"
        )

    all_chunks = []

    for file_path in files:
        chunks = process_policy_file(file_path)
        all_chunks.extend(chunks)

        print(f"{file_path.name}: {len(chunks)} chunks")

    return all_chunks


if __name__ == "__main__":
    chunks = process_all_policies()

    print(f"\nTotal chunks created: {len(chunks)}")

    if chunks:
        print("\nSample chunk:")
        print("Source:", chunks[0]["source"])
        print("Policy ID:", chunks[0]["policy_id"])
        print("Section:", chunks[0]["section"])
        print("Content:", chunks[0]["content"])
