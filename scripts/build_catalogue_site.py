#!/usr/bin/env python3
"""Build the static catalogue a Cloudflare Worker serves for one release.

The GitHub Release already attaches a zip of every ``.skill`` archive and the portable
bundle. This writes the per-skill archives and the portable bundle, plus the
marketplace manifest and a page for the catalogue, each plugin, each skill and a few
guides, into a directory Wrangler can upload as static assets. It is a download of that
release, not a marketplace Claude Code can install from: the manifest's plugin sources
are paths inside the git repository, and they only resolve there.

The output directory is replaced only when it is already one of these builds. A path
that is the repository, contains it, or is the home directory is refused before
anything is deleted.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import export_portable  # noqa: E402
import package_skills  # noqa: E402
import site_errors  # noqa: E402
import site_graph  # noqa: E402
import site_markdown  # noqa: E402
import site_offline  # noqa: E402
import site_pricing  # noqa: E402
import site_style  # noqa: E402

from skillcheck.frontmatter import FrontmatterError, parse  # noqa: E402

SOURCE_URL = "https://github.com/greenblacked/AI"
# The ref every "view on GitHub" link names. A site built from stage or a release tag shows
# files that main may not have yet, so a build names the commit it was made from; main is
# only the fallback for a local build outside CI. build() sets it for the length of a build.
DEFAULT_SOURCE_REF = "main"
SOURCE_REF_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*(?:/[A-Za-z0-9][A-Za-z0-9._-]*)*")
_source_ref = DEFAULT_SOURCE_REF
SENTINEL = ".catalogue-site"
SENTINEL_TEXT = (
    "This directory was produced by scripts/build_catalogue_site.py. "
    "The deploy deletes a previous build only when this file is present.\n"
)
# The browser tab's icon and the home-screen icon: the owner's crystal "AI" mark, cut
# square from the artwork and stored as PNGs beside this script, so a build from any
# checkout ships the same files. 64 px keeps the tab sharp on a high-density screen.
SITE_ASSETS = Path(__file__).resolve().parent / "site_assets"
FAVICON = "favicon.png"
TOUCH_ICON = "apple-touch-icon.png"
# A skill name becomes a directory in the site, so it has to be one path component.
SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")
# A version is a label written into the page and into version.txt. It is never a path.
VERSION_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._+-]{0,79}$")


def normalise_version(raw: str) -> str:
    """The version label, or exit. Rejects anything that is not a single token."""
    version = raw.strip()
    if VERSION_RE.fullmatch(version) is None:
        raise SystemExit(
            f"refusing version {raw!r}: use a token such as v1.2.3, pr-abcdef0 or main-abcdef0"
        )
    return version


def unsafe_output(root: Path, output: Path) -> str | None:
    """Why ``output`` must not be replaced, or ``None`` when it may be."""
    resolved_root = root.resolve()
    resolved_out = output.resolve()
    if resolved_out == Path.home().resolve():
        return "it is the home directory"
    if resolved_out == resolved_root or resolved_out in resolved_root.parents:
        return "it is the repository root or a directory that contains it"
    if resolved_out.exists() and not (resolved_out / SENTINEL).is_file():
        return "it is not a previous catalogue site (no .catalogue-site)"
    return None


def _manifest(root: Path) -> dict:
    path = root / ".claude-plugin" / "marketplace.json"
    if not path.is_file():
        raise SystemExit(f"no marketplace manifest at {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise SystemExit(f"{path} is not JSON: {error}") from error
    if not isinstance(data, dict) or not isinstance(data.get("name"), str) or not data["name"]:
        raise SystemExit(f"{path} has no string name")
    return data


def _ordered_groups(manifest: dict, grouped: dict[str, list[str]]) -> list[tuple[str, list[str]]]:
    """Marketplace order first, then any plugin the manifest does not name."""
    named: list[str] = []
    plugins = manifest.get("plugins")
    if isinstance(plugins, list):
        for plugin in plugins:
            if isinstance(plugin, dict) and isinstance(plugin.get("name"), str):
                named.append(plugin["name"])
    order = [name for name in named if name in grouped]
    order += sorted(set(grouped) - set(order))
    return [(name, sorted(grouped[name])) for name in order]


ABOUT = {
    "coding": (
        "Design, review, debug and ship software with an agent. APIs and schemas, tests, "
        "refactors, scaffolding, performance, and how the agent itself should be instructed, "
        "handed work, and told to stop."
    ),
    "gamedev": (
        "Take a game from a design doc to something you can ship and keep running. Levels, "
        "balance, assets, netcode, saves, performance, certification, greenlight and live ops."
    ),
    "operations": (
        "Run the system after it is built. Incidents, game days, SLOs, Kubernetes, backups, "
        "disaster recovery, cost, instrumentation and the runbooks that make a bad night shorter."
    ),
    "delivery": (
        "Get a change into production without inventing the path each time. Pipelines, GitOps, "
        "database migrations, cutovers, mobile releases, release notes and the strategy that "
        "decides when a change is ready."
    ),
    "security": (
        "Review the thing before it is the incident. Threat models, authentication and "
        "authorization, secrets, hosts, images, privacy, access reviews and a security test "
        "you can actually run."
    ),
    "manager": (
        "The work of leading engineers, written so an agent can draft it with you. Hiring, "
        "growth, compensation, hard conversations, OKRs, onboarding, retention and the cadence "
        "of a team."
    ),
    "personal": (
        "Life outside the repository. Health, money, habits, travel, a major purchase and the "
        "weekly review that keeps them from piling up. None of this is installed unless you "
        "ask for it."
    ),
    "career": (
        "The work around the job. Searching, negotiating an offer, writing a technical "
        "article, preparing a talk and keeping learning notes you can find again."
    ),
    "design": (
        "Look at an interface the way its users will. Review a screen against usability "
        "heuristics, audit a page against WCAG 2.2, set up tokens, themes and component states, "
        "and plan a small test with real people."
    ),
    "llm": (
        "Build features on language models without trusting them blindly. Retrieval over your "
        "own documents, structured output a program can rely on, MCP servers, document "
        "extraction with checked values, and moving to a new model without a silent regression."
    ),
}

NUMBER_WORDS = [
    "zero",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
]


def _plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


def _count_word(count: int) -> str:
    """A count as the heading spells it: a word up to twelve, digits above."""
    return NUMBER_WORDS[count].capitalize() if 1 <= count <= 12 else str(count)


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


# A full stop that ends a sentence: followed by a capital or an opening quote, and not the
# end of an abbreviation a description is likely to use.
_SENTENCE_END = re.compile(r"(?<!\be\.g)(?<!\bi\.e)(?<!\bvs)(?<!\betc)[.!?](?=\s+[A-Z\u201c\"(])")


def _first_sentence(text: str) -> tuple[str, str]:
    """A description split into its first sentence and the rest."""
    text = " ".join(text.split())
    match = _SENTENCE_END.search(text)
    if match is None:
        return text, ""
    return text[: match.end()], text[match.end() :].strip()


# Past this a skill page's lead pushes the install block off a 375 by 812 screen.
LEAD_LIMIT = 200
LEAD_CLAUSE_MIN = 20


def _lead(text: str) -> tuple[str, str]:
    """A skill description as a short lead and the rest, which loses no character.

    The first sentence when it is short enough; otherwise it is cut at its first colon or
    semicolon inside the limit, or failing that at a word boundary, and what was cut goes
    to the front of the rest.
    """
    text = " ".join(text.split())
    sentence, rest = _first_sentence(text)
    if len(sentence) <= LEAD_LIMIT:
        return sentence, rest
    window = sentence[:LEAD_LIMIT]
    marks = [i for i, ch in enumerate(window) if ch in ":;" and i >= LEAD_CLAUSE_MIN]
    if marks:
        cut = marks[0] + 1
        return sentence[:cut], text[cut:].strip()
    summary = _summary(sentence)
    cut = len(summary.rstrip("…"))
    # A cut mid-sentence says so; the ellipsis is the only character not in the description.
    return summary if summary.endswith("…") else sentence[:cut], text[cut:].strip()


SUMMARY_LIMIT = 160


def _summary(text: str) -> str:
    """A page's text as a meta description: one line, ended at a sentence or a word."""
    text = " ".join(text.split())
    if len(text) <= SUMMARY_LIMIT:
        return text
    cut = text[:SUMMARY_LIMIT]
    ends = [m.end() for m in _SENTENCE_END.finditer(cut + " A")]
    if ends and ends[-1] >= SUMMARY_LIMIT // 2:
        return cut[: ends[-1]]
    return cut.rsplit(" ", 1)[0].rstrip(",;:") + "…"


# Root-relative, so a link works from a nested page as well as from the index.
SITE_ORIGIN = "https://ai.szolotov.com"  # deploy/wrangler.json's route; a test keeps them equal
PAGES = (
    ("FAMILY", "/family/"),
    ("Start", "/start/"),
    ("Workflows", "/workflows/"),
    ("Examples", "/examples/"),
    ("Quality", "/quality/"),
    ("Pricing", "/pricing/"),
)
ELSEWHERE = (
    ("Repository", SOURCE_URL),
    ("Releases", f"{SOURCE_URL}/releases"),
    ("Portable", "/portable-skills.zip"),
    ("Manifest", "/marketplace.json"),
)


def _link(label: str, href: str, current: str = "") -> str:
    """A navigation link. A link off this site opens a new tab and drops the referrer."""
    if href.startswith(("https://", "http://")):
        extra = ' target="_blank" rel="noopener noreferrer"'
    else:
        extra = ' aria-current="page"' if href == current else ""
    return f'<a href="{_esc(href)}"{extra}>{_esc(label)}</a>'


def _nav(
    label: str, links: tuple[tuple[str, str], ...], current: str = "", *, cls: str = ""
) -> str:
    inner = "".join(_link(text, href, current) for text, href in links)
    attr = f' class="{cls}"' if cls else ""
    return f'<nav aria-label="{label}"{attr}>{inner}</nav>'


