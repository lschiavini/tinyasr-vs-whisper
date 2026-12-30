from pathlib import Path
from bs4 import BeautifulSoup
import hashlib

page = BeautifulSoup(
    Path("book.html").read_bytes(), "html.parser", from_encoding="utf-8"
)
paragraphs = [page.find(id=f"sid-{i}") for i in range(1139, 1164)]
if not all(paragraphs):
    raise SystemExit("Archive markup changed. Check the Stanford section.")
reference = "\n".join(p.get_text().replace("\xa0", " ") for p in paragraphs)
if (
    hashlib.sha256(reference.encode()).hexdigest()
    != "2a7311a799a494cecba532671ad13f339691a68ee05aeef48e57affd61c99fcf"
):
    raise SystemExit("Reference changed. Review the text before comparing scores.")
Path("reference.txt").write_text(reference)
