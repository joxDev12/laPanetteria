"""Check the published markup without relying on third-party websites."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

ROOT = (Path(__file__).resolve().parents[1] / "src" / "dist").resolve()
SECTIONS = {"home", "chi-siamo", "prodotti", "laboratorio", "contatti"}


class Site(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = set()
        self.anchors = set()
        self.assets = set()
        self.language = None
        self.newsletter_disabled = False

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "html":
            self.language = values.get("lang")
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "input" and values.get("id") == "newsletterEmail":
            self.newsletter_disabled = "disabled" in values
        if tag == "a" and (values.get("href") or "").startswith("#"):
            self.anchors.add(unquote(values["href"][1:]))
        if tag in {"img", "script", "source", "video"} and values.get("src"):
            self.assets.add(values["src"])
        if tag == "link" and values.get("href"):
            self.assets.add(values["href"])


site = Site()
site.feed((ROOT / "index.html").read_text(encoding="utf-8"))
errors = []
if site.language != "it":
    errors.append("Expected html lang=it")
if not site.newsletter_disabled:
    errors.append("The static newsletter input must stay disabled")
if missing := (site.anchors - {""}) - site.ids:
    errors.append("Broken anchors: " + ", ".join(sorted(missing)))
if missing := SECTIONS - (site.ids & site.anchors):
    errors.append("Missing sections or section links: " + ", ".join(sorted(missing)))
local_count = 0
for asset in sorted(site.assets):
    url = urlsplit(asset)
    if url.scheme or url.netloc or not url.path:
        continue
    local_count += 1
    route = urlsplit(urljoin("https://example.test/", asset)).path
    path = (ROOT / unquote(route).lstrip("/")).resolve()
    if not path.is_relative_to(ROOT) or not path.is_file() or path.stat().st_size == 0:
        errors.append("Missing local file: " + asset)
if errors:
    raise SystemExit("\n".join(errors))
print(f"Verified {len(SECTIONS)} page sections and {local_count} local asset references")