MENU_ICON = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="1.4" stroke-linecap="round" d="M2.5 4.5h11M2.5 8h11M2.5 11.5h11"/></svg>'
)


def _menu(current: str) -> str:
    """The section links in a left-edge drawer, for a header too narrow to show them.

    A details element opens and closes with Enter or Space and needs no script, so the
    menu works when the page script has not run; the script only adds Escape and closing
    on a link. Hidden from 64rem up, where the same
    links are in the bar itself.
    """
    sections = "".join(_link(text, href, current) for text, href in PAGES)
    elsewhere = "".join(_link(text, href, current) for text, href in ELSEWHERE)
    return (
        '<details class="menu">'
        f"<summary>{MENU_ICON}<span>Menu</span></summary>"
        f'<nav aria-label="Menu">{sections}<div class="menu-else">{elsewhere}</div></nav>'
        "</details>"
    )


CONSOLE_ICON = (
    '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="1.4" d="M2.5 2.5h4.2v4.2H2.5zM9.3 2.5h4.2v4.2H9.3zM2.5 9.3h4.2v4.2H2.5z'
    'M9.3 9.3h4.2v4.2H9.3z"/></svg>'
)
MOON_ICON = (
    '<svg viewBox="0 0 16 16" class="moon" aria-hidden="true"><path fill="currentColor" '
    'd="M9.6 2.2a5.8 5.8 0 1 0 4.2 9.6 5.2 5.2 0 0 1-4.2-9.6Z"/></svg>'
)
SUN_ICON = (
    '<svg viewBox="0 0 16 16" class="sun" aria-hidden="true"><circle cx="8" cy="8" r="2.4" '
    'fill="currentColor"/><g stroke="currentColor" stroke-width="1.4" stroke-linecap="round">'
    '<path d="M8 1.6v1.8M8 12.6v1.8M1.6 8h1.8M12.6 8h1.8M3.4 3.4l1.3 1.3M11.3 11.3l1.3 1.3'
    'M12.6 3.4l-1.3 1.3M4.7 11.3l-1.3 1.3"/></g></svg>'
)


TOP_ICON = (
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="2" d="M12 20V5M5.5 11.5 12 5l6.5 6.5"/></svg>'
)


def _dock(parent: str | None) -> str:
    """The bar Back moves into once the page scrolls past its own Back.

    The same button as the one at the top of the page, on the left of a bar that spans
    the header's width, so on a wide screen it sits under the header's outer edge
    rather than crowding the text column. A navigation landmark straight after the
    header, so the keyboard reaches it before the page body. Hidden until the script
    finds the page scrolled past that Back; without the script it stays hidden, and the
    Back at the top still works. The front page has no Back, so it has no bar.
    """
    if parent is None:
        return ""
    return (
        '<nav class="dock" id="dock" aria-label="Page">\n'
        '<div class="dock-in">\n'
        f"{_back(parent)}\n"
        "</div>\n</nav>\n"
    )


def _to_top() -> str:
    """To top, floating at the bottom right once the page has scrolled.

    The same glass button as Back, round with only the arrow on a narrow screen and
    labelled where the margin beside the text column can hold it. Its accessible name
    is the label either way. Last in the document, after the footer, so the keyboard
    reaches it once the page has been read rather than before it.
    """
    return (
        '<button type="button" class="back fab" id="to-top" aria-label="To top">'
        f"{TOP_ICON}<span>To top</span></button>\n"
    )


def _font_preloads(main: str) -> str:
    """Preload links for the faces a page paints first.

    The body sans is on every page. The serif sets the card text, the rendered Markdown and
    a serif plugin heading, so it is preloaded only where one of those is in the page: a
    preload for a font the page never draws is bytes spent for nothing, and Chrome warns
    about it. ``crossorigin`` is required even for a same-origin font, because fonts are
    fetched in anonymous CORS mode and a preload without it is fetched twice.
    """
    urls = [site_style.SANS_URL]
    if 'class="prose-lab' in main or 'class="card"' in main or "plugin-serif" in main:
        urls.append(site_style.SERIF_URL)
    return "".join(
        f'<link rel="preload" href="{url}" as="font" type="font/woff2" crossorigin>\n'
        for url in urls
    )


def _page(
    title: str,
    main: str,
    version: str,
    *,
    current: str = "",
    parent: str | None = None,
    style: str = "",
    script: str = "",
    noindex: bool = False,
    description: str = "",
    path: str | None = None,
) -> str:
    """One document. ``main`` is already escaped HTML for the page body.

    ``current`` is the root-relative path of the page, which marks its footer link.
    ``parent`` is where Back goes without history, and None on the front page. ``style``
    and ``script`` are a page's own CSS and script, written after the shared ones; only
    the 404 and the offline page have any. ``noindex`` keeps a page out of search results.
    Every page registers the service worker, which the standalone ``/errors/`` pages
    deliberately do not. ``description`` is the page's own summary, for search results and
    link previews. ``path`` is the page's root-relative address, which makes its canonical
    and ``og:url`` on the production origin; the 404 and offline pages have none, because
    no one address is theirs.
    """
    source = _esc(SOURCE_URL)
    dock = _dock(parent)
    extra_style = f"<style>\n{style}</style>\n" if style else ""
    extra_script = f"<script>\n{script}</script>\n" if script else ""
    robots = '<meta name="robots" content="noindex">\n' if noindex else ""
    summary = _summary(description)
    about = f'<meta name="description" content="{_esc(summary)}">\n' if summary else ""
    share = f'<meta property="og:title" content="{_esc(title)}">\n'
    if summary:
        share += f'<meta property="og:description" content="{_esc(summary)}">\n'
    if path is not None:
        url = _esc(SITE_ORIGIN + path)
        about += f'<link rel="canonical" href="{url}">\n'
        share += f'<meta property="og:url" content="{url}">\n'
    return (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<meta name="catalogue-version" content="{_esc(version)}">\n'
        f"{robots}"
        '<meta name="theme-color" content="#f4f1ea">\n'
        f"<title>{html.escape(title)}</title>\n"
        f"{about}{share}"
        f'<link rel="icon" href="/{FAVICON}" type="image/png" sizes="64x64">\n'
        f'<link rel="apple-touch-icon" href="/{TOUCH_ICON}">\n'
        f"{_font_preloads(main)}"
        f"<style>\n{site_style.CSS}</style>\n"
        f"{extra_style}"
        f"<script>\n{site_style.HEAD_SCRIPT}\n</script>\n"
        "</head>\n"
        "<body>\n"
        '<a class="sr-only skip" href="#content">Skip to content</a>\n'
        '<header class="site-header" id="banner">\n'
        '<div class="bar">\n'
        f"{_menu(current)}\n"
        f"{_nav('Sections', PAGES, current)}\n"
        '<a id="home" href="/" aria-label="Home">AI</a>\n'
        f"{_nav('Primary', ELSEWHERE, cls='elsewhere')}\n"
        '<div class="tools">\n'
        '<button type="button" id="console-theme" class="tool" aria-pressed="false" '
        f'aria-label="Console theme" title="Console theme">{CONSOLE_ICON}</button>\n'
        '<button type="button" id="dark-switch" class="tool" role="switch" '
        'aria-checked="false" aria-label="Dark theme">'
        f'<span class="track"><span class="knob">{MOON_ICON}{SUN_ICON}</span></span>'
        "</button>\n"
        "</div>\n</div>\n</header>\n"
        f"{dock}"
        f'<main id="content">\n{main}\n</main>\n'
        '<footer class="site-footer">\n<div class="foot">\n'
        '<div>\n<p class="mark">AI</p>\n'
        '<p class="tag">Agent skills, subagents and slash commands.</p>\n'
        '<p class="credit">Made by Serhii Zolotov, '
        f'<a href="{source}" target="_blank" rel="noopener noreferrer">greenblacked</a></p>\n'
        "</div>\n"
        f"{_nav('Footer', PAGES + ELSEWHERE, current)}\n"
        "</div>\n</footer>\n"
        f"{_to_top()}"
        f"<script>\n{site_style.PAGE_SCRIPT}</script>\n"
        f"<script>{site_offline.REGISTER_SCRIPT}</script>\n"
        f"{extra_script}"
        "</body>\n"
        "</html>\n"
    )


BACK_ICON = (
    '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" '
    'stroke-width="2" d="M20 12H5M11.5 5.5 5 12l6.5 6.5"/></svg>'
)


def _back(parent: str) -> str:
    """A Back link: the previous page on this site, else ``parent``.

    The script returns through the browser history only when the referrer is this
    origin, so a visitor who arrived from a search engine or a new tab goes to
    ``parent`` instead of leaving the site. Without the script it is a plain link.
    """
    return f'<a class="back" href="{_esc(parent)}" data-back>{BACK_ICON}<span>Back</span></a>'


def _narrow(inner: str) -> str:
    """The column every page but the index and the plugin page sits in."""
    return f'<div class="page narrow">\n{inner}\n</div>'


def _title(title: str, lede: str = "") -> str:
    intro = f'\n<p class="lede">{_esc(lede)}</p>' if lede else ""
    return f'<h1 class="title">{_esc(title)}</h1>{intro}'


def _prose(inner: str) -> str:
    return f'<div class="prose-lab page-body">\n{inner}\n</div>'


def _skill_href(plugin: str, name: str) -> str:
    return f"/plugins/{quote(plugin, safe='')}/{quote(name, safe='')}/"


# The family plugin has no page of its own: /family/ is the FAMILY workflow and the plugin
# in one. Every link to a plugin goes through _plugin_href, so this is the single rule
# that sends the card, the lists, the breadcrumbs and a skill's Back there.
FAMILY_PLUGIN = "family"


def _plugin_href(plugin: str) -> str:
    if plugin == FAMILY_PLUGIN:
        return "/family/"
    return f"/plugins/{quote(plugin, safe='')}/"


def _blob(path: str) -> str:
    return f"{SOURCE_URL}/blob/{_source_ref}/{quote(path, safe='/-_.~')}"


