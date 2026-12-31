"""
SVG renderer.

Converts a NormalizedLayout (from either the YAML parser or the legacy adapter)
into a self-contained SVG document that can be embedded directly in a Django
template or served as a standalone file.

Rendering path
--------------
  NormalizedLayout
      └─ LayoutView  (front / rear)
              └─ PlacedElement[]    →   <g class="dv-port …"> <rect> <text> </g>
              └─ variants           →   <g class="dv-variant-<Name>"> …

Coordinate system
-----------------
Each grid cell is ``canvas.cell_size`` pixels square (default 20 px).  A
``PADDING`` margin is added around the grid.  The full SVG viewport is:

    width  = columns * cell_size + 2 * PADDING
    height = rows    * cell_size + (rows - 1) * GAP + 2 * PADDING

``GAP`` (2 px) matches the ``grid-gap`` used by the CSS Grid renderer so the
two renderings look visually equivalent.

Element classes
---------------
Port/interface elements receive the following CSS classes so that existing
JavaScript and NetBox Bootstrap themes can target them identically to the
CSS Grid elements:

    <g class="dv-port {stylename}" data-stylename="{stylename}" …>

Variant elements are additionally wrapped in a ``<g class="dv-variant-{Name}">``
container that is hidden by default; a module class on the outer SVG unhides it
(mirrors the CSS ``.deviceview.module{Name}`` selector pattern).

Interactivity
-------------
- ``<title>`` on each port group provides native SVG hover tooltip.
- ``data-bs-toggle="tooltip"`` and ``data-bs-html="true"`` are added so
  Bootstrap tooltips activate on SVG elements the same way they do on ``<a>``
  tags in the CSS layout.
- Port groups have ``tabindex="0"`` for keyboard navigation.
- Status/cable-color classes are added in the template layer (not here) via
  JavaScript after the SVG is embedded; the SVG renderer only emits the
  structural skeleton.

Face/variant rendering
----------------------
Single-face devices produce a single ``<svg>`` element with a ``data-face``
attribute.  Dual-face devices (patch panels) produce two sibling ``<svg>``
elements, one per face, each with ``data-face="front"`` or ``data-face="rear"``.

Variants are rendered as hidden ``<g class="dv-variant-{Name}">`` blocks inside
the base view SVG.  When the NetBox template detects a matching installed module
it adds ``class="dv-active-variant-{Name}"`` to the outer ``<svg>`` which a
small CSS rule uses to show/hide variant layers.

Label elements
--------------
LABEL elements produce a ``<text>`` element only (no rect), centred in their
cell.  Useful for chassis labels (e.g. "Console", "Mgmt").

Spacer / blank elements
-----------------------
These produce a ``<rect class="dv-spacer">`` or ``<rect class="dv-blank">``
with no label and no interactivity.
"""

from __future__ import annotations

import html
from collections.abc import Collection, Mapping
from dataclasses import dataclass, field

from ..model import (
    CanvasConfig,
    ElementKind,
    Face,
    LayoutView,
    NormalizedLayout,
    PlacedElement,
)
from .hardware import render_shape

# ── Layout constants ───────────────────────────────────────────────────────────

PADDING = 6  # px around the grid inside the SVG viewport
GAP = 2  # px between cells (matches CSS grid-gap)
DEFAULT_CELL = 32  # px — used when canvas.cell_size is 0 (patch-panel auto)
CORNER_RADIUS = 3  # px — border-radius for port rects
FONT_SIZE = 7  # px — port label font size
LABEL_FONT_SIZE = 9  # px — standalone label element font size

# Colour palette for structural elements (ports get status colours in templates)
COLOUR_BACKGROUND = "#d9d9d9"  # default canvas background
COLOUR_PORT_DEFAULT = "#6c757d"  # fallback port fill (Bootstrap secondary)
COLOUR_BORDER = "#cccccc"  # port stroke
COLOUR_LABEL_TEXT = "#ffffff"  # text inside port rects
COLOUR_STANDALONE_TEXT = "#333"  # text for label elements


