import re

import bleach

# Match frontend THEMES list (app/static/index.html:537)
ALLOWED_THEMES = {"theme-sun", "theme-coral", "theme-sky", "theme-sea", "theme-lavender", "theme-sunset"}
DEFAULT_THEME = "theme-sun"
HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

# Tags/attrs that TipTap's markdown-to-HTML produces
# Derived from TipTap extensions used in the frontend: StarterKit (headings, bold, italic,
# strikethrough, lists, blockquotes, code blocks, hard breaks, horizontal rules) + Link extension
SAFE_TAGS = [
    "p",
    "h1",
    "h2",
    "h3",
    "strong",
    "em",
    "s",
    "a",
    "ul",
    "ol",
    "li",
    "blockquote",
    "code",
    "pre",
    "br",
    "hr",
]
SAFE_ATTRS = {"a": ["href", "target", "rel"]}


def sanitize_title(title: str) -> str:
    """Strip all HTML from title."""
    if not title:
        return title
    return bleach.clean(title, tags=[], strip=True)


def sanitize_content(content: str) -> str:
    """Sanitize note content — strip dangerous tags, keep safe formatting."""
    if not content:
        return content
    return bleach.clean(content, tags=SAFE_TAGS, attributes=SAFE_ATTRS, strip=True)


def validate_theme(theme: str) -> str:
    """Return theme if it's a known name or valid hex color, else default.

    The frontend supports both predefined theme classes (theme-sun, theme-coral, etc.)
    and custom hex colors via the color picker (app/static/index.html:1246).
    """
    if theme in ALLOWED_THEMES:
        return theme
    if HEX_COLOR_RE.match(theme):
        return theme
    return DEFAULT_THEME