def _tree(path: str) -> str:
    return f"{SOURCE_URL}/tree/{_source_ref}/{quote(path, safe='/-_.~')}"


def check_source_ref(ref: str) -> str:
    """``ref`` if it can sit in a GitHub URL path as it is; a refusal otherwise."""
    if not SOURCE_REF_PATTERN.fullmatch(ref) or ".." in ref:
        raise SystemExit(f"refusing source ref {ref!r}: not a plain branch, tag or commit")
    return ref


# --------------------------------------------------------------------- the catalogue


@dataclass
class Skill:
    name: str
    plugin: str
    directory: str
    description: str = ""
    allowed_tools: str = ""
    body: str = ""
    references: list[str] = field(default_factory=list)
    evals: list[dict] = field(default_factory=list)


@dataclass
class Part:
    """A subagent or a slash command a plugin ships."""

    plugin: str
    name: str
    path: str
    description: str = ""
    hint: str = ""


@dataclass
class Catalogue:
    root: Path
    manifest: dict
    marketplace: str
    groups: list[tuple[str, list[str]]]
    skills: list[Skill]
    agents: list[Part]
    commands: list[Part]
    eval_sets: list[list[dict]]
    blurbs: dict[str, str]
    edges: list[site_graph.Edge] = field(default_factory=list)


