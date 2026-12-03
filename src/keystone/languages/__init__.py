"""Query language profiles and preservation of quoted text and identifiers."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass

from . import nl


@dataclass(frozen=True)
class SearchLanguage:
    name: str
    detect: Callable[[str], bool]
    temporal_aliases: Callable[[str], Iterator[tuple[int, int, str]]]
    strip_command: Callable[[str], str]
    translate_visual: Callable[[str], str]


LANGUAGES = {
    "nl": SearchLanguage(
        nl.NAME, nl.detect, nl.temporal_aliases, nl.strip_command, nl.translate_visual
    ),
}
LANGUAGE_CODES = frozenset({"en", *LANGUAGES})

# Common separated Dutch registration forms contain both letters and digits.
_PLATE = (
    r"(?<![\w-])(?=[a-z0-9-]*[a-z])(?=[a-z0-9-]*[0-9])"
    r"[a-z0-9]{1,3}-[a-z0-9]{1,3}-[a-z0-9]{1,3}(?![\w-])"
)
_QUOTED = r""""[^"\n]+"|“[^”\n]+”|(?<!\w)'[^'\n]+'(?!\w)|‘[^’\n]+’"""


def _protected_pattern(names: tuple[str, ...]) -> re.Pattern[str]:
    escaped_names = (
        re.escape(name.replace("’", "'")).replace("'", "['’]")
        for name in sorted(names, key=len, reverse=True)
        if name
    )
    nicknames = [rf"(?<!\w){name}(?!\w)" for name in escaped_names]
    return re.compile("|".join((_QUOTED, *nicknames, _PLATE)), re.IGNORECASE)


def protected_spans(query: str, names: tuple[str, ...]) -> Iterator[re.Match[str]]:
    """Keep quoted literals, configured vehicle nicknames and plates out of normalization."""
    return _protected_pattern(names).finditer(query)


def select_language(
    query: str, configured: str, default: str, names: tuple[str, ...]
) -> SearchLanguage | None:
    if configured != "auto":
        return LANGUAGES.get(configured)
    # A placeholder prevents pieces on either side of a name from joining into a phrase.
    probe = _protected_pattern(names).sub(" _ ", query)
    return next(
        (profile for profile in LANGUAGES.values() if profile.detect(probe)), LANGUAGES.get(default)
    )


def translate_dictionary(query: str, language: SearchLanguage, names: tuple[str, ...]) -> str:
    parts: list[str] = []
    end = 0
    for literal in protected_spans(query, names):
        parts.extend((language.translate_visual(query[end : literal.start()]), literal[0]))
        end = literal.end()
    parts.append(language.translate_visual(query[end:]))
    return "".join(parts)
