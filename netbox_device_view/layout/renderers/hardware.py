"""Opt-in fixed SVG hardware shapes for the browser renderer.

No user-provided SVG, URLs, or styles are injected. Shape labels are escaped.
"""

import html

SHAPES = {
    "power": '<circle cx="50" cy="26" r="18" fill="#20252b" stroke="#a0a9b0" stroke-width="2"/><path d="M50 12V25 M44 17 A11 11 0 1 0 56 17" fill="none" stroke="#e9edf0" stroke-width="2.5" stroke-linecap="round"/>',
    "audio": '<circle cx="50" cy="26" r="10" fill="#14191d" stroke="#b2bac0" stroke-width="2"/><circle cx="50" cy="26" r="3" fill="#050607"/>',
    "dc": '<circle cx="50" cy="25" r="14" fill="#171c21" stroke="#b5bec5" stroke-width="2.5"/><circle cx="50" cy="25" r="3" fill="#cacfd3"/>',
    "usb-c": '<rect x="22" y="18" width="56" height="16" rx="8" fill="#11161a" stroke="#b5bec5" stroke-width="2"/><rect x="29" y="24" width="42" height="3" rx="1" fill="#88939c"/>',
    "usb3": '<rect x="12" y="13" width="76" height="26" rx="2" fill="#11161a" stroke="#c3cbd1" stroke-width="2"/><rect x="19" y="17" width="62" height="10" fill="#377cae"/><path d="M27 27v7 M40 27v7 M60 27v7 M73 27v7" stroke="#c3cbd1" stroke-width="2"/>',
    "usb2": '<rect x="12" y="13" width="76" height="26" rx="2" fill="#11161a" stroke="#c3cbd1" stroke-width="2"/><rect x="19" y="17" width="62" height="9" fill="#92999f"/><path d="M27 27v7 M40 27v7 M60 27v7 M73 27v7" stroke="#c3cbd1" stroke-width="2"/>',
    "dp": '<path d="M9 14 H83 L91 22 V37 H9 Z" fill="#13181c" stroke="#b5bec5" stroke-width="2"/><path d="M20 24 H80" stroke="#89949d" stroke-width="3"/>',
    "hdmi": '<path d="M9 15 H91 L83 36 H17 Z" fill="#13181c" stroke="#b5bec5" stroke-width="2"/><path d="M22 24 H78" stroke="#89949d" stroke-width="3"/>',
    "lock": '<rect x="43" y="11" width="14" height="30" rx="3" fill="#171c21" stroke="#7c8991" stroke-width="1.5"/>',
    "vent": '<rect x="1" y="1" width="98" height="58" rx="4" fill="#1e252b"/>'
    + "".join(
        f'<path d="M{i} 5V55" stroke="#65717a" stroke-width="2"/>'
        for i in range(7, 98, 8)
    ),
    "vent-strip": "".join(
        f'<rect x="{i}" y="8" width="2" height="44" rx="0.4" fill="#1e252b"/>'
        for i in range(1, 99, 4)
    ),
    "sfp": '<rect x="12" y="7" width="76" height="39" rx="2" fill="#151b20" stroke="#b9c3ca" stroke-width="2"/><rect x="20" y="14" width="60" height="25" fill="#080c10"/><path d="M25 14H75 M25 39H75" stroke="#7c8991" stroke-width="2"/>',
    "usb-micro": '<path d="M22 18 H78 L71 32 H29 Z" fill="#161b20" stroke="#bec6ce" stroke-width="2"/><path d="M36 25H64" stroke="#a3aeb6" stroke-width="2"/>',
    "usb-b": '<path d="M30 10 H70 L80 20 V42 H20 V20 Z" fill="#171c21" stroke="#bac5ce" stroke-width="2"/><rect x="34" y="21" width="32" height="12" fill="#99a3ac"/>',
    "serial": '<path d="M13 12H87 L78 40H22Z" fill="#222c36" stroke="#b8c2c9" stroke-width="2"/>'
    + "".join(
        f'<circle cx="{i}" cy="{j}" r="2" fill="#b9c3cb"/>'
        for i in range(29, 73, 10)
        for j in (20, 31)
    ),
    "vga": '<path d="M13 12H87 L78 40H22Z" fill="#365e91" stroke="#b8c2c9" stroke-width="2"/>'
    + "".join(
        f'<circle cx="{i}" cy="{j}" r="1.7" fill="#d5d9dc"/>'
        for i in range(29, 73, 10)
        for j in (18, 26, 34)
    ),
    "ps2": '<circle cx="50" cy="26" r="17" fill="#6c597e" stroke="#c2c9cf" stroke-width="2"/>'
    + "".join(
        f'<circle cx="{i}" cy="{j}" r="2" fill="#171c22"/>'
        for i in (42, 50, 58)
        for j in (20, 31)
    ),
    "c14": '<path d="M12 12H88V47H12Z" fill="#171c20" stroke="#b3bcc5" stroke-width="2"/><rect x="45" y="17" width="10" height="12" fill="#bbbfc4"/><rect x="28" y="29" width="8" height="12" fill="#bbbfc4"/><rect x="64" y="29" width="8" height="12" fill="#bbbfc4"/>',
    "c13": '<path d="M14 11H86V38L76 46H24L14 38Z" fill="#11161a" stroke="#b0bac2" stroke-width="2"/><rect x="46" y="17" width="8" height="13" fill="#7f8a93"/><rect x="28" y="30" width="7" height="10" fill="#7f8a93"/><rect x="65" y="30" width="7" height="10" fill="#7f8a93"/>',
    "lcd": '<rect x="10" y="4" width="80" height="51" rx="5" fill="#242c34" stroke="#a0adb6" stroke-width="2"/><rect x="19" y="11" width="62" height="27" rx="2" fill="#9db5bd"/><path d="M27 29H38V18H55V29H71" fill="none" stroke="#364e58" stroke-width="2"/>'
    + "".join(f'<circle cx="{i}" cy="46" r="3" fill="#737f88"/>' for i in (35, 50, 65)),
    "fan": '<circle cx="50" cy="30" r="27" fill="#141a20" stroke="#87949e" stroke-width="1.5"/>'
    + "".join(
        f'<path d="M50 30 Q31 15 50 5 Q76 12 55 31Z" transform="rotate({i} 50 30)" fill="#525d66"/>'
        for i in range(0, 360, 60)
    )
    + "".join(
        f'<circle cx="50" cy="30" r="{r}" fill="none" stroke="#7b8791" stroke-width="1"/>'
        for r in (12, 19, 25)
    )
    + '<circle cx="50" cy="30" r="6" fill="#a2aab2"/>',
    "tray": '<rect x="1" y="3" width="98" height="54" rx="3" fill="#515c66" stroke="#818f99" stroke-width="1"/>'
    + "".join(
        f'<rect x="{i}" y="12" width="4" height="13" rx=".5" fill="#1c242c"/><rect x="{i}" y="35" width="4" height="13" rx=".5" fill="#1c242c"/>'
        for i in range(7, 94, 8)
    )
    + '<rect x="32" y="21" width="36" height="18" rx="2" fill="#303b45"/>',
    "handle": '<rect x="8" y="3" width="84" height="54" rx="6" fill="#303941" stroke="#838f98" stroke-width="2"/><rect x="30" y="10" width="40" height="40" rx="4" fill="#161f27"/>',
    "panel": '<rect x="1" y="1" width="98" height="58" rx="2" fill="#58636c" stroke="#798690" stroke-width="1"/>',
    "led": '<circle cx="50" cy="30" r="11" fill="#81929b" stroke="#46535e" stroke-width="2"/>',
    "screw": '<circle cx="50" cy="30" r="14" fill="#a4adb5" stroke="#666f78" stroke-width="2"/><path d="M42 30H58 M50 22V38" stroke="#525c65" stroke-width="3"/>',
    "text": "",
    "slot": '<rect x="7" y="10" width="86" height="32" rx="3" fill="#232b32" stroke="#89949d" stroke-width="2"/>',
    "rj45": '<path d="M18 5 H82 V36 H64 V43 H36 V36 H18 Z" fill="#151b20" stroke="#c3cbd1" stroke-width="1.5"/>'
    + "".join(
        f'<path d="M{i} 23V35" stroke="#b0a994" stroke-width="2"/>'
        for i in range(31, 73, 6)
    ),
}