def _read_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _front(path: Path) -> tuple[dict[str, str], str]:
    """A file's frontmatter values and its body; empty values when it has none."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {}, ""
    try:
        values = dict(parse(text).values)
    except FrontmatterError:
        return {}, text.strip()
    return values, export_portable.strip_frontmatter(text)


def _queries(path: Path) -> list[dict]:
    """The usable entries of an eval file: a dict with a text ``query``."""
    data = _read_json(path)
    if not isinstance(data, list):
        return []
    found = []
    for entry in data:
        if isinstance(entry, dict) and isinstance(entry.get("query"), str) and entry["query"]:
            found.append(entry)
    return found


def _collapse(text: str) -> str:
    return " ".join(text.split())


def _collect_skills(root: Path) -> list[Skill]:
    skills = []
    for directory in package_skills.find_skills(root):
        name = directory.name
        plugin = directory.parent.parent.name
        for part in (name, plugin):
            if SAFE_NAME_RE.fullmatch(part) is None:
                raise SystemExit(f"refusing skill directory {part!r}: not a single path component")
        values, body = _front(directory / "SKILL.md")
        references = sorted(
            path.name
            for path in (directory / "references").glob("*.md")
            if path.is_file() and not path.name.startswith(".")
        )
        skills.append(
            Skill(
                name=name,
                plugin=plugin,
                directory=directory.relative_to(root).as_posix(),
                description=_collapse(values.get("description", "")),
                allowed_tools=_collapse(values.get("allowed-tools", "")),
                body=body,
                references=references,
                evals=_queries(directory / "evals" / "trigger-eval.json"),
            )
        )
    return skills


def _collect_parts(root: Path, plugin: str, kind: str) -> list[Part]:
    parts = []
    for path in sorted((root / "plugins" / plugin / kind).glob("*.md")):
        if not path.is_file() or SAFE_NAME_RE.fullmatch(path.stem) is None:
            continue
        values, _ = _front(path)
        parts.append(
            Part(
                plugin=plugin,
                name=path.stem,
                path=path.relative_to(root).as_posix(),
                description=_collapse(values.get("description", "")),
                hint=_collapse(values.get("argument-hint", "")),
            )
        )
    return parts


def _blurb(root: Path, plugin: str) -> str:
    if plugin in ABOUT:
        return ABOUT[plugin]
    data = _read_json(root / "plugins" / plugin / ".claude-plugin" / "plugin.json")
    description = data.get("description") if isinstance(data, dict) else None
    return _collapse(description) if isinstance(description, str) else ""


def collect(
    root: Path, manifest: dict, groups: list[tuple[str, list[str]]], skills: list[Skill]
) -> Catalogue:
    """Everything the pages below say, read once from the repository."""
    plugins = [plugin for plugin, _ in groups]
    plugins += sorted(
        path.name
        for path in (root / "plugins").glob("*")
        if path.is_dir() and path.name not in plugins
    )
    agents: list[Part] = []
    commands: list[Part] = []
    eval_sets = [skill.evals for skill in skills if skill.evals]
    for plugin in plugins:
        if SAFE_NAME_RE.fullmatch(plugin) is None:
            continue
        agents += _collect_parts(root, plugin, "agents")
        commands += _collect_parts(root, plugin, "commands")
        for path in sorted((root / "plugins" / plugin / "agents" / "evals").glob("*.json")):
            queries = _queries(path)
            if queries:
                eval_sets.append(queries)
    return Catalogue(
        root=root,
        manifest=manifest,
        marketplace=manifest["name"],
        groups=groups,
        skills=skills,
        agents=agents,
        commands=commands,
        eval_sets=eval_sets,
        blurbs={plugin: _blurb(root, plugin) for plugin in plugins},
        edges=site_graph.derive_edges(skills, agents),
    )


# ------------------------------------------------------------------------ the index


def _finder(label: str, count: str) -> str:
    return (
        '<div class="finder" id="finder">\n'
        f'<label><span class="sr-only">{_esc(label)}</span>\n'
        f'<input id="find" type="search" autocomplete="off" placeholder="{_esc(label)}"></label>\n'
        f'<p class="small" id="count" aria-live="polite">{_esc(count)}</p>\n'
        "</div>\n"
    )


# The site keeps its name and says what it is; the bare name told a search result nothing.
INDEX_TITLE = "AI · Agent skills and subagents, installed one plugin at a time"


# The headline says to install only the ones you want, so the lede under it says what the
# catalogue covers and never the headline again. It is fixed rather than read from the manifest:
# the manifest's text is free-form, and a rule for keeping its sentences out of the hero is a
# rule that fails on the next description anyone writes.
HOME_LEDE = (
    "Agent skills, subagents and slash commands for engineering, design, games, leadership "
    "and life outside work."
)


def render_index(catalogue: Catalogue, version: str) -> str:
    """The front page: one section per plugin. Every value from the repository is escaped."""
    intro = f'<p class="lede">{_esc(HOME_LEDE)}</p>\n'
    sections = []
    for plugin, archives in catalogue.groups:
        names = [skill.name for skill in catalogue.skills if skill.plugin == plugin]
        blurb = catalogue.blurbs.get(plugin, "")
        about = f'<p class="blurb">{_esc(blurb)}</p>\n' if blurb else ""
        sections.append(
            f'<section class="plugin" data-plugin="{_esc(plugin.lower())}" '
            f'data-blurb="{_esc(blurb.lower())}" '
            f'data-skills="{_esc(" ".join(name.lower() for name in names))}">\n'
            '<div class="row">\n'
            f'<h2><a href="{_esc(_plugin_href(plugin))}">{_esc(plugin)}</a></h2>\n'
            f'<p class="small">{_esc(_plural(len(archives), "skill"))}</p>\n'
            "</div>\n"
            f'{about}<p class="small hits" hidden></p>\n'
            "</section>"
        )
    plugin_count = len(catalogue.groups)
    skill_count = len(catalogue.skills)
    main = (
        '<section class="wrap hero">\n'
        f"<h1>{_esc(_count_word(plugin_count))} {'plugin' if plugin_count == 1 else 'plugins'}. "
        "Install <span>only the ones</span> you want.</h1>\n"
        '<div class="side">\n'
        f"{intro}"
        f'<p class="small counts">{_esc(_plural(plugin_count, "plugin"))}'
        f" · {_esc(_plural(skill_count, 'skill'))}</p>\n"
        '<div class="hero-actions">\n'
        '<a class="pill" href="/start/">Install</a>\n'
        f'<a class="hero-more" href="{_esc(SOURCE_URL)}" target="_blank" '
        'rel="noopener noreferrer">View source</a>\n'
        "</div>\n"
        "</div>\n"
        "</section>\n"
        '<section class="wrap listing">\n'
        '<p class="lede after">Once a plugin is installed, its skills load themselves '
        "when a request matches.</p>\n"
        f"{_finder('Find a plugin', _plural(plugin_count, 'plugin'))}"
        '<p class="none" id="none" hidden>Nothing matches that name.</p>\n'
        f'<div id="list">\n{"".join(sections)}\n</div>\n'
        "</section>\n"
    )
    return _page(
        INDEX_TITLE,
        main,
        version,
        description=HOME_LEDE,
        path="/",
    )


# ------------------------------------------------------------------ a plugin's page


def _install_line(plugin: str, marketplace: str) -> str:
    return f"/plugin install {plugin}@{marketplace}"


def _code_block(text: str) -> str:
    return f'<pre tabindex="0"><code>{_esc(text)}\n</code></pre>'


def _plugin_word(plugin: str, look: site_style.PluginLook) -> str:
    """A plugin's name as the page heading: one coloured span per capital.

    The look's entrance animates the spans by CSS alone, so a visitor with motion reduced
    or scripts off reads the finished word. ``plugin`` is what a screen reader hears
    instead of the letters, which are hidden from it.
    """
    letters = "".join(f'<span class="pl">{_esc(char.upper())}</span>' for char in plugin)
    caret = '<span class="caret"></span>' if look.caret else ""
    serif = " plugin-serif" if look.serif else ""
    return (
        f'<h1 class="title plugin-word{serif}"><span class="sr-only">{_esc(plugin)}</span>'
        f'<span class="plugin-letters" aria-hidden="true">{letters}{caret}</span></h1>'
    )


def render_plugin(plugin: str, catalogue: Catalogue, version: str) -> str:
    """A plugin's page: its name, what it is for, how to install it and its skills.

    A plugin with a look in ``site_style.PLUGIN_LOOKS`` gets its own palette and
    entrance. One without falls back to the plain heading and rows rather than failing
    the build, because a new plugin should not need a design before it can be listed;
    a test fails when the marketplace names a plugin that has no look, so the gap is
    seen in review and not left as a plain page nobody chose.
    """
    look = site_style.PLUGIN_LOOKS.get(plugin)
    skills = [skill for skill in catalogue.skills if skill.plugin == plugin]
    blurb = catalogue.blurbs.get(plugin, "")
    about = f'<p class="lede">{_esc(blurb)}</p>\n' if blurb else ""
    items = _skill_items(plugin, skills)
    install = _code_block(_install_line(plugin, catalogue.marketplace))
    if look is None:
        frame, heading = "page", f'<h1 class="title-xl">{_esc(plugin)}</h1>'
    else:
        frame = f"page plugin-page {site_style.plugin_class(plugin)}"
        heading = _plugin_word(plugin, look)
    main = (
        f'<div class="{frame}">\n'
        f"{_back('/')}\n"
        f"{heading}\n"
        f"{about}"
        f'<p class="small count">{_esc(_plural(len(skills), "skill"))}</p>\n'
        f'<div class="install">{install}</div>\n'
        f"{_finder('Find a skill', _plural(len(skills), 'skill'))}"
        '<p class="none" id="none" hidden>Nothing matches that name.</p>\n'
        f'<ul class="skills" id="list">\n{items}\n</ul>\n'
        f"{site_graph.render(plugin, catalogue.edges, _skill_href)}"
        "</div>"
    )
    return _page(
        f"{plugin} · AI",
        main,
        version,
        parent="/",
        description=blurb or f"The {plugin} plugin: {_plural(len(skills), 'skill')}.",
        path=_plugin_href(plugin),
    )


# -------------------------------------------------------------------- a skill's page


def _owner(expected: object, catalogue: Catalogue) -> str:
    """The winner a near-miss names: a link when it is a skill, text otherwise."""
    if not isinstance(expected, str) or not expected.strip():
        return ""
    name = expected.strip()
    owner = next((skill for skill in catalogue.skills if skill.name == name), None)
    if owner is not None:
        href = _esc(_skill_href(owner.plugin, owner.name))
        return f' <span class="say">→</span> <a href="{href}">{_esc(name)}</a>'
    kind = " (subagent)" if any(agent.name == name for agent in catalogue.agents) else ""
    return f' <span class="say">→</span> <code>{_esc(name)}</code>{_esc(kind)}'


def render_skill(skill: Skill, catalogue: Catalogue, version: str) -> str:
    slugs = site_markdown.Slugs()
    archive = f"/skills/{quote(skill.name, safe='')}.skill"
    crumbs = (
        f"{_back(_plugin_href(skill.plugin))}\n"
        '<nav class="crumbs" aria-label="Skill">'
        '<a href="/">Catalogue</a>'
        f'<a href="{_esc(_plugin_href(skill.plugin))}">{_esc(skill.plugin)}</a>'
        f'<a class="quiet" href="{_esc(_blob(skill.directory + "/SKILL.md"))}" target="_blank" '
        'rel="noopener noreferrer">On GitHub</a>'
        "</nav>"
    )
    # A routing description is written for the model, up to nine hundred characters. The
    # first sentence says what the skill is for; the rest waits behind the install block.
    lead, rest = _lead(skill.description)
    routing = (
        f'<details class="routing"><summary>When it fires</summary><p>{_esc(rest)}</p></details>'
        if rest
        else ""
    )
    parts = [
        f"<h1>{_esc(skill.name)}</h1>",
        f'<p class="lead">{_esc(lead)}</p>' if lead else "",
        '<div class="actions">'
        f'<a class="pill" href="{_esc(archive)}">Download</a>'
        f'<a class="pill" href="{_esc(_tree(skill.directory))}" target="_blank" '
        'rel="noopener noreferrer">View source</a>'
        "</div>",
        f'<h2 id="{slugs.take("Install")}">Install</h2>',
        _code_block(_install_line(skill.plugin, catalogue.marketplace)),
        routing,
    ]
    if skill.allowed_tools:
        parts.append(f"<p>Allowed tools: <code>{_esc(skill.allowed_tools)}</code></p>")
    if skill.body:
        parts.append(
            site_markdown.render(skill.body, source_dir=skill.directory, offset=1, slugs=slugs)
        )
    if skill.references:
        items = "\n".join(
            f'<li><a href="{_esc(_blob(f"{skill.directory}/references/{name}"))}" '
            'target="_blank" rel="noopener noreferrer">'
            f"<code>references/{_esc(name)}</code></a></li>"
            for name in skill.references
        )
        parts.append(f'<h2 id="{slugs.take("References")}">References</h2>\n<ul>\n{items}\n</ul>')
    fires = [e["query"] for e in skill.evals if e.get("should_trigger") is True]
    elsewhere = [e for e in skill.evals if e.get("should_trigger") is False]
    if fires:
        items = "\n".join(f"<li>“{_esc(query)}”</li>" for query in fires)
        heading = f'<h2 id="{slugs.take("Fires on")}">Fires on</h2>'
        parts.append(f"{heading}\n<ul>\n{items}\n</ul>")
    if elsewhere:
        items = "\n".join(
            f"<li>“{_esc(entry['query'])}”{_owner(entry.get('expected'), catalogue)}</li>"
            for entry in elsewhere
        )
        heading = f'<h2 id="{slugs.take("Goes elsewhere")}">Goes elsewhere</h2>'
        parts.append(f"{heading}\n<ul>\n{items}\n</ul>")
    inner = (
        crumbs
        + '\n<article class="prose-lab">\n'
        + "\n".join(p for p in parts if p)
        + "\n</article>"
    )
    main = _narrow(inner)
    return _page(
        f"{skill.name} · AI",
        main,
        version,
        parent=_plugin_href(skill.plugin),
        description=lead or f"The {skill.name} skill, in the {skill.plugin} plugin.",
        path=_skill_href(skill.plugin, skill.name),
    )


# ------------------------------------------------------------------------ /start/


START_LEDE = "Install one plugin, or the lot. The skills load themselves when a request matches."


def render_start(catalogue: Catalogue, version: str) -> str:
    slugs = site_markdown.Slugs()
    repo = SOURCE_URL.removeprefix("https://github.com/")
    add = f"/plugin marketplace add {repo}"
    lines = [add]
    lines += [_install_line(plugin, catalogue.marketplace) for plugin, _ in catalogue.groups]
    lines.append("/reload-plugins")
    # One plugin first, because the page promises "one plugin, or the lot" and a reader
    # who sees only the lot has to work out how to take less.
    first = catalogue.groups[0][0] if catalogue.groups else ""
    one = "\n".join([add, _install_line(first, catalogue.marketplace), "/reload-plugins"])
    items = []
    for plugin, archives in catalogue.groups:
        blurb = catalogue.blurbs.get(plugin, "")
        said = f" {_esc(blurb)}" if blurb else ""
        items.append(
            f'<li><a href="{_esc(_plugin_href(plugin))}"><code>{_esc(plugin)}</code></a> — '
            f"{_esc(_plural(len(archives), 'skill'))}.{said}</li>"
        )
    parts = [
        f'<h2 id="{slugs.take("Install in Claude Code")}">Install in Claude Code</h2>',
        "<p>Register the marketplace once, install the plugins you will use, and reload. "
        "Every plugin installs on its own; each description a plugin ships sits in context "
        "for the whole session, so install only what you need.</p>",
        _code_block(one) if first else "",
        "<p>To install every plugin, add one line for each, then reload once:</p>",
        _code_block("\n".join(lines)),
        f"<ul>\n{chr(10).join(items)}\n</ul>",
        f'<h2 id="{slugs.take("Install in other tools")}">Install in other tools</h2>',
        '<p>Download <a href="/portable-skills.zip"><code>portable-skills.zip</code></a>: '
        "the same skills as plain Markdown files, with a router that says when to open "
        "each one. It works wherever you can attach files or put text in an instructions "
        "file.</p>",
    ]
    # The orientation guide comes first, then the longer usage guide.
    for name in ("getting-started.md", "using.md"):
        guide = catalogue.root / "docs" / name
        if guide.is_file():
            try:
                text = guide.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                text = ""
            if text.strip():
                parts.append(site_markdown.render(text, source_dir="docs", offset=1, slugs=slugs))
    main = _narrow(
        _back("/")
        + "\n"
        + _title(
            "Getting started",
            START_LEDE,
        )
        + "\n"
        + _prose("\n".join(parts))
    )
    return _page(
        "Getting started · AI",
        main,
        version,
        current="/start/",
        parent="/",
        description=START_LEDE,
        path="/start/",
    )


# --------------------------------------------------------------------- /workflows/


def _part_item(part: Part, *, command: bool) -> str:
    # An installed plugin's command runs as /plugin:name, so that is the name to show.
    label = f"/{part.plugin}:{part.name}" if command else part.name
    href = _esc(_blob(part.path))
    link = f'<a href="{href}" rel="noopener noreferrer"><code>{_esc(label)}</code></a>'
    hint = f" <code>{_esc(part.hint)}</code>" if part.hint else ""
    text = f" — {_esc(part.description)}" if part.description else ""
    return f"<li>{link}{hint}{text}</li>"


def render_workflows(catalogue: Catalogue, version: str) -> str:
    slugs = site_markdown.Slugs()
    skills, agents, commands = len(catalogue.skills), len(catalogue.agents), len(catalogue.commands)
    parts = [
        f'<h2 id="{slugs.take("How they fit together")}">How they fit together</h2>',
        f"<p>A <strong>skill</strong> is a Markdown procedure that loads on its own when a "
        f"request matches its description ({_esc(_plural(skills, 'skill'))} here). "
        f"A <strong>subagent</strong> works in a context of its own: the main agent delegates "
        "to one when the work would otherwise fill the session with material you do not need "
        f"afterwards, and gets the conclusion back ({_esc(_plural(agents, 'subagent'))} here). "
        f"A <strong>slash command</strong> runs only when you type it, so it suits work that "
        f"takes an argument ({_esc(_plural(commands, 'command'))} here).</p>",
        "<p>A plugin ships whichever of the three it has, and installing the plugin installs "
        "them together.</p>",
    ]
    order = [plugin for plugin, _ in catalogue.groups]
    order += sorted({part.plugin for part in catalogue.agents + catalogue.commands} - set(order))
    for plugin in order:
        mine_commands = [part for part in catalogue.commands if part.plugin == plugin]
        mine_agents = [part for part in catalogue.agents if part.plugin == plugin]
        if not mine_commands and not mine_agents:
            continue
        parts.append(f'<h2 id="{slugs.take(plugin)}">{_esc(plugin)}</h2>')
        if mine_commands:
            items = "\n".join(_part_item(part, command=True) for part in mine_commands)
            parts.append(f'<h3 id="{slugs.take(plugin + " commands")}">Commands</h3>')
            parts.append(f"<ul>\n{items}\n</ul>")
        if mine_agents:
            items = "\n".join(_part_item(part, command=False) for part in mine_agents)
            parts.append(f'<h3 id="{slugs.take(plugin + " subagents")}">Subagents</h3>')
            parts.append(f"<ul>\n{items}\n</ul>")
    if not catalogue.agents and not catalogue.commands:
        parts.append("<p>No subagents or slash commands ship in this build.</p>")
    main = _narrow(
        _back("/") + "\n" + _title("Workflows", WORKFLOWS_LEDE) + "\n" + _prose("\n".join(parts))
    )
    return _page(
        "Workflows · AI",
        main,
        version,
        current="/workflows/",
        parent="/",
        description=WORKFLOWS_LEDE,
        path="/workflows/",
    )


WORKFLOWS_LEDE = "The subagents and slash commands that ship beside the skills, by plugin."
EXAMPLES_LEDE = "What you type, and the skill it reaches. Nobody types a skill name."

# ---------------------------------------------------------------------- /examples/


def readme_section(text: str, title: str) -> str | None:
    """A README's ``## title`` section: its heading up to the next ``##`` heading."""
    collected: list[str] = []
    inside = False
    fence = ""
    for line in text.split("\n"):
        stripped = line.strip()
        marker = stripped[:3] if stripped[:3] in ("```", "~~~") else ""
        if marker and not fence:
            fence = marker
        elif marker and marker == fence:
            fence = ""
        if not fence and not marker and re.match(r"^## +", line):
            if inside:
                break
            inside = line[3:].strip() == title
        if inside:
            collected.append(line)
    return "\n".join(collected).strip() or None


