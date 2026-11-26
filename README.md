# Moonlight Italic for JetBrains IDEs

A self-contained theme plugin: Zed's **Moonlight Italic** in the editor and across the IDE's
Islands UI, ported one to one from the Zed theme.

![Moonlight Italic in RubyMine](docs/preview.png)

## How the UI is themed

`Moonlight.theme.json` sets `"parentTheme": "Islands Dark"` and inherits all of its UI. It
replaces only the named colors that Islands Dark resolves its keys from, so each override
recolors every key that refers to it, including keys that future IDE versions add. Requires
the Islands UI, which shipped in 2025.3.

- **Surfaces.** The `gray-*` ramp starts at the editor background `#212337` and steps
  through Zed's active line `#2F334D`, hover `#373C5C` and line number `#444A73`, then mixes
  toward the text color.
- **Window frame.** The toolbar, tool window stripes and status bar use `#1E2030`, Zed's
  title bar, status bar and panel color.
- **Accents.** Each Islands ramp keeps JetBrains' lightness and saturation per step and
  takes only its hue from Moonlight: blue → `#82AAFF`, red → `#FF757F`,
  yellow → `#FFC777`, green → `#C3E88D`, teal → `#86E1FC`.
- **Literal colors.** About 30 keys in Islands Dark use hard-coded hex values instead of
  names: debugger values, Git log markers, scrollbars, file colors, sliders. These are
  set directly in `ui`.

The scheme pins no font. `EDITOR_FONT_NAME`, `EDITOR_FONT_SIZE`, `LINE_SPACING` and
`FONT_SCALE` are absent by design, so the global editor font settings win.

## Palette

Every color is taken from Zed's `moonlight-italic.json`.

| Role | Hex |
|------|-----|
| Background | `#212337` |
| Panels, window frame | `#1E2030` |
| Popups | `#1B1E2B` |
| Borders | `#191A2A` |
| Current line | `#2F334D` |
| Hover, search match | `#373C5C` |
| Line numbers, usage highlight | `#444A73` |
| Selection | `#4D526E` |
| Caret | `#828BB8` |
| Foreground | `#C8D3F5` |
| Muted text | `#758096` |
| Comment | `#7A88CF` |
| Keyword, operator | `#AF9FFF` |
| Purple | `#C099FF` |
| Pink | `#FCA7EA` |
| Red | `#FF757F` |
| Orange | `#FF966C` |
| Yellow | `#FFC777` |
| Green | `#C3E88D` |
| Mint | `#7AF8CA` |
| Blue | `#82AAFF` |
| Sky | `#78DBFF` |
| Cyan | `#86E1FC` |
| Punctuation | `#89DDFF` |
| Property | `#A9B8E8` |

## Token mapping

Taken from Zed's syntax table and the captures in Zed's Ruby `highlights.scm`:

| Token | Color |
|-------|-------|
| Keywords, `private`/`protected`/`public` | keyword italic |
| Comments | comment italic |
| Operators, `=>` | keyword |
| Strings, `%w` words, heredocs | mint |
| Symbols, hash keys, regexps | green |
| Escapes, `@ivars`, `@@cvars` | purple |
| Numbers, constants | orange |
| Classes, modules, brackets | yellow |
| Method calls and definitions | blue |
| `require`, `include`, builtin calls | sky |
| Parameters | pink |
| Local and global variables | foreground |
| `.` `,` `::` `#{}` | punctuation |
| HTML/XML tags / attributes | red / yellow italic |

RubyMine cannot split everything Zed's tree-sitter queries do. `nil`, `true`, `false` and
`self` are keywords to RubyMine, so they render keyword italic instead of Zed's orange,
yellow and purple. `SCREAMING_CASE` constants share the class name yellow instead of
Zed's orange.

VCS uses green for added lines, yellow for modified and red for deleted, matching Zed's
`created`, `modified` and `deleted`. The terminal ANSI set is Zed's, bright half included.

## Install

```
./build.sh
```

Then in the IDE: **Settings → Plugins → ⚙ → Install Plugin from Disk…**, pick
`dist/moonlight-1.0.0.zip`, restart, and select **Moonlight Italic** under
**Settings → Appearance & Behavior → Appearance → Theme**.

No marketplace account, no network access, no build tooling beyond `jar` and `zip`.

## Layout

```
src/META-INF/plugin.xml      plugin manifest, registers the theme provider
src/META-INF/pluginIcon.svg  plugin icon
src/Moonlight.theme.json     UI theme, parentTheme="Islands Dark", generated
src/Moonlight.xml            editor color scheme, parent_scheme="Darcula", generated
tools/generate.py            writes both generated files from the palette
tools/preview.py             renders docs/preview.png from the scheme
build.sh                     packages src/ into dist/*.zip
```

## Generation

`tools/generate.py` writes the whole scheme from the palette, and overwrites
`src/Moonlight.xml` and `src/Moonlight.theme.json` on every run:

```
python3 tools/generate.py src
```

It sets 87 global colors and 247 attribute keys: the semantic `DEFAULT_*` set, editor
chrome, inspections, the debugger, inlay hints, breadcrumbs, the console and block
terminal, diffs, and HTML, XML, CSS, JSON, YAML, Markdown and Ruby. RubyMine's bundled
`RubyDarcula.xml` hard-codes most Ruby keys, so every one of them is set explicitly rather
than left to the `DEFAULT_*` fallback.

## Preview

`docs/preview.png` is rendered from the scheme itself, not captured from an IDE.
`tools/preview.py` tokenizes a sample Ruby file into the keys RubyMine's highlighter emits,
resolves each one through the same fallback chain the IDE uses, and screenshots the result
with headless Chrome in Monaco:

```
python3 tools/preview.py src/Moonlight.xml docs/preview.png
```

## Credit

Palette by [atomiks](https://github.com/atomiks/moonlight-vscode-theme), Zed port by
[Rick van Assen](https://github.com/Rick-VA/Moonlight), both under the MIT license. Ported to
JetBrains IDEs by [Dmitry Vorotilin](https://github.com/route).
