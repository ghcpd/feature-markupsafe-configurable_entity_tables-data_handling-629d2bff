"""Pure-Python HTML escape implementation with configurable entity tables."""

# Numeric character reference table (default).  Each pair is applied in
# order – ``&`` must be first to avoid double-escaping.
ESCAPE_ENTITIES: tuple[tuple[str, str], ...] = (
    ("&", "&amp;"),
    (">", "&gt;"),
    ("<", "&lt;"),
    ("'", "&#39;"),
    ('"', "&quot;"),
)

# Named entity reference table – uses ``&apos;`` and ``&quot;`` which
# are valid in HTML5 and all XML contexts.
NAMED_ESCAPE_ENTITIES: tuple[tuple[str, str], ...] = (
    ("&", "&amp;"),
    (">", "&gt;"),
    ("<", "&lt;"),
    ("'", "&apos;"),
    ('"', "&quot;"),
)


def _make_escape_inner(
    entities: tuple[tuple[str, str], ...],
) -> "callable[[str], str]":
    """Return an escape function that applies the given entity table.

    The *entities* argument must be a tuple of ``(char, replacement)``
    pairs.  The order matters – ``&`` should appear first so that
    already-present ampersands are escaped before any replacement
    strings containing ``&`` are inserted.
    """

    def _escape(s: str, /) -> str:
        for char, replacement in entities:
            s = s.replace(char, replacement)
        return s

    return _escape


def _escape_inner(s: str, /) -> str:
    for char, replacement in ESCAPE_ENTITIES:
        s = s.replace(char, replacement)
    return s