def render_examples(catalogue: Catalogue, version: str) -> str:
    slugs = site_markdown.Slugs()
    parts = []
    readme = catalogue.root / "README.md"
    if readme.is_file():
        try:
            section = readme_section(
                readme.read_text(encoding="utf-8"), "What a real week looks like"
            )
        except (OSError, UnicodeDecodeError):
            section = None
        if section:
            parts.append(site_markdown.render(section, offset=0, slugs=slugs))
    order = [plugin for plugin, _ in catalogue.groups]
    for plugin in order:
        rows = []
        for skill in catalogue.skills:
            if skill.plugin != plugin:
                continue
            said = [e["query"] for e in skill.evals if e.get("should_trigger") is True][:3]
            link = f'<a href="{_esc(_skill_href(plugin, skill.name))}">{_esc(skill.name)}</a>'
            rows += [
                f'<li><span class="say">You say:</span> “{_esc(query)}” '
                f'<span class="say">→</span> {link}</li>'
                for query in said
            ]
        if rows:
            parts.append(f'<h2 id="{slugs.take(plugin)}">{_esc(plugin)}</h2>')
            parts.append("<ul>\n" + "\n".join(rows) + "\n</ul>")
    if not parts:
        parts.append("<p>No examples are available in this build.</p>")
    body = "\n".join(parts)
    # The page runs to a hundred and seventy thousand pixels on a phone, so the way to a
    # plugin's examples is a link at the top rather than a long scroll.
    jumps = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    if jumps:
        items = "\n".join(f'<li><a href="#{anchor}">{label}</a></li>' for anchor, label in jumps)
        body = f'<nav class="contents" aria-label="Contents">\n<ul>\n{items}\n</ul>\n</nav>\n{body}'
    main = _narrow(_back("/") + "\n" + _title("Examples", EXAMPLES_LEDE) + "\n" + _prose(body))
    return _page(
        "Examples · AI",
        main,
        version,
        current="/examples/",
        parent="/",
        description=EXAMPLES_LEDE,
        path="/examples/",
    )


# ----------------------------------------------------------------------- /quality/


def _count_row(label: str, value: object) -> str:
    return f'<tr><th scope="row">{_esc(label)}</th><td class="num">{_esc(str(value))}</td></tr>'


def _table(
    head: list[str],
    rows: list[str],
    *,
    label: str,
    numeric: frozenset[int] | set[int] = frozenset(),
) -> str:
    cells = "".join(
        f'<th class="num">{_esc(label)}</th>' if n in numeric else f"<th>{_esc(label)}</th>"
        for n, label in enumerate(head)
    )
    return (
        f'<div class="table-wrap" tabindex="0" role="region" aria-label="{_esc(label)}">'
        "<table>\n"
        f"<thead><tr>{cells}</tr></thead>\n<tbody>\n{chr(10).join(rows)}\n</tbody>\n"
        "</table></div>"
    )


def eval_totals(eval_sets: list[list[dict]]) -> dict[str, int]:
    """Query counts across every eval set: positives, negatives and routed negatives."""
    positives = negatives = routed = 0
    for entries in eval_sets:
        for entry in entries:
            if entry.get("should_trigger") is True:
                positives += 1
            elif entry.get("should_trigger") is False:
                negatives += 1
                if isinstance(entry.get("expected"), str) and entry["expected"].strip():
                    routed += 1
    return {
        "sets": len(eval_sets),
        "queries": positives + negatives,
        "positives": positives,
        "negatives": negatives,
        "routed": routed,
    }


def _coverage_floor(root: Path) -> str | None:
    try:
        text = (root / "pyproject.toml").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return None
    match = re.search(r"^fail_under\s*=\s*(\d+(?:\.\d+)?)\s*(?:#.*)?$", text, re.M)
    return match.group(1) if match else None


def _benchmark_cases(root: Path) -> int | None:
    base = root / ".claude" / "agents" / "benchmarks"
    if not base.is_dir():
        return None
    return sum(1 for _ in base.glob("*/*/case.json"))


def _lesson_titles(root: Path) -> list[str]:
    try:
        text = (root / "docs" / "review-lessons.md").read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    titles = []
    fence = ""
    for line in text.split("\n"):
        marker = line.strip()[:3]
        if marker in ("```", "~~~"):
            fence = "" if fence == marker else (fence or marker)
        elif not fence and line.startswith("### ") and line[4:].strip():
            titles.append(line[4:].strip())
    return titles


QUALITY_LEDE = "Figures worked out from the repository when this site was built."


def render_quality(catalogue: Catalogue, version: str) -> str:
    slugs = site_markdown.Slugs()
    root = catalogue.root

    def heading(text: str) -> str:
        return f'<h2 id="{slugs.take(text)}">{_esc(text)}</h2>'

    counts = _table(
        ["What", "How many"],
        [
            _count_row("Plugins", len(catalogue.groups)),
            _count_row("Skills", len(catalogue.skills)),
            _count_row("Subagents", len(catalogue.agents)),
            _count_row("Slash commands", len(catalogue.commands)),
        ],
        label="What is in the catalogue",
        numeric={1},
    )
    totals = eval_totals(catalogue.eval_sets)
    evals = _table(
        ["Trigger evals", "How many"],
        [
            _count_row("Eval sets", totals["sets"]),
            _count_row("Queries", totals["queries"]),
            _count_row("Should fire", totals["positives"]),
            _count_row("Should not fire", totals["negatives"]),
            _count_row("Not firing, with a named owner", totals["routed"]),
        ],
        label="Trigger evals",
        numeric={1},
    )
    parts = [
        heading("What is in the catalogue"),
        counts,
        heading("Trigger evals"),
        "<p>Each skill and subagent has a set of queries it should fire on and near-misses "
        "it should not. A near-miss that names the skill that should win it is what shows "
        "one description taking another's queries.</p>",
        evals,
    ]
    sizes: dict[str, int] = {}
    for skill in catalogue.skills:
        sizes[skill.plugin] = sizes.get(skill.plugin, 0) + len(skill.description)
    budget = _read_json(root / "listing-budget.json")
    ceilings = budget.get("plugins") if isinstance(budget, dict) else None
    if isinstance(ceilings, dict) and sizes:
        rows = []
        for plugin, _ in catalogue.groups:
            ceiling = ceilings.get(plugin)
            shown = (
                f"{ceiling:,}"
                if isinstance(ceiling, int) and not isinstance(ceiling, bool)
                else "—"
            )
            rows.append(
                f'<tr><th scope="row">{_esc(plugin)}</th>'
                f'<td class="num">{sizes.get(plugin, 0):,}</td>'
                f'<td class="num">{_esc(shown)}</td></tr>'
            )
        parts += [
            heading("Description listing"),
            "<p>Every description a plugin ships sits in context for the whole session, so each "
            "plugin has a ceiling, in characters, that a new skill has to be a decision to "
            "raise.</p>",
            _table(
                ["Plugin", "Characters", "Ceiling"],
                rows,
                label="Description listing",
                numeric={1, 2},
            ),
        ]
    checks = []
    floor = _coverage_floor(root)
    if floor is not None:
        checks.append(_count_row("Test coverage floor", f"{floor}%"))
    cases = _benchmark_cases(root)
    if cases is not None:
        checks.append(_count_row("Reviewer benchmark cases", cases))
    if checks:
        parts += [heading("Gates"), _table(["Gate", "Value"], checks, label="Gates", numeric={1})]
    titles = _lesson_titles(root)
    if titles:
        items = "\n".join(f"<li>{_esc(title)}</li>" for title in titles)
        parts += [
            heading("What review has caught"),
            "<p>Each entry is a defect class a review found once, with the check that now "
            f'catches it, recorded in <a href="{_esc(_blob("docs/review-lessons.md"))}" '
            'rel="noopener noreferrer"><code>docs/review-lessons.md</code></a>.</p>',
            f"<ul>\n{items}\n</ul>",
        ]
    links = []
    if (root / "docs" / "ci.md").is_file():
        links.append(
            f'<li><a href="{_esc(_blob("docs/ci.md"))}" rel="noopener noreferrer">'
            "What CI checks</a></li>"
        )
    links.append(
        f'<li><a href="{_esc(SOURCE_URL)}/actions" rel="noopener noreferrer">'
        "Recent runs on GitHub Actions</a></li>"
    )
    parts += [heading("Read more"), "<ul>\n" + "\n".join(links) + "\n</ul>"]
    main = _narrow(
        _back("/")
        + "\n"
        + _title("Quality evidence", QUALITY_LEDE)
        + "\n"
        + _prose("\n".join(parts))
    )
    return _page(
        "Quality evidence · AI",
        main,
        version,
        current="/quality/",
        parent="/",
        description=QUALITY_LEDE,
        path="/quality/",
    )