# ── Public API ─────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class PortCell:
    """The state markup of one port group: classes, attributes, fill and title."""

    classes: tuple[str, ...] = ()
    attributes: Mapping[str, str] = field(default_factory=dict)
    fill: str | None = None
    title: str | None = None
    # A small dot in the top right corner, for a partially connected port.
    dot: bool = False


def render(
    layout: NormalizedLayout,
    variant_name: str | None = None,
    cells: Mapping[str | None, Mapping[str, PortCell]] | None = None,
    module_models: Collection[str] = (),
) -> str:
    """
    Render a NormalizedLayout to one or more SVG strings.

    Returns a single string containing either one or two ``<svg>`` elements
    depending on whether the device has separate front/rear faces.

    Parameters
    ----------
    layout:
        The normalized layout produced by the YAML parser or legacy adapter.
    variant_name:
        If given, render this variant overlay on top of the base elements
        (exactly as the CSS renderer does for module overlays).
        Pass ``None`` to render the base layout only.
    cells:
        ``{"front" | "rear": {key: PortCell}}``; each view takes the cells of
        its ``drawn_face()``.
    module_models:
        The models of the installed modules. Without a ``variant_name``, each
        view renders its own variant for them, so a front and a rear module
        can both be active.

    Returns
    -------
    str
        Raw SVG markup ready for embedding in a Django template with
        ``{% autoescape off %} {{ svg }} {% endautoescape %}``.
    """
    cells = cells or {}
    return "\n".join(
        _render_view(
            view,
            data_face=face,
            variant_name=variant_name or view.installed_variant(module_models),
            cells=cells.get(drawn_face(face, view)),
        )
        for face, view in face_views(layout)
    )


def face_views(layout: NormalizedLayout) -> list[tuple[str | None, LayoutView]]:
    """Return (face, view) for each rendered view; ``face`` is None for a layout without separate faces."""
    if layout.has_separate_faces():
        faces = (("front", layout.front), ("rear", layout.rear))
        return [(face, view) for face, view in faces if view]
    view = layout.front or layout.rear
    return [(None, view)] if view else []


def drawn_face(face: str | None, view: LayoutView) -> str:
    """Return the face that a view of ``face_views()`` draws: "front", or "rear" for a rear view."""
    if face:
        return face
    return "rear" if view.face == Face.REAR else "front"


def render_api_view(
    view: LayoutView,
    fills: dict[str, str] | None = None,
    variant_name: str | None = None,
) -> tuple[str, list[dict]]:
    """
    Render a single LayoutView to a flutter_svg-safe SVG string, alongside
    hotspot geometry for every port-like element.

    Used by the rendered-layout API endpoint (netbox_device_view.api.
    rendered_layout), not the web UI. Unlike ``_render_view``:

    - Every port's fill colour is baked in as an explicit ``fill``
      attribute from ``fills`` (falling back to COLOUR_PORT_DEFAULT when a
      key is absent), since API clients (e.g. the netbox-companion mobile
      app's flutter_svg renderer) cannot resolve CSS class selectors the
      way a browser can.
    - No ``<text>`` is emitted. flutter_svg's ``dominant-baseline``/``dy``
      support is unreliable for real vertical centring (see
      netbox-companion's rack_elevation_svg.dart, which works around the
      same limitation for NetBox's own rack elevation SVGs). Labels are
      returned as hotspot geometry instead so the API client can render
      them as native text overlays.
    - No interactivity attributes (title/tabindex/role/data-bs-*) — those
      are a browser/Bootstrap concern with no API client equivalent.

    Returns ``(svg_markup, hotspots)`` where each hotspot is
    ``{"key": stylename, "x": int, "y": int, "width": int, "height": int}``
    for every element where ``PlacedElement.is_port`` is True. The real
    components that the plugin collects are interfaces, front and rear
    ports, console ports and console-server ports (see utils.prepare_svg).
    Spacer/blank/label elements are skipped entirely — no fill, no hotspot. The caller merges
    these with real NetBox component data (name, object type/id,
    connection state, cable color, peers, ...) keyed by the same
    stylename.
    """
    fills = fills or {}
    canvas = view.canvas
    width, height = svg_dims(canvas)
    bg = canvas.background or COLOUR_BACKGROUND

    lines: list[str] = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg"'
            f' width="{width}" height="{height}"'
            f' viewBox="0 0 {width} {height}" role="img">'
        ),
        "  <defs>",
        (
            '    <pattern id="dv-nocolor-pattern" patternUnits="userSpaceOnUse"'
            ' width="10" height="10" patternTransform="rotate(-45)">'
        ),
        '      <rect width="5" height="10" fill="grey"/>',
        '      <rect x="5" width="5" height="10" fill="black"/>',
        "    </pattern>",
        "  </defs>",
        (
            f'  <rect x="0" y="0" width="{width}" height="{height}"'
            f' rx="5" ry="5" fill="{html.escape(bg)}" stroke="#999" stroke-width="1"/>'
        ),
    ]

    hotspots: list[dict] = []
    elements = view.elements_for_variant(variant_name)
    for el in sorted(elements, key=lambda e: (e.row, e.col)):
        if not el.is_port:
            continue  # spacer / blank / label — structural or decorative only

        x, y = cell_xy(el.row, el.col, canvas)
        w, h = element_dims(el, canvas)
        fill = html.escape(fills.get(el.key, COLOUR_PORT_DEFAULT), quote=True)

        lines.append(
            f'  <rect x="{x}" y="{y}" width="{w}" height="{h}"'
            f' rx="{CORNER_RADIUS}" ry="{CORNER_RADIUS}"'
            f' fill="{fill}" stroke="{COLOUR_BORDER}" stroke-width="1"/>'
        )
        hotspots.append({"key": el.key, "x": x, "y": y, "width": w, "height": h})

    lines.append("</svg>")
    return "\n".join(lines), hotspots


