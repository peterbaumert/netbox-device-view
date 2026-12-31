# SVG Renderer

The SVG renderer produces a scalable `<svg>` element from a [YAML layout](layout-yaml.md). It is available when a DeviceView has:

- **Render Mode** set to `svg`
- A non-empty **YAML Layout** field

If either condition is not met, the plugin silently falls back to CSS rendering.

---

## Enabling SVG mode

SVG is the default for new device views. For an existing one, set **Render Mode → SVG** on the DeviceView edit page. The field is available at *Plugins → Device Views → [edit]*.

!!! note
    Virtual Chassis devices render as one SVG panel per member (in rack order), each using that member's own device type's DeviceView — see [Virtual Chassis](virtual-chassis.md). SVG mode requires *every* member's device type to have a YAML-layout DeviceView; if any member is missing one, the whole device falls back to CSS.

---

## Move to SVG

CSS mode and CSS layouts are deprecated and will be removed in a future major version. To move a device view to SVG:

1. If it has only a CSS layout, [convert it to YAML](layout-yaml.md#migrating-from-css-to-yaml).
2. Set **Render Mode → SVG** and look at one of its devices.

SVG mode draws only the ports that are in the layout. CSS mode also shows ports without a place in the layout, as extra cells. If a port is missing after the change, add its key to the layout.

---

## Port status colours

The server finds the connection state of each port and writes the status class, the cable colour and the popover into the SVG. The page script only connects the links and the popovers.

![Port status example](assets/port-status-example.svg)

### States

| State | Colour | Condition |
|---|---|---|
| **Full connection** | Green `#198754` | `connected_endpoints` resolves to a far-end device interface |
| **Partial connection** | Yellow `#ffc107` + dot | Cable attached but path does not resolve to a device (e.g. switch → patch panel → open outlet) |
| **Enabled, unconnected** | Grey `#6c757d` | Port is enabled, no cable attached |
| **Disabled** | Red `#dc3545` | Port is administratively disabled |

### Partial connection indicator

A partially connected port has a cable attached (`link_peers` is non-empty) but the cable path does not reach a far-end device (`connected_endpoints` is empty). This is typical of:

- A switch port patched to a patch panel whose far end is not yet connected
- A port with a cable terminated at a wall outlet or keystone jack

The partial state is shown with:

1. A **yellow fill** on the port rect (in status-colour mode)
2. A **small warning dot** (yellow circle with dark stroke) in the top-right corner of the port rect — always visible, even when cable colour mode overrides the fill colour

### Cable colour mode

The **Cable Colors** checkbox on the device view page toggles cable colour mode. When enabled:

- Each port is filled with the hex colour of its attached cable
- Ports with a cable that has no colour set are shown with a grey/black diagonal stripe pattern
- Ports without a cable, or with a cable that you cannot view, keep their status colour
- The partial connection **dot overlay is still rendered** on top, so the partial state remains visible regardless of the cable colour

---

## Optional hardware artwork (web SVG)

Add a `dv-art-*` entry to an element's `css_classes` to opt in to built-in
hardware artwork. For example:

```yaml
version: 1
canvas: {columns: 12, rows: 4, cell_size: 16}
views:
  front:
    elements:
      - kind: blank
        key: cooling
        at: {row: 1, col: 1}
        span: {rows: 3, cols: 4}
        css_classes: [dv-art-fan]
      - kind: interface
        key: eth-0
        at: {row: 1, col: 6}
        span: {rows: 3, cols: 4}
        css_classes: [dv-art-rj45]
```

![An appliance with RJ45, SFP, USB, fan and power socket artwork](assets/hardware-artwork.png)

Available decorative shapes include `panel`, `handle`, `vent`, `vent-strip`,
`fan`, `tray`, `led`, `screw`, `slot`, `lcd`, `text`, `power`,
`audio`, `dc`, `usb-c`, `usb2`, `usb3`, `dp`, `hdmi`, `lock`,
`rj45`, `sfp`, `usb-micro`, `usb-b`, `serial`, `vga`, `ps2`,
`c13` and `c14`. Use the prefix `dv-art-` for each one.
RJ45, SFP, USB, serial, VGA and IEC socket artwork can also decorate an
interactive port. The original port key, clickable area, port state colour
and popover are unchanged. Blank and label artwork has no hotspot and
does not represent live monitoring data. Use existing NetBox components
for every real interactive port.

Artwork consists of fixed SVG primitives; it does not accept arbitrary SVG
markup from YAML. Unknown classes fall back to standard rendering. Existing
layouts, the CSS Grid renderer and the rendered-layout API are unchanged;
the artwork is a web-SVG feature.

## SVG output structure

```xml
<svg class="dv-svg" viewBox="0 0 W H" xmlns="...">
  <defs>
    <!-- diagonal stripe pattern for cables with no colour set -->
    <pattern id="dv-nocolor-pattern" .../>
  </defs>

  <!-- canvas background -->
  <rect class="dv-canvas-bg" .../>

  <!-- port elements, with the state that the server found -->
  <g class="dv-port {stylename} {status class}" data-stylename="{stylename}" tabindex="0" role="link"
     data-connection-state="{state}" data-href="{component URL}" data-bs-title="..." data-bs-content="...">
    <title>{component name}</title>
    <rect class="dv-port-rect" .../>
    <text class="dv-port-label" .../>
  </g>
  ...
</svg>
```

### CSS classes

| Class | Applied to | Meaning |
|---|---|---|
| `dv-svg` | `<svg>` | Outer SVG element |
| `dv-face-front` / `dv-face-rear` | `<svg>` | Patch panel face identifier |
| `dv-canvas-bg` | `<rect>` | Canvas background |
| `dv-port` | `<g>` | Any clickable port element |
| `{stylename}` | `<g>` | Derived port name |
| `dv-port-rect` | `<rect>` | Port fill rectangle |
| `dv-port-label` | `<text>` | Abbreviated port label |
| `dv-spacer` | `<rect>` | Spacer element |
| `dv-blank` | `<rect>` | Blank decorative element |
| `dv-label` | `<text>` | Standalone text label |
| `bg-success` | `<g>` | Full connection (green) |
| `bg-warning` | `<g>` | Partial connection (yellow) |
| `bg-secondary` | `<g>` | Enabled, unconnected (grey) |
| `bg-danger` | `<g>` | Disabled (red) |
| `dv-ambiguous` | `<g>` | Two or more components on this face share the stylename (grey, dashed). See [Shared stylenames](how-it-works.md#shared-stylenames) |
| `nocolor` | `<g>` | Cable with no colour set (stripe pattern) |
| `dv-partial-dot` | `<circle>` | Partial connection dot overlay |

---

## Coordinate formula

```
x = PADDING + (col - 1) × (cell_size + GAP)
y = PADDING + (row - 1) × (cell_size + GAP)
```

| Constant | Value | Description |
|---|---|---|
| `PADDING` | 6 px | Outer margin inside the SVG viewport |
| `GAP` | 2 px | Gap between cells |
| `CORNER_RADIUS` | 3 px | Border radius on port rects |
| `FONT_SIZE` | 7 px | Port label font size |
| `DEFAULT_CELL` | 32 px | Cell size used when `cell_size = 0` (patch panels) |

---

## Patch panels

Patch panels produce **two `<svg>` elements** — one with `data-face="front"` and one with `data-face="rear"`. Both are rendered together in a flex wrapper, the front face first.

Use `cell_size: 0` in the YAML canvas to enable auto sizing for patch panels.

---

## Limitations

- Virtual Chassis SVG rendering requires every member's device type to have an SVG-capable DeviceView (see above) — one missing member falls the whole device back to CSS
- `cell_size: 0` (patch-panel auto sizing) uses `DEFAULT_CELL = 32 px` in SVG mode since CSS `auto` sizing has no SVG equivalent