# ------------------------------------------------------------------------ /pricing/


def render_pricing(version: str) -> str:
    """The source-linked AI subscription calculator, all arithmetic in the browser."""
    return _page(
        "AI subscription pricing · AI",
        site_pricing.render_main(_back("/")),
        version,
        current="/pricing/",
        parent="/",
        description=site_pricing.LEDE,
        path="/pricing/",
        style=site_pricing.STYLE,
        script=site_pricing.SCRIPT,
    )


# ------------------------------------------------------------------------ /family/

FAMILY_LEDE = (
    "Frame · Architect · Make · Inspect · Launch · Yield — one "
    "workflow from a vague request to a measured outcome."
)

# The pages this file draws by hand rather than from a plugin's own files. The workflow
# is the product here, so it gets a stage timeline, a profile picker and a checklist
# rather than the generated prose and tables every other page falls back to. /family/
# is also the family plugin's page, so it carries the install line, the skills and the
# subagents a plugin page would.
FAMILY_STAGES = (
    ("F", "Frame", "What problem, for whom, what done means, and the smallest valuable slice."),
    (
        "A",
        "Architect",
        "The approach, the boundaries, the interfaces, and the hardest decision to reverse.",
    ),
    ("M", "Make", "The order the slice is built in, and the proof each step carries."),
    ("I", "Inspect", "Whether the change is correct, safe and accessible, with evidence."),
    ("L", "Launch", "Whether it is ready to reach users, and how it comes back."),
    ("Y", "Yield", "What the outcome teaches the next slice, fed back into Frame."),
)

# What the stage list shows when a stage is opened. The verdict words and where each one
# goes are the routing table in plugins/family/skills/family-relay/SKILL.md; the first
# question and the waiver rule are in family-workflow/references/stages.md. They are
# copied here, not parsed, because the page has to say them in one short line each.
FAMILY_DETAILS = {
    "F": {
        "agent": "framer",
        "verdicts": (
            ("FRAMED", "the main conversation, which accepts the slice, then architect"),
            ("NEEDS INPUT", "the main conversation, then framer again"),
            ("NOT FRAMED", "the main conversation"),
        ),
        "question": "Did the last slice change the problem?",
        "waiver": "No. Every later stage builds on it, and it is one page.",
    },
    "A": {
        "agent": "architect",
        "verdicts": (
            ("PROPOSED", "the main conversation, which accepts the approach, then maker"),
            ("NEEDS FRAME", "framer"),
            ("BLOCKED", "the main conversation"),
        ),
        "question": "Does the approach survive the constraints?",
        "waiver": (
            "Yes, when the slice carries no hard-to-reverse decision. "
            "Write the waiver with the reason and the risk."
        ),
    },
    "M": {
        "agent": "maker",
        "verdicts": (
            ("PLAN READY", "the build"),
            ("ON PLAN", "inspector"),
            ("DIVERGED", "architect, never maker again"),
            ("BLOCKED", "the main conversation"),
        ),
        "question": "Which step can be shown working first?",
        "waiver": "No. The plan may be one line for a one-file change, but it is written.",
    },
    "I": {
        "agent": "inspector",
        "verdicts": (
            ("PASS", "launcher, once the Inspect owner answers the go or no-go"),
            (
                "FIX",
                "the build for each FAILS line; the Inspect owner for each NOT ASSESSED one",
            ),
            ("STOP", "a person"),
        ),
        "question": "Does the change meet the success criterion?",
        "waiver": "No.",
    },
    "L": {
        "agent": "launcher",
        "verdicts": (
            ("READY", "the release owner, who ships and measures the signal, then yielder"),
            ("N-A", "the main conversation, to write the Launch waiver, then yielder"),
            ("NOT READY", "the stage that owns the missing piece"),
        ),
        "question": "Is there a way back?",
        "waiver": (
            "Yes, only when there are no users to reach and the way back is the previous "
            "version. Write the waiver with the reason and the risk."
        ),
    },
    "Y": {
        "agent": "yielder",
        "verdicts": (
            ("YIELDED", "framer, with the next slice"),
            ("INSUFFICIENT EVIDENCE", "the main conversation"),
        ),
        "question": "What did the criterion measure?",
        "waiver": "No. It may be three sentences.",
    },
}

FAMILY_PROFILES = (
    ("Solo", "One person runs all six stages, with the agents as independent checkers."),
    ("Developer", "Frame, Architect, Make and Yield owned; Inspect and Launch handed off."),
    ("QA", "Inspect owned, with acceptance criteria pushed back into Frame and Architect."),
    ("Team", "All six with a named owner and a handoff contract between each stage."),
)

# For each profile: the radio value, the skill it starts from, the stages it owns and the
# stages it only pushes into. A stage of the second kind is not dimmed, because the
# profile still reaches it, but it is not highlighted either.
FAMILY_PICKS = (
    ("Solo", "solo", "solo-development", "FAMILY", ""),
    ("Developer", "developer", "developer-workflow", "FAMY", ""),
    ("QA", "qa", "qa-workflow", "I", "FA"),
    ("Team", "team", "team-workflow", "FAMILY", ""),
)

# A line under a stage that only shows while that profile is picked.
FAMILY_NOTES = {
    ("developer", "I"): "Handed off to someone independent of the developer.",
    ("developer", "L"): "Handed off to someone independent of the developer.",
    ("qa", "F"): "QA pushes testable acceptance criteria into this stage.",
    ("qa", "A"): "QA pushes testable acceptance criteria into this stage.",
}


def _family_word(name: str) -> str:
    """The F.A.M.I.L.Y. heading, typed in one stage letter and its dot at a time.

    CSS alone animates it, so a visitor with motion reduced or scripts off still reads
    the whole word; ``name`` is what a screen reader hears instead of twelve characters.
    """
    typed = "".join(
        f'<span class="fl stage-{letter.lower()}">'
        f'<span class="fk">{letter}</span><span class="fd">.</span></span>'
        for letter, _, _ in FAMILY_STAGES
    )
    return (
        f'<h1 class="title family-word"><span class="sr-only">{_esc(name)}</span>'
        f'<span class="typed" aria-hidden="true">{typed}<span class="caret"></span></span></h1>'
    )


def _skill_items(plugin: str, skills: list[Skill]) -> str:
    """The finder's rows: one link per skill, each carrying the name the finder matches."""
    return "\n".join(
        f'<li data-name="{_esc(skill.name.lower())}">'
        f'<a href="{_esc(_skill_href(plugin, skill.name))}">{_esc(skill.name)}</a></li>'
        for skill in skills
    )


def _agent_line(description: str) -> str:
    """The first clause of an agent's description: the part before its first dash."""
    clause = description.split(" — ", 1)[0]
    return clause.split(". ", 1)[0].rstrip(".")


def _family_stage(letter: str, name: str, text: str) -> str:
    detail = FAMILY_DETAILS[letter]
    slug = letter.lower()
    own = [pick[1] for pick in FAMILY_PICKS if letter in pick[3]]
    feeds = [pick[1] for pick in FAMILY_PICKS if letter in pick[4]]
    routes = "\n".join(
        f"<div><dt><code>{_esc(word)}</code></dt><dd>→ {_esc(target)}</dd></div>"
        for word, target in detail["verdicts"]
    )
    notes = "".join(
        f'<p class="note" data-for="{_esc(profile)}">{_esc(note)}</p>'
        for (profile, key), note in FAMILY_NOTES.items()
        if key == letter
    )
    return (
        f'<li class="stage-{slug}" data-own="{" ".join(own)}" data-feeds="{" ".join(feeds)}">\n'
        "<details>\n"
        f'<summary><span class="letter" aria-hidden="true">{letter}</span>'
        f"<h3>{_esc(name)}</h3>"
        f'<span class="line">{_esc(text)}</span>'
        f'<span class="chev" aria-hidden="true"></span></summary>\n'
        '<div class="more">\n'
        '<dl class="facts">\n'
        f"<div><dt>Agent</dt><dd><code>{_esc(detail['agent'])}</code></dd></div>\n"
        f"<div><dt>First question</dt><dd>{_esc(detail['question'])}</dd></div>\n"
        f"<div><dt>Waivable</dt><dd>{_esc(detail['waiver'])}</dd></div>\n"
        "</dl>\n"
        '<p class="routes-head">The verdict it returns, and where it goes next</p>\n'
        f'<dl class="routes">\n{routes}\n</dl>\n'
        "</div>\n"
        "</details>\n"
        f"{notes}"
        "</li>"
    )