# These shapes have a dark surface behind their caption. Other captions are
# on the device canvas, rather than on the small socket or indicator itself.
_DARK_CAPTION_SHAPES = {"vent", "fan", "tray", "handle", "panel", "lcd"}


def render_shape(
    name,
    x,
    y,
    w,
    h,
    label="",
    pad="  ",
    *,
    canvas_label_colour="#333",
    port_label_colour=None,
):
    """Opt-in decoration; no hotspot or model object is invented."""
    if port_label_colour is not None:
        caption_colour = port_label_colour
        caption_class = ' class="dv-port-label"'
    else:
        caption_colour = (
            "#f1f3f5" if name in _DARK_CAPTION_SHAPES else canvas_label_colour
        )
        caption_class = ""
    if name == "text":
        return [
            f'{pad}<text{caption_class} x="{x+w/2}" y="{y+h/2}" text-anchor="middle" dominant-baseline="central" font-size="{min(12,max(6,h*.70))}" fill="{caption_colour}" pointer-events="none">{html.escape(str(label))}</text>'
        ]
    body = SHAPES.get(name)
    if body is None:
        return []
    # Native nested SVG scales its fixed primitives to the element bounds.
    caption = ""
    if label and name != "tray":
        # Make room for a dark canvas caption below the ventilation bars.
        if name == "vent-strip":
            body = f'<g transform="scale(1 .8)">{body}</g>'
        caption = f'<text{caption_class} x="50" y="55" text-anchor="middle" font-size="10" fill="{caption_colour}">{html.escape(str(label))}</text>'
    aspect = (
        "none"
        if name in ("vent", "vent-strip", "tray", "panel", "handle")
        else "xMidYMid meet"
    )
    box = "20 0 60 60" if name == "fan" else "0 0 100 60"
    output = [
        f'{pad}<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{box}" preserveAspectRatio="{aspect}" pointer-events="none">{body}{caption}</svg>'
    ]
    if name == "tray" and label:
        output.append(
            f'{pad}<text{caption_class} x="{x+w/2}" y="{y+h/2}" text-anchor="middle" dominant-baseline="central" font-size="10" fill="{caption_colour}" pointer-events="none">{html.escape(str(label))}</text>'
        )
    return output