def render_view_svg(
    layout: NormalizedLayout,
    face: str = "front",
    variant_name: str | None = None,
) -> str:
    """
    Render only one face of a layout to SVG.

    Convenience wrapper used by the template layer when it wants to render
    front and rear separately (e.g. to place them in different tab panes).

    Parameters
    ----------
    layout:
        The normalized layout.
    face:
        ``"front"`` or ``"rear"``.
    variant_name:
        Optional module variant to activate.
    """
    view = layout.views.get(face)
    if view is None:
        view = layout.front if face == "front" else layout.rear
    if view is None:
        return ""
    return _render_view(view, data_face=face, variant_name=variant_name)


# ── Coordinate helpers ─────────────────────────────────────────────────────────


def cell_size(canvas: CanvasConfig) -> int:
    """Return effective cell size, replacing the patch-panel sentinel (0) with DEFAULT_CELL."""
    return canvas.cell_size if canvas.cell_size > 0 else DEFAULT_CELL


def svg_dims(canvas: CanvasConfig) -> tuple[int, int]:
    """Return (total_width, total_height) for the SVG viewport."""
    cs = cell_size(canvas)
    w = canvas.columns * cs + max(0, canvas.columns - 1) * GAP + 2 * PADDING
    h = canvas.rows * cs + max(0, canvas.rows - 1) * GAP + 2 * PADDING
    return w, h


def cell_xy(row: int, col: int, canvas: CanvasConfig) -> tuple[int, int]:
    """Convert 1-based (row, col) grid coords to SVG pixel coords (top-left of cell)."""
    cs = cell_size(canvas)
    x = PADDING + (col - 1) * (cs + GAP)
    y = PADDING + (row - 1) * (cs + GAP)
    return x, y


def element_dims(el: PlacedElement, canvas: CanvasConfig) -> tuple[int, int]:
    """Return (width, height) in pixels for an element, including its span."""
    cs = cell_size(canvas)
    w = el.col_span * cs + max(0, el.col_span - 1) * GAP
    h = el.row_span * cs + max(0, el.row_span - 1) * GAP
    return w, h


# ── Private rendering helpers ──────────────────────────────────────────────────