def _family_picker(catalogue: Catalogue) -> str:
    names = {skill.name for skill in catalogue.skills if skill.plugin == FAMILY_PLUGIN}
    said = dict(FAMILY_PROFILES)
    choices = "".join(
        f'<label class="chip"><input type="radio" name="profile" value="{_esc(slug)}"> '
        f"<span>{_esc(label)}</span></label>"
        for label, slug, _, _, _ in FAMILY_PICKS
    )
    panels = []
    for label, slug, skill, _, _ in FAMILY_PICKS:
        link = (
            f'<a href="{_esc(_skill_href(FAMILY_PLUGIN, skill))}">{_esc(skill)}</a>'
            if skill in names
            else f"<code>{_esc(skill)}</code>"
        )
        panels.append(
            f'<p class="start" data-for="{_esc(slug)}"><strong>{_esc(label)}</strong> '
            f"starts from {link}. {_esc(said[label])}</p>"
        )
    return (
        '<form class="picker">\n'
        "<fieldset>\n"
        "<legend>Who is running it?</legend>\n"
        f'<div class="chips">{choices}</div>\n'
        "</fieldset>\n"
        '<button type="reset" class="family-reset">Clear</button>\n'
        "</form>\n" + "\n".join(panels)
    )


def _family_checklist() -> str:
    rows = "\n".join(
        f'<li class="stage-{letter.lower()}"><label class="check">'
        f'<input type="checkbox" data-gate="{letter.lower()}" autocomplete="off">'
        f'<span class="what"><span class="k">{_esc(name)}</span> '
        f"{_esc(FAMILY_DETAILS[letter]['question'])}</span></label></li>"
        for letter, name, _ in FAMILY_STAGES
    )
    return (
        '<ul class="family-checks">\n'
        f"{rows}\n</ul>\n"
        '<button type="button" class="family-reset" data-slice-reset>Reset</button>'
    )


def render_family(catalogue: Catalogue, version: str) -> str:
    plugin = FAMILY_PLUGIN
    skills = [skill for skill in catalogue.skills if skill.plugin == plugin]
    by_name = {agent.name: agent for agent in catalogue.agents if agent.plugin == plugin}
    order = [detail["agent"] for detail in FAMILY_DETAILS.values()]
    agents = [by_name[name] for name in order if name in by_name]
    agents += [by_name[name] for name in sorted(by_name) if name not in order]
    stages = "\n".join(_family_stage(*stage) for stage in FAMILY_STAGES)
    profiles = "\n".join(
        f"<li><h3>{_esc(name)}</h3><p>{_esc(text)}</p></li>" for name, text in FAMILY_PROFILES
    )
    agent_items = "\n".join(
        f'<li><a href="{_esc(_blob(agent.path))}" rel="noopener noreferrer">'
        f"<code>{_esc(agent.name)}</code></a>"
        + (f" — {_esc(_agent_line(agent.description))}" if agent.description else "")
        + "</li>"
        for agent in agents
    )
    subagents = (
        '<section class="family-section">\n<h2>The subagents</h2>\n'
        "<p>One per stage, none with editing tools, so the main conversation keeps the "
        "conclusion of a stage and not the material it read. The inspector can still run "
        "commands, so it runs checks only on a change the owner wrote.</p>\n"
        f'<ul class="family-agents">\n{agent_items}\n</ul>\n</section>\n'
        if agents
        else ""
    )
    workflow = next((skill for skill in skills if skill.name == "family-workflow"), None)
    guide = (
        f'<a href="{_esc(_skill_href(plugin, workflow.name))}">{_esc(workflow.name)}</a>'
        if workflow
        else "family-workflow"
    )
    main = (
        '<div class="page narrow family-page">\n'
        f"{_back('/')}\n"
        f"{_family_word('The FAMILY workflow')}\n"
        f'<p class="lede">{FAMILY_LEDE}</p>\n'
        '<p class="family-link"><a href="/family/example/">See one slice end to end</a> →</p>\n'
        '<section class="family-section">\n<h2>Install it</h2>\n'
        f"<p>The family plugin ships the {guide} skill, a skill per profile and a "
        "subagent per stage with no editing tools.</p>\n"
        f'<div class="install">{_code_block(_install_line(plugin, catalogue.marketplace))}</div>\n'
        "</section>\n"
        '<section class="family-section family-flow">\n<h2>The six stages</h2>\n'
        "<p>FAMILY keeps its shape whether one person or a whole team is running it. It "
        "takes one slice of work from a vague request to a measured outcome, and each "
        "stage has one gate, one artifact and one handoff to the next. Open a stage to see "
        "the agent that runs it and where each verdict goes.</p>\n"
        f"{_family_picker(catalogue)}\n"
        f'<ol class="family-stages">\n{stages}\n</ol>\n'
        "</section>\n"
        '<section class="family-section">\n<h2>Run a slice</h2>\n'
        "<p>Tick each gate question once you have answered it for the slice in hand. "
        "This browser remembers the ticks until you reset them.</p>\n"
        f"{_family_checklist()}\n"
        "</section>\n"
        '<section class="family-section">\n<h2>The four profiles</h2>\n'
        "<p>The stages never change; a profile says who runs them, and each slice records "
        "whether it runs light or full, so a shortcut is a decision rather than an "
        "accident.</p>\n"
        f'<ul class="family-profiles">\n{profiles}\n</ul>\n'
        "</section>\n"
        '<section class="family-section">\n<h2>The skills</h2>\n'
        f"{_finder('Find a skill', _plural(len(skills), 'skill'))}"
        '<p class="none" id="none" hidden>Nothing matches that name.</p>\n'
        f'<ul class="skills" id="list">\n{_skill_items(plugin, skills)}\n</ul>\n'
        "</section>\n"
        f"{subagents}"
        "</div>\n"
        f"<script>\n{site_style.FAMILY_SCRIPT}</script>"
    )
    return _page(
        "FAMILY · AI",
        main,
        version,
        current="/family/",
        parent="/",
        description=FAMILY_LEDE,
        path="/family/",
    )


# What the example page walks through: one real slice, the change that gave the family
# page its typed heading, told in the order the stages ran. The verdict words are the ones
# the relay routes on. No product or vendor is named, so the page stays true if a tool
# changes.
FAMILY_EXAMPLE = {
    "F": (
        "framer",
        "FRAMED",
        (
            "The owner asked for the family page to type the word out letter by letter, "
            "with the dots, each stage in its own colour.",
            "Success criterion: the word types in on arrival, and it is still readable with "
            "motion reduced.",
            "Slice: the heading and nothing else on the page. Out of scope: any other page, "
            "and the stage list below it.",
        ),
    ),
    "A": (
        "architect",
        "PROPOSED",
        (
            "Approach: a CSS-only animation, so a visit with scripts off, or with motion "
            "reduced, still shows the whole word. The animation sits behind the motion "
            "preference; the resting state is the finished word.",
            "Colours are tokens, one set per theme, each at 4.5:1 or better against that "
            "theme's background. The console theme stays one colour on purpose.",
            "The decision hardest to reverse: the heading exposes one accessible name, and "
            "its twelve visible characters are hidden from assistive technology.",
        ),
    ),
    "M": (
        "maker",
        "PLAN READY",
        (
            "Step one: one helper that writes the heading from the stage table, so the "
            "letters and their order live in one place. Proof: a page test reads them back.",
            "Step two: a class per stage and the colour tokens. Proof: a test that every "
            "stage resolves to its own colour, and that every theme defines all six.",
            "Step three: tests for the accessible name, the motion gate and the colours. "
            "The build then checked back against the plan: ON PLAN.",
        ),
    ),
    "I": (
        "inspector",
        "FIX, then PASS",
        (
            "The first round held on the criterion but an automated review asked for a "
            "regression test for the accessible name and for the motion gate, since either "
            "could be lost without a visible change.",
            "Both were added, as a page test and as a browser test run with motion reduced "
            "and with motion allowed. The second round passed, and the Inspect owner "
            "answered go.",
        ),
    ),
    "L": (
        "launcher",
        "READY",
        (
            "Path: the development branch, then a stage preview behind a sign-in, then the "
            "main branch, then a tagged release.",
            "Signal: the version file the site serves names the new tag once it is live.",
            "Way back: the previous release, redeployed.",
        ),
    ),
    "Y": (
        "yielder",
        "YIELDED",
        (
            "The criterion held: the word types in on arrival and reads whole with motion reduced.",
            "Lesson: a pull request opened with placeholder text trips the attribution "
            "check, so the description is written before the pull request is marked ready. "
            "That went into the next Frame as a check, not as a reminder.",
        ),
    ),
}


def render_family_example(version: str) -> str:
    sections = []
    for letter, name, _ in FAMILY_STAGES:
        agent, verdict, paragraphs = FAMILY_EXAMPLE[letter]
        body = "\n".join(f"<p>{_esc(text)}</p>" for text in paragraphs)
        sections.append(
            f'<section class="example-stage stage-{letter.lower()}">\n'
            f'<h2><span class="letter" aria-hidden="true">{letter}</span>{_esc(name)}</h2>\n'
            f'<p class="ran">Run by <code>{_esc(agent)}</code>. Verdict: '
            f"<code>{_esc(verdict)}</code>.</p>\n"
            f"{body}\n</section>"
        )
    intro = (
        '<p>This is the slice that gave the <a href="/family/">FAMILY page</a> its typed '
        "heading, told in the order the stages ran. It is small on purpose: every stage "
        "still has its gate, its artifact and its handoff, and none was skipped.</p>"
    )
    main = _narrow(
        _back("/family/")
        + "\n"
        + _title(
            "One slice, end to end", "Six stages, one small change, and what each one left behind."
        )
        + "\n"
        + f'<div class="family-example page-body">\n{intro}\n'
        + "\n".join(sections)
        + "\n</div>"
    )
    return _page(
        "One slice, end to end · AI",
        main,
        version,
        parent="/family/",
        description="Six stages, one small change, and what each one left behind.",
        path="/family/example/",
    )


def _redirects() -> str:
    """The retired plugin page's address, sent permanently to the page that replaced it.

    Cloudflare's static assets read this file at upload and do not serve it. Both spellings
    are listed because a rule matches the path as written.
    """
    return (
        f"/plugins/{FAMILY_PLUGIN}/ /family/ 301\n/plugins/{FAMILY_PLUGIN} /family/ 301\n"
        # The two directories have no index, so a visitor who trims a plugin or skill
        # address would otherwise land on the 404 rather than on the catalogue.
        "/plugins/ / 301\n/plugins / 301\n/skills/ / 301\n/skills / 301\n"
    )


