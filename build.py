#!/usr/bin/env python3
"""Fill src/theme.json and src/scheme.xml with each accent from palette.json, and write the JetBrains themes.

`python3 build.py package` also packs them into knurl.jar, with the updatePlugins.xml that lets IDEs update it.
"""
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).parent
REPOSITORY = "https://github.com/knurl-theme/jetbrains"

# The least WCAG contrast code must keep on the editor, the caret row and the selection.
LEAST = {"editor": 4.5, "caret row": 4.5, "selection": 4}


def blend(hex_color, page):
    """The color seen when a hex, possibly with transparency, lies over the page."""
    channels = [int(hex_color[i : i + 2], 16) / 255 for i in range(1, len(hex_color), 2)]
    alpha = channels.pop() if len(channels) == 4 else 1
    return [c * alpha + p * (1 - alpha) for c, p in zip(channels, page)]


def contrast(a, b):
    def luminance(rgb):
        r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    low, high = sorted((luminance(a), luminance(b)))
    return (high + 0.05) / (low + 0.05)


def mix(color, page, share):
    """Color laid over the page at share percent, as an opaque hex."""
    rgb = blend(color, blend(page, [0, 0, 0]))
    page = blend(page, [0, 0, 0])
    return "#" + "".join(f"{round((c * share + p * (100 - share)) / 100 * 255):02x}" for c, p in zip(rgb, page))


def variants():
    """Every accent in light and dark: its name, accent, mode and colors."""
    palette = json.loads((ROOT / "palette.json").read_text())
    roles = json.loads((ROOT / "src/roles.json").read_text())
    for accent, modes in palette["accent"].items():
        for mode, shades in modes.items():
            colors = {f"gray-{step}": color["hex"] for step, color in palette["gray"].items()}
            colors |= {name: color["hex"] for name, color in shades.items()}
            colors |= {name: color[mode]["hex"] for name, color in palette["signal"].items()}
            colors["highlight"] = palette["highlight"][mode]["hex"]
            # A role names another color, or is a hex of its own.
            islands = roles[mode]["islands"]
            colors |= {role: colors.get(value, value) for role, value in roles[mode].items() if role != "islands"}
            yield f"Knurl {accent.title()} {mode.title()}", accent, mode, colors, {k: colors[v] for k, v in islands.items()}


def fill(template, colors, bare=False):
    """Put a color in each {role}, or {role/share} for the role laid over the editor at that share."""

    def color(match):
        role, share = match[1], match[2]
        value = mix(colors[role], colors["editor"], int(share)) if share else colors[role]
        return value[1:] if bare else value

    return re.sub(r"\{([a-z0-9-]+)(?:/(\d+))?\}", color, template)


def flatten(xml):
    """Spell out every baseAttributes link. IDEs fill linked keys from their bundled language schemes, which would
    bring back the stock colors."""
    values = dict(re.findall(r'    <option name="([^"]+)">\n(      <value>.*?</value>|      <value/>)\n    </option>', xml, re.S))

    def spell(match):
        name, base = match[1], match[2]
        while base not in values:
            base = re.search(rf'<option name="{re.escape(base)}" baseAttributes="([^"]+)"/>', xml)[1]
        return f'    <option name="{name}">\n{values[base]}\n    </option>'

    return re.sub(r'    <option name="([^"]+)" baseAttributes="([^"]+)"/>', spell, xml)


def check(name, colors):
    page = colors["editor"]
    backgrounds = {"editor": page, "caret row": mix(colors["active"], page, 40), "selection": colors["selection"]}
    for role in "text keyword string number type type-soft member member-soft function function-soft meta meta-soft faint".split():
        for background, least in LEAST.items():
            ratio = contrast(blend(colors[role], [0, 0, 0]), blend(backgrounds[background], [0, 0, 0]))
            if ratio < least:
                raise SystemExit(f"{name}: {role} is only {ratio:.2f}:1 on the {background}, below {least}")


ui = (ROOT / "src/theme.json").read_text()
scheme = (ROOT / "src/scheme.xml").read_text()
(ROOT / "themes").mkdir(exist_ok=True)
files = []
for name, accent, mode, colors, islands in variants():
    check(name, colors)
    file = f"knurl-{accent}-{mode}"
    theme = json.loads(fill(ui, colors))
    header = {
        "name": name,
        "dark": mode == "dark",
        "author": "Knurl",
        "parentTheme": f"Islands {mode.title()}",
        "editorScheme": f"/themes/{file}.xml",
    }
    theme = header | theme | {"colors": islands | theme["colors"]}
    (ROOT / "themes" / f"{file}.theme.json").write_text(json.dumps(theme, indent="\t") + "\n")
    parent = "Darcula" if mode == "dark" else "Default"
    (ROOT / "themes" / f"{file}.xml").write_text(flatten(fill(scheme.replace("{name}", name).replace("{parent}", parent), colors, bare=True)))
    files.append(file)
    print(name)

if sys.argv[1:] == ["package"]:
    version = json.loads((ROOT / "plugin.json").read_text())["version"]
    providers = "\n".join(f'    <themeProvider id="knurl.{file}" path="/themes/{file}.theme.json"/>' for file in files)
    plugin = (ROOT / "src/plugin.xml").read_text().replace("{version}", version).replace("{themes}", providers)
    with zipfile.ZipFile(ROOT / "knurl.jar", "w", zipfile.ZIP_DEFLATED) as jar:
        jar.writestr("META-INF/plugin.xml", plugin)
        for icon in "pluginIcon.svg", "pluginIcon_dark.svg":
            jar.write(ROOT / "src" / icon, f"META-INF/{icon}")
        for path in sorted((ROOT / "themes").iterdir()):
            jar.write(path, f"themes/{path.name}")
    since = re.search(r'since-build="(\d+)"', plugin)[1]
    (ROOT / "updatePlugins.xml").write_text(
        f'<plugins>\n  <plugin id="io.github.knurl-theme.jetbrains" url="{REPOSITORY}/releases/download/{version}/knurl.jar" version="{version}">\n'
        f'    <idea-version since-build="{since}"/>\n  </plugin>\n</plugins>\n'
    )
    print(f"knurl.jar {version}")