def _render_view(
    view: LayoutView,
    data_face: str | None,
    variant_name: str | None,
    cells: Mapping[str, PortCell] | None = None,
) -> str:
    """Render a single LayoutView to an ``<svg>`` element string."""
    canvas = view.canvas
    width, height = svg_dims(canvas)
    bg = canvas.background or COLOUR_BACKGROUND

    face_attr = f' data-face="{data_face}"' if data_face else ""
    # CSS classes on the outer SVG mirror the `.deviceview.area.dFront` etc. pattern.
    face_class = f" dv-face-{data_face}" if data_face else ""

    lines: list[str] = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg"'
            f' class="dv-svg{face_class}"'
            f' width="{width}" height="{height}"'
            f' viewBox="0 0 {width} {height}"'
            f"{face_attr}"
            f' role="img" aria-label="Device layout{" — " + data_face if data_face else ""}">'
        ),
        "  <defs>",
        '    <pattern id="dv-nocolor-pattern" patternUnits="userSpaceOnUse" width="10" height="10" patternTransform="rotate(-45)">',
        '      <rect width="5" height="10" fill="grey"/>',
        '      <rect x="5" width="5" height="10" fill="black"/>',
        "    </pattern>",
        "  </defs>",
    ]

    # Background rect
    lines.append(
        f'  <rect class="dv-canvas-bg" x="0" y="0" width="{width}" height="{height}"'
        f' rx="5" ry="5" fill="{html.escape(bg)}" stroke="#999" stroke-width="1"/>'
    )

    # Render the correct element set for the requested variant (or base if None).
    # elements_for_variant merges base + variant overrides — no hidden layers needed.
    elements = view.elements_for_variant(variant_name)
    lines.extend(_render_elements(elements, canvas, cells or {}))

    lines.append("</svg>")
    return "\n".join(lines)


def _render_elements(
    elements: list[PlacedElement],
    canvas: CanvasConfig,
    cells: Mapping[str, PortCell],
    indent: int = 2,
) -> list[str]:
    """Render a list of PlacedElement objects to SVG lines."""
    pad = " " * indent
    lines: list[str] = []
    for el in sorted(elements, key=lambda e: (e.row, e.col)):
        lines.extend(_render_element(el, canvas, cells.get(el.key, PortCell()), pad))
    return lines


def _render_element(
    el: PlacedElement, canvas: CanvasConfig, cell: PortCell, pad: str = "  "
) -> list[str]:
    """Render a single PlacedElement to SVG lines."""
    x, y = cell_xy(el.row, el.col, canvas)
    w, h = element_dims(el, canvas)
    cs = cell_size(canvas)

    art = next((c[7:] for c in el.css_classes if c.startswith("dv-art-")), None)
    if art and el.kind in (ElementKind.LABEL, ElementKind.BLANK):
        decorated = render_shape(
            art,
            x,
            y,
            w,
            h,
            el.label or "",
            pad,
            canvas_label_colour=COLOUR_STANDALONE_TEXT,
        )
        if decorated:
            return decorated

    if el.kind == ElementKind.LABEL:
        return _render_label_element(el, x, y, w, h, pad)
    if el.kind == ElementKind.SPACER:
        return _render_spacer_element(el, x, y, w, h, pad)
    if el.kind == ElementKind.BLANK:
        return _render_blank_element(el, x, y, w, h, pad)

    # Port / interface / console-port / power-port / module-slot
    return _render_port_element(el, x, y, w, h, cs, pad, cell)


