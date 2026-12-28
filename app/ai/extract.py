"""Read a local PDF in a separate, bounded process. Return page text only."""
import json
import sys


def main():
    if sys.platform.startswith("linux"):
        import resource

        resource.setrlimit(resource.RLIMIT_AS, (256 * 1024**2,) * 2)
        resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
    from pypdf import PdfReader

    reader = PdfReader(sys.argv[1], strict=True)
    total = len(reader.pages)
    pages = []
    partial = total > 12
    for i in range(min(total, 12)):
        text = reader.pages[i].extract_text() or ""
        partial |= len(text) > 5000
        pages.append(text[:5000])
    print(json.dumps([pages, partial]))


if __name__ == "__main__":
    main()
