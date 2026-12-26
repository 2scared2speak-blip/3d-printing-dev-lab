"""Cut the finished handbook into single guides: python handbook/guides.py  ->  dist/guides/"""
from pathlib import Path

from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parents[1]
# file name, first chapter title, title of the chapter after the last one
GUIDES = [
    ("termux-installation-guide", "Set up Termux", "Linux tools that every maker should know"),
    ("linux-command-guide", "Linux tools that every maker should know", "Set up Windows"),
    ("python-tutorials", "Python course", "Git and GitHub"),
    ("ai-coding-cli-guide", "AI assistants in the terminal", "Design"),
    ("k2-connectivity-and-moonraker-reference", "Connect to the K2", "Develop for the CFS"),
    ("cfs-development", "Develop for the CFS", "Experiment"),
    ("experimental-slicing-reference", "Experimental slicing and toolpaths", "Rebuild it to understand it"),
    ("hardware-tutorials", "Electronics beside the printer", "Context"),
    ("troubleshooting-reference", "Troubleshooting", "Command reference"),
    ("command-reference", "Command reference", "The complete workflow, and your own platform"),
    ("advanced-roadmap", "Ideas for later", "Prompts for AI assistants"),
]


def main():
    book = PdfReader(ROOT / "handbook" / "3d-printing-development-lab.pdf")
    pages = {}

    def walk(items):
        for item in items:
            if isinstance(item, list):
                walk(item)
            else:
                title = item.title.strip().lstrip("0123456789. ")
                pages.setdefault(title, book.get_destination_page_number(item))
    walk(book.outline)
    folder = ROOT / "dist" / "guides"
    folder.mkdir(parents=True, exist_ok=True)
    for name, first, after in GUIDES:
        out = PdfWriter()
        for n in range(pages[first], pages[after]):
            out.add_page(book.pages[n])
        out.compress_identical_objects()
        out.add_metadata({"/Title": name.replace("-", " ").capitalize()})
        out.write(folder / f"{name}.pdf")
        print(f"{name}.pdf: {len(out.pages)} pages, {(folder / f'{name}.pdf').stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