def _render_port_element(
    el: PlacedElement,
    x: int,
    y: int,
    w: int,
    h: int,
    cs: int,
    pad: str,
    cell: PortCell,
) -> list[str]:
    """
    Render a port/interface element.

    The ``<g>`` element carries the stylename as a class and in
    ``data-stylename``. ``cell`` adds the state classes, attributes, fill and
    title of the component that the key binds to.
    """
    key = el.key
    label = el.label or _abbreviate(key)
    safe_label = html.escape(label)

    attributes = {
        "class": " ".join(("dv-port", key, *el.css_classes, *cell.classes)),
        "data-stylename": key,
        "tabindex": "0",
        "role": "button",
        "aria-label": key,
        **cell.attributes,
    }
    g_attributes = "".join(
        f' {name}="{html.escape(value, quote=True)}"'
        for name, value in attributes.items()
    )
    fill = html.escape(cell.fill or COLOUR_PORT_DEFAULT, quote=True)

    cx = x + w // 2
    cy = y + h // 2

    lines = [
        f"{pad}<g{g_attributes}>",
        f"{pad}  <title>{html.escape(cell.title or key)}</title>",
        (
            f'{pad}  <rect class="dv-port-rect" x="{x}" y="{y}" width="{w}" height="{h}"'
            f' rx="{CORNER_RADIUS}" ry="{CORNER_RADIUS}"'
            f' fill="{fill}" stroke="{COLOUR_BORDER}" stroke-width="1"/>'
        ),
    ]
    # Only show text if the cell is wide or tall enough to fit it
    art = next((c[7:] for c in el.css_classes if c.startswith("dv-art-")), None)
    if (
        art
        in (
            "rj45",
            "sfp",
            "usb-micro",
            "usb-b",
            "usb2",
            "usb3",
            "serial",
            "vga",
            "c13",
            "c14",
        )
        and w >= 10
        and h >= 8
    ):
        # Keep the original status outline and interactive group. The extra SVG
        # is pointer-transparent and never contributes a hotspot.
        if w < 50 or h < 30:
            lines.extend(
                render_shape(
                    art, x + 1, y + 1, max(1, w - 2), max(1, h - 9), "", pad + "  "
                )
            )
            lines.append(
                f'{pad}  <text class="dv-port-label" x="{cx}" y="{y+h-4}" '
                f'text-anchor="middle" dominant-baseline="central" font-size="{FONT_SIZE}" '
                f'fill="{COLOUR_LABEL_TEXT}" pointer-events="none">{safe_label}</text>'
            )
        else:
            lines.extend(
                render_shape(
                    art,
                    x + 2,
                    y + 2,
                    max(1, w - 4),
                    max(1, h - 4),
                    label,
                    pad + "  ",
                    port_label_colour=COLOUR_LABEL_TEXT,
                )
            )
    elif w >= 10 and h >= 8:
        lines.append(
            f'{pad}  <text class="dv-port-label" x="{cx}" y="{cy}"'
            f' text-anchor="middle" dominant-baseline="central"'
            f' font-size="{FONT_SIZE}" fill="{COLOUR_LABEL_TEXT}"'
            f' pointer-events="none">{safe_label}</text>'
        )

    if cell.dot:
        lines.append(
            f'{pad}  <circle class="dv-partial-dot" cx="{x + w - 3}" cy="{y + 3}" r="2.5"/>'
        )

    lines.append(f"{pad}</g>")
    return lines


def _render_spacer_element(
    el: PlacedElement,
    x: int,
    y: int,
    w: int,
    h: int,
    pad: str,
) -> list[str]:
    # Spacers are invisible column separators — no SVG output needed.
    # The coordinate space is already reserved by the grid calculation,
    # so port groups naturally have a visible gap between them.
    return []


def _render_blank_element(
    el: PlacedElement,
    x: int,
    y: int,
    w: int,
    h: int,
    pad: str,
) -> list[str]:
    # Blanks are transparent in SVG — empty panel sections show through
    # to the canvas background without a separate rect element.
    return []


def _render_label_element(
    el: PlacedElement,
    x: int,
    y: int,
    w: int,
    h: int,
    pad: str,
) -> list[str]:
    text = html.escape(el.label or el.key)
    cx = x + w // 2
    cy = y + h // 2
    return [
        (
            f'{pad}<text class="dv-label" x="{cx}" y="{cy}"'
            f' text-anchor="middle" dominant-baseline="central"'
            f' font-size="{LABEL_FONT_SIZE}" fill="{COLOUR_STANDALONE_TEXT}">{text}</text>'
        ),
    ]


# ── Text abbreviation helper ───────────────────────────────────────────────────


def _abbreviate(key: str) -> str:
    """
    Produce a short display label from a port key.

    Examples:
        "gigabitethernet0-1"  →  "1"
        "tengigabitethernet1-3" → "3"
        "port-12"             → "12"
        "console-1"           → "co1"
    """
    # Strip common long prefixes, keep trailing number
    import re

    # Try to extract trailing integer(s)
    m = re.search(r"(\d+)(?:[^a-zA-Z\d]*(\d+))?$", key)
    if m:
        if m.group(2):
            return m.group(2)
        return m.group(1)
    # Fallback: keep last 3 characters
    return key[-3:] if len(key) > 3 else key