def _headers() -> str:
    """Cache rules, read by Cloudflare's static assets at upload.

    Every name under ``/fonts/`` carries a hash of its bytes, so a changed file is a new
    address and a year-long ``immutable`` response can never go stale. The service worker
    is the opposite: its address never changes, so ``no-cache`` makes the browser ask
    whether it did on every load, and a deploy's new worker is picked up promptly.
    """
    return (
        f"{site_style.FONT_URL_PREFIX}*\n  Cache-Control: public, max-age=31536000, immutable\n"
        f"{site_offline.SW_PATH}\n  Cache-Control: no-cache\n"
    )


SUGGESTED_PAGES = (
    ("family", "The FAMILY workflow"),
    ("family/example", "One FAMILY slice, end to end"),
    ("start", "Start"),
    ("workflows", "Workflows"),
    ("examples", "Examples"),
    ("quality", "Quality"),
    ("pricing", "AI subscription pricing"),
)


def _suggestions(catalogue: Catalogue, pages: dict[str, str]) -> list[list[str]]:
    """Every page the 404 can offer: ``[path, name, what it is]``, from what was built.

    Taken from the pages that were actually written, so a page that exists is
    suggestible and a name that is not a page is not.
    """
    found = [[f"/{key}/", label, "Page"] for key, label in SUGGESTED_PAGES if key in pages]
    for plugin, _ in catalogue.groups:
        # The family plugin's page is /family/, already offered above under its own name.
        if plugin != FAMILY_PLUGIN:
            found.append([_plugin_href(plugin), plugin, "Plugin"])
    for skill in catalogue.skills:
        found.append(
            [_skill_href(skill.plugin, skill.name), skill.name, f"Skill in {skill.plugin}"]
        )
    return found


def render_missing(suggestions: list[list[str]], version: str) -> str:
    """The 404 Cloudflare serves for every address with no page, whatever its depth."""
    main = site_errors.missing_main(_back("/"), suggestions)
    return _page(
        "Not found · AI",
        main,
        version,
        parent="/",
        description="There is nothing at this address. Start from the catalogue instead.",
        style=site_errors.LOST_CSS,
        script=site_errors.LOST_SCRIPT,
    )


def render_offline(version: str) -> str:
    """The page the service worker serves for an address it cannot answer from its cache."""
    return _page(
        "Offline · AI",
        site_offline.offline_main(_back("/")),
        version,
        parent="/",
        description="This page is not saved on this device, and there is no connection.",
        style=site_offline.OFFLINE_CSS,
        script=site_offline.render_offline_script(),
        noindex=True,
    )


def _robots(noindex: bool) -> str:
    if noindex:
        return "User-agent: *\nDisallow: /\n"
    return f"User-agent: *\nAllow: /\n\nSitemap: {SITE_ORIGIN}/sitemap.xml\n"


def _page_path(key: str) -> str:
    """The root-relative address of the page built under ``key`` ("" is the front page)."""
    return "/".join(["", *(quote(part, safe="") for part in key.split("/") if part), ""])


def _sitemap(pages: list[str]) -> str:
    """Every indexable page on the production origin, in the order they were built."""
    urls = "".join(
        f"<url><loc>{_esc(SITE_ORIGIN + _page_path(key))}</loc></url>\n" for key in pages
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    )


def _write_archives(root: Path, skills_dir: Path) -> dict[str, list[str]]:
    skills = package_skills.find_skills(root)
    if not skills:
        raise SystemExit(f"no skills under {root}")
    grouped: dict[str, list[str]] = {}
    for skill in skills:
        archive = package_skills.package(skill, skills_dir, root)
        grouped.setdefault(skill.parent.parent.name, []).append(archive.name)
    return grouped


def _write_portable(root: Path, output: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="catalogue-portable-") as tmp:
        exported = Path(tmp) / "portable"
        code = export_portable.export(root, exported)
        if code != 0:
            raise SystemExit(f"portable export failed ({code})")
        with zipfile.ZipFile(output / "portable-skills.zip", "w", zipfile.ZIP_DEFLATED) as bundle:
            for path in sorted(exported.rglob("*")):
                if path.is_file():
                    bundle.write(path, path.relative_to(exported).as_posix())


def build(
    root: Path,
    output: Path,
    version: str,
    *,
    noindex: bool = False,
    source_ref: str = DEFAULT_SOURCE_REF,
) -> None:
    """Replace ``output`` with the site for ``version``, linking source files at ``source_ref``."""
    global _source_ref
    ref = check_source_ref(source_ref)
    saved = _source_ref, site_markdown.BLOB_URL
    _source_ref, site_markdown.BLOB_URL = ref, f"{SOURCE_URL}/blob/{ref}"
    try:
        _build(root, output, version, noindex=noindex)
    finally:
        _source_ref, site_markdown.BLOB_URL = saved


def _build(root: Path, output: Path, version: str, *, noindex: bool) -> None:
    version = normalise_version(version)
    manifest = _manifest(root)
    reason = unsafe_output(root, output)
    if reason is not None:
        raise SystemExit(f"refusing to write {output}: {reason}")
    # Read and check what the pages need before anything is deleted or written, so a
    # refusal leaves the previous build alone rather than a half-made one.
    skills = _collect_skills(root)
    if not skills:
        raise SystemExit(f"no skills under {root}")
    names = [skill.name for skill in skills]
    if len(names) != len(set(names)):
        raise SystemExit("two skills share a name; their pages and archives would collide")
    icons = {}
    for icon in (FAVICON, TOUCH_ICON):
        try:
            icons[icon] = (SITE_ASSETS / icon).read_bytes()
        except OSError as error:
            raise SystemExit(f"cannot read the site icon {icon}: {error}") from error
    fonts = {}
    for built, source in site_style.FONT_ASSETS.items():
        try:
            fonts[built] = (site_style.FONT_DIR / source).read_bytes()
        except OSError as error:
            raise SystemExit(f"cannot read the site font file {source}: {error}") from error
    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)
    (output / SENTINEL).write_text(SENTINEL_TEXT, encoding="utf-8")
    # Wrangler reads this and does not upload the sentinel. A dotfile with no other
    # purpose should not be part of the site a visitor can fetch.
    (output / ".assetsignore").write_text(f"{SENTINEL}\n", encoding="utf-8")
    skills_dir = output / "skills"
    skills_dir.mkdir()
    grouped = _write_archives(root, skills_dir)
    _write_portable(root, output)
    (output / "marketplace.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (output / "version.txt").write_text(version + "\n", encoding="utf-8")
    (output / "robots.txt").write_text(_robots(noindex), encoding="utf-8")
    (output / "_redirects").write_text(_redirects(), encoding="utf-8")
    (output / "_headers").write_text(_headers(), encoding="utf-8")
    fonts_dir = output / site_style.FONT_URL_PREFIX.strip("/")
    fonts_dir.mkdir()
    for name, data in fonts.items():
        (fonts_dir / name).write_bytes(data)
    for icon, data in icons.items():
        (output / icon).write_bytes(data)
    groups = _ordered_groups(manifest, grouped)
    catalogue = collect(root, manifest, groups, skills)
    pages = {
        "": render_index(catalogue, version),
        "family": render_family(catalogue, version),
        "family/example": render_family_example(version),
        "start": render_start(catalogue, version),
        "workflows": render_workflows(catalogue, version),
        "examples": render_examples(catalogue, version),
        "quality": render_quality(catalogue, version),
        "pricing": render_pricing(version),
    }
    for plugin, _ in groups:
        # The family plugin's page is /family/, so it has none of its own here.
        if plugin != FAMILY_PLUGIN:
            pages[f"plugins/{plugin}"] = render_plugin(plugin, catalogue, version)
    for skill in catalogue.skills:
        pages[f"plugins/{skill.plugin}/{skill.name}"] = render_skill(skill, catalogue, version)
    for directory, content in pages.items():
        target = output / directory
        target.mkdir(parents=True, exist_ok=True)
        (target / "index.html").write_text(content, encoding="utf-8")
    (output / "sitemap.xml").write_text(_sitemap(list(pages)), encoding="utf-8")
    (output / "404.html").write_text(
        render_missing(_suggestions(catalogue, pages), version), encoding="utf-8"
    )
    # offline/index.html, not offline.html: the Worker answers the latter with a redirect, and
    # a redirected response cannot be served for a navigation. See site_offline.
    offline = output / site_offline.OFFLINE_PATH.strip("/")
    offline.mkdir()
    (offline / "index.html").write_text(render_offline(version), encoding="utf-8")
    (output / site_offline.SW_PATH.lstrip("/")).write_text(
        site_offline.render_worker(version), encoding="utf-8"
    )
    errors = output / "errors"
    errors.mkdir()
    for error in site_errors.ERROR_PAGES:
        (errors / f"{error.code}.html").write_text(
            site_errors.render_error(error), encoding="utf-8"
        )
    print(f"built {output} for {version}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="build_catalogue_site", description=__doc__.split("\n", 1)[0]
    )
    parser.add_argument(
        "--version", required=True, help="label written into the page and version.txt"
    )
    parser.add_argument(
        "--out", type=Path, default=None, help="output directory (default: dist/site)"
    )
    parser.add_argument(
        "--noindex", action="store_true", help="tell crawlers not to index this build"
    )
    parser.add_argument(
        "--source-ref",
        default=os.environ.get("GITHUB_SHA") or DEFAULT_SOURCE_REF,
        help="branch, tag or commit the GitHub links name (default: $GITHUB_SHA, else main)",
    )
    parser.add_argument("root", nargs="?", default=".", type=Path, help="repository root")
    args = parser.parse_args(argv)
    root = args.root.resolve()
    output = args.out if args.out is not None else root / "dist" / "site"
    build(root, output, args.version, noindex=args.noindex, source_ref=args.source_ref)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
