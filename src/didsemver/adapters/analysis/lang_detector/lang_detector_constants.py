from __future__ import annotations

import re

# Truly non-code binary, media, archive, font, lock, and pure prose/data extensions.
# Everything else is evaluated dynamically via Pygments (500+ languages) or structural heuristics.
NON_SOURCE_EXTS = frozenset({
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".bmp", ".tiff", ".svg",
    ".mp3", ".mp4", ".wav", ".ogg", ".webm", ".avi", ".mov",
    ".zip", ".tar", ".gz", ".bz2", ".xz", ".7z", ".rar", ".whl", ".jar", ".war",
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    ".woff", ".woff2", ".ttf", ".otf", ".eot",
    ".exe", ".dll", ".so", ".dylib", ".a", ".o", ".obj", ".pyc", ".pyo", ".class", ".wasm",
    ".lock", ".sum", ".map", ".min.js", ".min.css",
    ".md", ".markdown", ".rst", ".txt", ".adoc", ".tex",
    ".json", ".jsonc", ".json5", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env",
    ".csv", ".tsv", ".parquet", ".sqlite", ".db", ".log",
})

# Lexer names that represent data/markup/config rather than executable source code.
NON_CODE_LEXER_NAMES = frozenset({
    "text only", "json", "json-ld", "yaml", "toml", "ini", "markdown",
    "restructuredtext", "xml", "properties", "csv", "diff", "bbcode",
})

SOURCE_DIR_HINTS = frozenset({
    "src", "lib", "app", "pkg", "internal", "cmd", "crates", "packages",
    "services", "modules", "core", "domain", "api", "workers", "handlers",
    "tests", "test", "__tests__", "spec", "specs", "e2e", "integration", "features",
})

UNIVERSAL_SYMBOL_RE = re.compile(
    r"^\s*(?:pub(?:\([^)]*\))?\s+|export\s+|default\s+|async\s+|static\s+|inline\s+|"
    r"extern\s+|private\s+|public\s+|protected\s+|override\s+|abstract\s+)*"
    r"(?:fn|func|function|def|class|struct|enum|trait|interface|impl|type|module|mod|"
    r"proc|sub|actor|contract|service)\s+"
    r"([A-Za-z_][A-Za-z0-9_]*)",
    re.MULTILINE,
)

CODE_SYNTAX_SIGNAL_RE = re.compile(
    r"(?:^\s*#!\s*/|"
    r"\b(?:fn|func|function|def|class|struct|enum|trait|interface|impl|module|package|"
    r"import|export|pub|proc|sub|return|const|let|var)\b|"
    r"[{};]|=>|->|:=)",
    re.MULTILINE,
)
