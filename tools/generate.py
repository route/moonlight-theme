#!/usr/bin/env python3
"""Generate the Moonlight Italic editor color scheme from the Zed theme.

Every color is taken from Zed's moonlight-italic.json, and token colors follow
the captures Zed's highlight queries emit. The whole scheme is written over
src/Moonlight.xml, along with src/Moonlight.theme.json, which recolors the
Islands Dark UI. Anything not listed falls through to the Darcula editor
scheme and the Islands Dark theme.
"""
import colorsys
import json
import re
import sys
from pathlib import Path

BG, SURFACE, RAISED, INPUT, DEEP = "212337", "2f334d", "373c5c", "444a73", "1e2030"
BORDER, ELEVATED = "191a2a", "1b1e2b"
FG, MUTED, DISABLED, HINT = "c8d3f5", "758096", "464b5d", "5c667a"
COMMENT, SELECTION, CURSOR = "7a88cf", "4d526e", "828bb8"
KEYWORD, PURPLE, PINK, RED = "af9fff", "c099ff", "fca7ea", "ff757f"
ORANGE, YELLOW, GREEN, MINT = "ff966c", "ffc777", "c3e88d", "7af8ca"
BLUE, JSON_KEY, SKY, CYAN, PUNCTUATION = "82aaff", "7cafff", "78dbff", "86e1fc", "89ddff"
PROPERTY = "a9b8e8"

NORMAL, BOLD, ITALIC, BOLD_ITALIC = "0", "1", "2", "3"
BOXED, UNDERSCORE, WAVE, STRIKEOUT, BOLD_UNDERSCORE = "0", "1", "2", "3", "4"


def mix(color, amount, base=BG):
    """Blend `color` over `base`; how VS Code's alpha colors render on the editor."""
    a = [int(color[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(base[i:i + 2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(y + (x - y) * amount):02x}" for x, y in zip(a, b))


def attrs(fg=None, bg=None, font=None, effect_color=None, effect=None, stripe=None):
    out = {}
    if fg is not None:
        out["FOREGROUND"] = fg
    if bg is not None:
        out["BACKGROUND"] = bg
    if font is not None:
        out["FONT_TYPE"] = font
    if stripe is not None:
        out["ERROR_STRIPE_COLOR"] = stripe
    if effect_color is not None:
        out["EFFECT_COLOR"] = effect_color
    if effect is not None:
        out["EFFECT_TYPE"] = effect
    return out


GUIDE = mix(FG, 0.12)

ADDED, MODIFIED, DELETED = GREEN, YELLOW, RED

COLORS = {
    "CARET_COLOR": CURSOR,
    "CARET_ROW_COLOR": SURFACE,
    "SELECTION_BACKGROUND": SELECTION,
    "SELECTION_BACKGROUND_INACTIVE": RAISED,
    "SELECTION_FOREGROUND": "",
    "CONSOLE_BACKGROUND_KEY": BG,
    "GUTTER_BACKGROUND": BG,
    "LINE_NUMBERS_COLOR": INPUT,
    "LINE_NUMBER_ON_CARET_ROW_COLOR": FG,
    "ANNOTATIONS_COLOR": COMMENT,
    "ANNOTATIONS_LAST_COMMIT_COLOR": FG,
    "INDENT_GUIDE": GUIDE,
    "SELECTED_INDENT_GUIDE": INPUT,
    "VISUAL_INDENT_GUIDE": GUIDE,
    "STRING_CONTENT_INDENT_GUIDE": GUIDE,
    "RIGHT_MARGIN_COLOR": BORDER,
    "WHITESPACES": DISABLED,
    "TEARLINE_COLOR": BORDER,
    "SELECTED_TEARLINE_COLOR": COMMENT,
    "METHOD_SEPARATORS_COLOR": BORDER,
    "SOFT_WRAP_SIGN_COLOR": COMMENT,
    "FOLDED_TEXT_BORDER_COLOR": INPUT,
    "RECENT_LOCATIONS_SELECTION": SURFACE,
    "GRID_STRIPE_COLOR": SURFACE,
    "LOOKUP_COLOR": ELEVATED,
    "DOCUMENTATION_COLOR": ELEVATED,
    "NOTIFICATION_BACKGROUND": ELEVATED,
    "INFORMATION_HINT": ELEVATED,
    "QUESTION_HINT": ELEVATED,
    "ERROR_HINT": mix(RED, 0.3),
    "DOC_COMMENT_GUIDE": GUIDE,
    "DOC_COMMENT_LINK": BLUE,
    "MODIFIED_TAB_ICON": YELLOW,
    "SCROLLBAR_THUMB_COLOR": RAISED,

    "ADDED_LINES_COLOR": ADDED,
    "MODIFIED_LINES_COLOR": MODIFIED,
    "DELETED_LINES_COLOR": DELETED,
    "WHITESPACES_MODIFIED_LINES_COLOR": mix(YELLOW, 0.5),
    "IGNORED_ADDED_LINES_BORDER_COLOR": ADDED,
    "IGNORED_MODIFIED_LINES_BORDER_COLOR": MODIFIED,
    "IGNORED_DELETED_LINES_BORDER_COLOR": DELETED,
    "DIFF_SEPARATOR_WAVE": COMMENT,

    "INLINE_REFACTORING_SETTINGS_DEFAULT": SURFACE,
    "INLINE_REFACTORING_SETTINGS_HOVERED": INPUT,
    "INLINE_REFACTORING_SETTINGS_FOCUSED": INPUT,

    "FILESTATUS_ADDED": GREEN,
    "FILESTATUS_COPIED": GREEN,
    "FILESTATUS_MODIFIED": YELLOW,
    "FILESTATUS_DELETED": RED,
    "FILESTATUS_RENAMED": GREEN,
    "FILESTATUS_MERGED": PURPLE,
    "FILESTATUS_SWITCHED": PURPLE,
    "FILESTATUS_UNKNOWN": RED,
    "FILESTATUS_OBSOLETE": YELLOW,
    "FILESTATUS_SUPPRESSED": MUTED,
    "FILESTATUS_HIJACKED": YELLOW,
    "FILESTATUS_NOT_CHANGED": FG,
    "FILESTATUS_NOT_CHANGED_IMMEDIATE": FG,
    "FILESTATUS_NOT_CHANGED_RECURSIVE": FG,
    "FILESTATUS_IDEA_FILESTATUS_IGNORED": DISABLED,
    "FILESTATUS_IDEA_FILESTATUS_DELETED_FROM_FILE_SYSTEM": MUTED,
    "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_CONFLICTS": PURPLE,
    "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_BOTH_CONFLICTS": PURPLE,
    "FILESTATUS_IDEA_FILESTATUS_MERGED_WITH_PROPERTY_CONFLICTS": PURPLE,

    "BLOCK_TERMINAL_BLOCK_BACKGROUND_START": DEEP,
    "BLOCK_TERMINAL_BLOCK_BACKGROUND_END": DEEP,
    "BLOCK_TERMINAL_HOVERED_BLOCK_BACKGROUND_START": SURFACE,
    "BLOCK_TERMINAL_HOVERED_BLOCK_BACKGROUND_END": SURFACE,
    "BLOCK_TERMINAL_SELECTED_BLOCK_BACKGROUND": SURFACE,
    "BLOCK_TERMINAL_SELECTED_BLOCK_STROKE_COLOR": INPUT,
    "BLOCK_TERMINAL_INACTIVE_SELECTED_BLOCK_BACKGROUND": SURFACE,
    "BLOCK_TERMINAL_INACTIVE_SELECTED_BLOCK_STROKE_COLOR": RAISED,
    "BLOCK_TERMINAL_ERROR_BLOCK_STROKE_COLOR": RED,
    "BLOCK_TERMINAL_PROMPT_SEPARATOR_COLOR": RAISED,
    "BLOCK_TERMINAL_GENERATE_COMMAND_CARET_COLOR": CURSOR,
    "BLOCK_TERMINAL_GENERATE_COMMAND_PLACEHOLDER_FOREGROUND": COMMENT,
}

for level, color in enumerate((RED, YELLOW, BLUE, PURPLE, GREEN, CYAN)):
    COLORS[f"HTML_TAG_TREE_LEVEL{level}"] = color

for index, weight in enumerate((0.55, 0.45, 0.35, 0.25, 0.15), start=1):
    COLORS[f"VCS_ANNOTATIONS_COLOR_{index}"] = mix(BLUE, weight)


ATTRIBUTES = {}

ATTRIBUTES.update({
    "TEXT": attrs(fg=FG, bg=BG),

    "DEFAULT_KEYWORD": attrs(fg=KEYWORD, font=ITALIC),
    "DEFAULT_STRING": attrs(fg=MINT),
    "DEFAULT_NUMBER": attrs(fg=ORANGE),
    "DEFAULT_LINE_COMMENT": attrs(fg=COMMENT, font=ITALIC),
    "DEFAULT_BLOCK_COMMENT": attrs(fg=COMMENT, font=ITALIC),
    "DEFAULT_DOC_COMMENT": attrs(fg=COMMENT, font=ITALIC),
    "DEFAULT_DOC_COMMENT_TAG": attrs(fg=COMMENT, font=BOLD_ITALIC),
    "DEFAULT_DOC_COMMENT_TAG_VALUE": attrs(fg=COMMENT, font=ITALIC),
    "DEFAULT_DOC_MARKUP": attrs(fg=GREEN),
    "DEFAULT_CONSTANT": attrs(fg=ORANGE),
    "DEFAULT_PREDEFINED_SYMBOL": attrs(fg=YELLOW),
    "DEFAULT_IDENTIFIER": attrs(fg=FG),
    "DEFAULT_LOCAL_VARIABLE": attrs(fg=FG),
    "DEFAULT_PARAMETER": attrs(fg=PINK),
    "DEFAULT_GLOBAL_VARIABLE": attrs(fg=FG),
    "DEFAULT_INSTANCE_FIELD": attrs(fg=PROPERTY),
    "DEFAULT_STATIC_FIELD": attrs(fg=PROPERTY),
    "DEFAULT_FUNCTION_CALL": attrs(fg=BLUE),
    "DEFAULT_INSTANCE_METHOD": attrs(fg=BLUE),
    "DEFAULT_STATIC_METHOD": attrs(fg=BLUE),
    "DEFAULT_FUNCTION_DECLARATION": attrs(fg=BLUE),
    "DEFAULT_CLASS_NAME": attrs(fg=YELLOW),
    "DEFAULT_CLASS_REFERENCE": attrs(fg=YELLOW),
    "DEFAULT_INTERFACE_NAME": attrs(fg=YELLOW),
    "DEFAULT_LABEL": attrs(fg=FG),
    "DEFAULT_METADATA": attrs(fg=YELLOW, font=ITALIC),
    "DEFAULT_ATTRIBUTE": attrs(fg=YELLOW, font=ITALIC),
    "DEFAULT_TAG": attrs(fg=RED),
    "DEFAULT_ENTITY": attrs(fg=GREEN),
    "DEFAULT_OPERATION_SIGN": attrs(fg=KEYWORD),
    "DEFAULT_BRACES": attrs(fg=YELLOW),
    "DEFAULT_BRACKETS": attrs(fg=YELLOW),
    "DEFAULT_PARENTHS": attrs(fg=YELLOW),
    "DEFAULT_DOT": attrs(fg=PUNCTUATION),
    "DEFAULT_COMMA": attrs(fg=PUNCTUATION),
    "DEFAULT_SEMICOLON": attrs(fg=PUNCTUATION),
    "DEFAULT_VALID_STRING_ESCAPE": attrs(fg=PURPLE),
    "DEFAULT_INVALID_STRING_ESCAPE": attrs(fg=RED, effect_color=RED, effect=WAVE),
    "DEFAULT_REASSIGNED_LOCAL_VARIABLE": attrs(effect_color=COMMENT, effect=UNDERSCORE),
    "DEFAULT_REASSIGNED_PARAMETER": attrs(effect_color=COMMENT, effect=UNDERSCORE),
    "DEFAULT_HIGHLIGHTED_REFERENCE": attrs(effect_color=BLUE, effect=UNDERSCORE),
    "DEFAULT_TEMPLATE_LANGUAGE_COLOR": attrs(bg=mix(FG, 0.04)),
    "INJECTED_LANGUAGE_FRAGMENT": attrs(bg=mix(FG, 0.04)),
})

ATTRIBUTES.update({
    "SEARCH_RESULT_ATTRIBUTES": attrs(bg=RAISED, stripe=YELLOW),
    "WRITE_SEARCH_RESULT_ATTRIBUTES": attrs(bg=mix(RED, 0.3), stripe=RED),
    "TEXT_SEARCH_RESULT_ATTRIBUTES": attrs(bg=mix(YELLOW, 0.35), stripe=YELLOW),
    "IDENTIFIER_UNDER_CARET_ATTRIBUTES": attrs(bg=INPUT, stripe=COMMENT),
    "WRITE_IDENTIFIER_UNDER_CARET_ATTRIBUTES": attrs(bg=INPUT, stripe=RED),
    "MATCHED_BRACE_ATTRIBUTES": attrs(bg=INPUT, font=BOLD),
    "UNMATCHED_BRACE_ATTRIBUTES": attrs(bg=mix(RED, 0.3)),
    "FOLDED_TEXT_ATTRIBUTES": attrs(fg=COMMENT, bg=RAISED),
    "HYPERLINK_ATTRIBUTES": attrs(fg=BLUE, effect_color=BLUE, effect=UNDERSCORE),
    "FOLLOWED_HYPERLINK_ATTRIBUTES": attrs(fg=PURPLE, effect_color=PURPLE, effect=UNDERSCORE),
    "INACTIVE_HYPERLINK_ATTRIBUTES": attrs(fg=MUTED, effect_color=MUTED, effect=UNDERSCORE),
    "CTRL_CLICKABLE": attrs(fg=BLUE, effect_color=BLUE, effect=UNDERSCORE),
    "TODO_DEFAULT_ATTRIBUTES": attrs(fg=CYAN, font=BOLD_ITALIC, stripe=CYAN),
    "BOOKMARKS_ATTRIBUTES": attrs(bg=SURFACE, stripe=BLUE),
    "LIVE_TEMPLATE_ATTRIBUTES": attrs(effect_color=BLUE, effect=BOXED),
    "LIVE_TEMPLATE_INACTIVE_SEGMENT": attrs(fg=MUTED),
    "TEMPLATE_VARIABLE_ATTRIBUTES": attrs(fg=PURPLE, font=BOLD),
    "BLINKING_HIGHLIGHTS_ATTRIBUTES": attrs(bg=mix(YELLOW, 0.35)),
    "REGEXP_MATCHED_GROUPS": attrs(bg=SURFACE),
    "INFORMATION_ATTRIBUTES": attrs(bg=SURFACE),
    "DOCUMENTATION_CODE": attrs(fg=FG, bg=RAISED),
    "DOC_CODE_INLINE": attrs(fg=FG, bg=RAISED),
    "DOC_CODE_BLOCK": attrs(fg=FG, bg=RAISED),
})

ATTRIBUTES.update({
    "ERRORS_ATTRIBUTES": attrs(effect_color=RED, effect=WAVE, stripe=RED),
    "WRONG_REFERENCES_ATTRIBUTES": attrs(fg=RED, stripe=RED),
    "RUNTIME_ERROR": attrs(effect_color=RED, effect=WAVE, stripe=RED),
    "WARNING_ATTRIBUTES": attrs(effect_color=YELLOW, effect=WAVE, stripe=YELLOW),
    "GENERIC_SERVER_ERROR_OR_WARNING": attrs(effect_color=YELLOW, effect=WAVE, stripe=YELLOW),
    "WEAK_WARNING_ATTRIBUTES": attrs(effect_color=HINT, effect=WAVE),
    "INFO_ATTRIBUTES": attrs(effect_color=CYAN, effect=UNDERSCORE),
    "TYPO": attrs(effect_color=HINT, effect=WAVE),
    "NOT_USED_ELEMENT_ATTRIBUTES": attrs(fg=HINT),
    "DEPRECATED_ATTRIBUTES": attrs(effect_color=FG, effect=STRIKEOUT),
    "MARKED_FOR_REMOVAL_ATTRIBUTES": attrs(effect_color=RED, effect=STRIKEOUT),
    "DELETED_TEXT_ATTRIBUTES": attrs(fg=MUTED, effect_color=MUTED, effect=STRIKEOUT),
})

ATTRIBUTES.update({
    "BREAKPOINT_ATTRIBUTES": attrs(bg=mix(RED, 0.25), stripe=RED),
    "EXECUTIONPOINT_ATTRIBUTES": attrs(bg=mix(BLUE, 0.35), stripe=BLUE),
    "NOT_TOP_FRAME_ATTRIBUTES": attrs(bg=SURFACE),
    "DEBUGGER_INLINED_VALUES": attrs(fg=HINT, font=ITALIC),
    "DEBUGGER_INLINED_VALUES_MODIFIED": attrs(fg=YELLOW, font=ITALIC),
    "DEBUGGER_INLINED_VALUES_EXECUTION_LINE": attrs(fg=CYAN, font=ITALIC),
    "DEBUGGER_SMART_STEP_INTO_TARGET": attrs(bg=INPUT),
    "DEBUGGER_SMART_STEP_INTO_SELECTION": attrs(bg=SELECTION),
    "EVALUATED_EXPRESSION_ATTRIBUTES": attrs(bg=SURFACE),
    "EVALUATED_EXPRESSION_EXECUTION_LINE_ATTRIBUTES": attrs(bg=INPUT),
    "INLINE_STACK_FRAMES": attrs(fg=HINT, font=ITALIC),
})

ATTRIBUTES.update({
    "INLAY_DEFAULT": attrs(fg=HINT, bg=SURFACE),
    "INLAY_TEXT_WITHOUT_BACKGROUND": attrs(fg=HINT),
    "INLINE_PARAMETER_HINT": attrs(fg=HINT, bg=SURFACE),
    "INLINE_PARAMETER_HINT_CURRENT": attrs(fg=FG, bg=INPUT),
    "INLINE_PARAMETER_HINT_HIGHLIGHTED": attrs(fg=FG, bg=INPUT),
    "INLAY_BUTTON_DEFAULT": attrs(fg=HINT, bg=SURFACE),
    "INLAY_BUTTON_HOVERED": attrs(fg=FG, bg=RAISED),
    "INLAY_BUTTON_FOCUSED": attrs(fg=FG, bg=RAISED),
    "INLAY_BUTTON_HINT": attrs(fg=HINT),
    "CODE_VISION_DEFAULT": attrs(fg=HINT),
    "CODE_VISION_HOVERED": attrs(fg=BLUE, effect_color=BLUE, effect=UNDERSCORE),
    "CODE_LENS_BORDER_COLOR": attrs(fg=RAISED),
    "INLINE_SUGGESTION": attrs(fg=HINT, font=ITALIC),
    "BREADCRUMBS_DEFAULT": attrs(fg=MUTED),
    "BREADCRUMBS_HOVERED": attrs(fg=FG, bg=RAISED),
    "BREADCRUMBS_CURRENT": attrs(fg=FG, bg=RAISED),
    "BREADCRUMBS_INACTIVE": attrs(fg=MUTED),
})

ANSI = {
    "BLACK": INPUT, "RED": RED, "GREEN": GREEN, "YELLOW": YELLOW,
    "BLUE": BLUE, "MAGENTA": PURPLE, "CYAN": CYAN, "WHITE": MUTED,
}
ANSI_BRIGHT = dict(ANSI, WHITE=FG)

for name in ANSI:
    ATTRIBUTES[f"CONSOLE_{name}_OUTPUT"] = attrs(fg=ANSI[name])
    ATTRIBUTES[f"CONSOLE_{name}_BRIGHT_OUTPUT"] = attrs(fg=ANSI_BRIGHT[name])
    ATTRIBUTES[f"BLOCK_TERMINAL_{name}"] = attrs(fg=ANSI[name], bg=ANSI[name], font=NORMAL)
    ATTRIBUTES[f"BLOCK_TERMINAL_{name}_BRIGHT"] = attrs(
        fg=ANSI_BRIGHT[name], bg=ANSI_BRIGHT[name], font=NORMAL
    )

ATTRIBUTES.update({
    "CONSOLE_NORMAL_OUTPUT": attrs(fg=FG),
    "CONSOLE_ERROR_OUTPUT": attrs(fg=RED),
    "CONSOLE_USER_INPUT": attrs(fg=GREEN, font=ITALIC),
    "CONSOLE_SYSTEM_OUTPUT": attrs(fg=MUTED),
    "CONSOLE_DARKGRAY_OUTPUT": attrs(fg=INPUT),
    "CONSOLE_GRAY_OUTPUT": attrs(fg=MUTED),
    "CONSOLE_RANGE_TO_EXECUTE": attrs(effect_color=BLUE, effect=BOXED),
    "BLOCK_TERMINAL_COMMAND": attrs(fg=FG, font=BOLD),
    "BLOCK_TERMINAL_SEARCH_ENTRY": attrs(bg=RAISED),
    "BLOCK_TERMINAL_CURRENT_SEARCH_ENTRY": attrs(bg=mix(YELLOW, 0.35)),
    "BLOCK_TERMINAL_GENERATE_COMMAND_PROMPT_TEXT": attrs(fg=HINT, font=ITALIC),
    "TERMINAL_COMMAND_TO_RUN_USING_IDE": attrs(fg=BLUE, effect_color=BLUE, effect=UNDERSCORE),
    "TERMINAL_CLASS_NAME_LOG_REFERENCE": attrs(fg=BLUE, effect_color=BLUE, effect=UNDERSCORE),
    "LOG_ERROR_OUTPUT": attrs(fg=RED),
    "LOG_WARNING_OUTPUT": attrs(fg=YELLOW),
    "LOG_INFO_OUTPUT": attrs(fg=FG),
    "LOG_DEBUG_OUTPUT": attrs(fg=MUTED),
    "LOG_VERBOSE_OUTPUT": attrs(fg=MUTED),
    "LOG_EXPIRED_ENTRY": attrs(fg=DISABLED, font=ITALIC),
})

ATTRIBUTES.update({
    "DIFF_INSERTED": attrs(bg=mix(GREEN, 0.18), stripe=ADDED),
    "DIFF_MODIFIED": attrs(bg=mix(YELLOW, 0.16), stripe=MODIFIED),
    "DIFF_DELETED": attrs(bg=mix(RED, 0.18), stripe=DELETED),
    "DIFF_CONFLICT": attrs(bg=mix(PURPLE, 0.2), stripe=PURPLE),
    "DIFF_ABSENT": attrs(bg=SURFACE),
    "DIFF_UNKNOWN": attrs(bg=SURFACE),
    "DIFF_DELETED_FROM_FS": attrs(fg=MUTED, effect_color=MUTED, effect=STRIKEOUT),
    "FILESTATUS_ERRORS": attrs(fg=RED),
})

for i, color in enumerate((BLUE, YELLOW, PINK, GREEN, PURPLE)):
    ATTRIBUTES[f"RAINBOW_COLOR{i}"] = attrs(fg=color)

ATTRIBUTES.update({
    "HTML_TAG": attrs(fg=PUNCTUATION),
    "HTML_TAG_NAME": attrs(fg=RED),
    "HTML_ATTRIBUTE_NAME": attrs(fg=YELLOW, font=ITALIC),
    "HTML_ATTRIBUTE_VALUE": attrs(fg=MINT),
    "HTML_ENTITY_REFERENCE": attrs(fg=GREEN),
    "XML_TAG": attrs(fg=PUNCTUATION),
    "XML_TAG_NAME": attrs(fg=RED),
    "XML_ATTRIBUTE_NAME": attrs(fg=YELLOW, font=ITALIC),
    "XML_ATTRIBUTE_VALUE": attrs(fg=MINT),
    "XML_ENTITY_REFERENCE": attrs(fg=GREEN),
    "CSS.CLASS_NAME": attrs(fg=YELLOW),
    "CSS.IDSELECTOR": attrs(fg=BLUE),
    "CSS.TAG_NAME": attrs(fg=RED),
    "CSS.PROPERTY_NAME": attrs(fg=PROPERTY),
    "JSON.PROPERTY_KEY": attrs(fg=JSON_KEY),
    "JSON.KEYWORD": attrs(fg=ORANGE),
    "YAML_SCALAR_KEY": attrs(fg=PROPERTY),
    "PROPERTIES.KEY": attrs(fg=PROPERTY),
    "INI_SECTION": attrs(fg=ORANGE),
    "MARKDOWN_BOLD": attrs(fg=RED, font=BOLD),
    "MARKDOWN_ITALIC": attrs(fg=RED, font=ITALIC),
    "MARKDOWN_BOLD_ITALIC": attrs(fg=RED, font=BOLD_ITALIC),
    "MARKDOWN_LINK_TEXT": attrs(fg=GREEN),
    "MARKDOWN_LINK_DESTINATION": attrs(fg=GREEN),
    "MARKDOWN_CODE_SPAN": attrs(fg=GREEN),
    "MARKDOWN_LIST_ITEM": attrs(fg=PUNCTUATION),
})

for level in range(1, 7):
    ATTRIBUTES[f"MARKDOWN_HEADER_LEVEL_{level}"] = attrs(fg=ORANGE, font=BOLD)

# RubyDarcula.xml hard-codes most Ruby keys, and the scheme's parent is
# Darcula, so every key it sets is overridden here even where the value would
# match the DEFAULT_* fallback. Colors follow the captures in Zed's Ruby
# highlights.scm.
ATTRIBUTES.update({
    "RUBY_KEYWORD": attrs(fg=KEYWORD, font=ITALIC),
    "RUBY_PRIVATE_CALL": attrs(fg=KEYWORD, font=ITALIC),
    "RUBY_PROTECTED_CALL": attrs(fg=KEYWORD, font=ITALIC),
    "RUBY_PUBLIC_CALL": attrs(fg=KEYWORD, font=ITALIC),
    "RUBY_COMMENT": attrs(fg=COMMENT, font=ITALIC),
    "RUBY_STRING": attrs(fg=MINT),
    "RUBY_INTERPOLATED_STRING": attrs(fg=MINT),
    "RUBY_WORDS": attrs(fg=MINT),
    "RUBY_HEREDOC_ID": attrs(fg=MINT),
    "RUBY_HEREDOC_CONTENT": attrs(fg=MINT),
    "RUBY_EXPR_IN_STRING": attrs(fg=PUNCTUATION),
    "RUBY_ESCAPE_SEQUENCE": attrs(fg=PURPLE),
    "RUBY_INVALID_ESCAPE_SEQUENCE": attrs(fg=RED, effect_color=RED, effect=WAVE),
    "RUBY_SYMBOL": attrs(fg=GREEN),
    "RUBY_HASH_KEY": attrs(fg=GREEN),
    "RUBY_REGEXP": attrs(fg=GREEN),
    "RUBY_NUMBER": attrs(fg=ORANGE),
    "RUBY_CONSTANT": attrs(fg=YELLOW),
    "RUBY_CONSTANT_DECLARATION": attrs(fg=YELLOW),
    "RUBY_CONSTANT_DEF_ID": attrs(fg=YELLOW),
    "RUBY_METHOD_NAME": attrs(fg=BLUE),
    "RUBY_IDENTIFIER": attrs(fg=BLUE),
    "RUBY_PARAMDEF_CALL": attrs(fg=BLUE),
    "RUBY_SPECIFIC_CALL": attrs(fg=SKY),
    "RUBY_IMPORT_CALL": attrs(fg=SKY),
    "RUBY_REQUIRE_CALL": attrs(fg=SKY),
    "RUBY_REQUIRE_ARG_CALL": attrs(font=NORMAL),
    "RUBY_LOCAL_VAR_ID": attrs(fg=FG),
    "RUBY_PARAMETER_ID": attrs(fg=PINK),
    "RUBY_GVAR": attrs(fg=FG),
    "RUBY_NTH_REF": attrs(fg=FG),
    "RUBY_IVAR": attrs(fg=PURPLE),
    "RUBY_CVAR": attrs(fg=PURPLE),
    "RUBY_OPERATION_SIGN": attrs(fg=KEYWORD),
    "RUBY_HASH_ASSOC": attrs(fg=KEYWORD),
    "RUBY_BRACES": attrs(fg=YELLOW),
    "RUBY_BRACKETS": attrs(fg=YELLOW),
    "RUBY_PARENTHESES": attrs(fg=YELLOW),
    "RUBY_DOT": attrs(fg=PUNCTUATION),
    "RUBY_COLON": attrs(fg=PUNCTUATION),
    "RUBY_COMMA": attrs(fg=PUNCTUATION),
    "RUBY_SEMICOLON": attrs(fg=PUNCTUATION),
    "RUBY_LINE_CONTINUATION": attrs(fg=FG),
    "RUBY_BAD_CHARACTER": attrs(fg=RED, effect_color=RED, effect=WAVE),
})


ISLANDS_RAMPS = {
    "blue": ("131a28", "182337", "1b283f", "233558", "2a4371", "2e4d89", "2f5eb9", "3871e1",
             "538af9", "71a1fe", "92b7ff", "a7c5ff", "bdd3ff", "d0dffe", "e3ebfe", "f7f8ff"),
    "red": ("291416", "371b1c", "3f1e21", "56272b", "6d3136", "80383e", "a4414a", "c54e58",
            "e4656e", "f57e84", "ff9b9f", "ffb0b2", "ffc4c5", "ffd6d6", "ffe5e5", "fff6f5"),
    "yellow": ("201810", "2c2115", "322517", "44321d", "583e21", "694820", "875817", "a56906",
               "c28013", "d59637", "e4ad5f", "ecbc7b", "f4cd9a", "fadbb3", "fde7c9", "fff6e9"),
    "green": ("111c15", "16261c", "192c20", "203b2a", "274b34", "29583c", "2a6e47", "338555",
              "4e9d6c", "6db083", "8ec39d", "a3cfae", "bbdbc2", "cde5d1", "e2efe2", "f5faf3"),
    "teal": ("111c1b", "152624", "182b2a", "1e3a38", "244a46", "285653", "2a6c67", "31827b",
             "4b9b93", "6aaea6", "8cc1ba", "a2cdc7", "b9d9d4", "cde4e0", "e1eeec", "f5f9f8"),
}

RAMP_HUES = {"blue": BLUE, "red": RED, "yellow": YELLOW, "green": GREEN, "teal": CYAN}

FRAME = DEEP

PROJECT_GRADIENTS = {
    "g1-amber": YELLOW, "g2-rust": ORANGE, "g3-olive": GREEN,
    "g4-sky": CYAN, "g5-cobalt": BLUE, "g6-plum": PURPLE,
    "g7-violet": KEYWORD, "g8-ocean": MINT, "g9-grass": GREEN,
}


def hex_or_reference(value):
    return f"#{value}" if re.fullmatch(r"[0-9a-f]{6}([0-9a-f]{2})?", value) else value


def rgb(color):
    return [int(color[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def with_hue(color, source):
    """Keep the lightness and saturation of `color`, take the hue of `source`."""
    _, lightness, saturation = colorsys.rgb_to_hls(*rgb(color))
    hue, _, _ = colorsys.rgb_to_hls(*rgb(source))
    return "".join(f"{round(c * 255):02x}" for c in colorsys.hls_to_rgb(hue, lightness, saturation))


def ui_colors():
    grays = [BG, mix(SURFACE, 0.5), SURFACE, RAISED, INPUT]
    grays += [mix(FG, t, base=INPUT) for t in (0.1, 0.2, 0.3, 0.42, 0.54, 0.66, 0.78, 0.86, 0.93, 1.0)]
    named = {f"gray-{(i + 1) * 10}": color for i, color in enumerate(grays)}

    for family, ramp in ISLANDS_RAMPS.items():
        for i, color in enumerate(ramp):
            named[f"{family}-{(i + 1) * 10}"] = with_hue(color, RAMP_HUES[family])

    named.update({
        "transparent": f"{BG}00",
        "editor-text": FG,
        "text-link": "blue-110",
        "main-window-bg": FRAME,
        "main-window-bg-alt": mix(FRAME, 0.5, base=SURFACE),
        "search-match-bg": RAISED,
        "tab-file-color-mask-bg": f"{BG}80",
        "grad-hor-left": f"{BG}33",
        "grad-hor-right": f"{BG}4d",
        "grad-ver-top": f"{BG}1a",
        "grad-ver-bottom": f"{BG}80",
    })

    for group, accent in PROJECT_GRADIENTS.items():
        glow = mix(accent, 0.4, base=FRAME)
        named.update({
            f"grad-{group}-a1": f"{glow}ff",
            f"grad-{group}-a1-transparent": f"{glow}00",
            f"grad-{group}-a1-secondary": mix(accent, 0.1, base=FRAME),
            f"grad-{group}-a2": mix(accent, 0.14, base=FRAME),
            f"grad-{group}-bg": mix(accent, 0.07, base=FRAME),
        })

    return {key: hex_or_reference(value) for key, value in named.items()}


UI = {
    "MainWindow.Tab.background": BORDER,
    "Editor.ToolTip.selectionBackground": RAISED,
    "List.Tag.background": RAISED,
    "List.Tag.foreground": MUTED,
    "Debugger.Variables.valueForeground": MINT,
    "Debugger.Variables.changedValueForeground": YELLOW,
    "Debugger.Variables.modifyingValueForeground": YELLOW,
    "Debugger.Variables.typeForeground": MUTED,
    "Debugger.Variables.collectingDataForeground": MUTED,
    "Debugger.Variables.evaluatingExpressionForeground": MUTED,
    "VersionControl.Log.Commit.currentBranchBackground": SURFACE,
    "VersionControl.FileHistory.Commit.selectedBranchBackground": SURFACE,
    "VersionControl.GitLog.headIconColor": YELLOW,
    "VersionControl.GitLog.localBranchIconColor": GREEN,
    "VersionControl.GitLog.remoteBranchIconColor": BLUE,
    "VersionControl.MarkerPopup.borderColor": RAISED,
    "DragAndDrop.rowBackground": f"{BLUE}26",
    "ToolWindow.DragAndDrop.areaBackground": f"{BLUE}4d",
    "ToolWindow.Button.DragAndDrop.buttonDropBackground": f"{BLUE}80",
    "MemoryIndicator.usedBackground": RAISED,
    "ScrollBar.thumbColor": f"{RAISED}80",
    "ScrollBar.hoverThumbColor": RAISED,
    "ScrollBar.Transparent.thumbColor": f"{RAISED}80",
    "ScrollBar.Transparent.hoverThumbColor": RAISED,
    "Slider.buttonColor": FG,
    "Slider.buttonBorderColor": BG,
    "Slider.trackColor": INPUT,
    "FileColor.Yellow": mix(YELLOW, 0.12),
    "FileColor.Green": mix(GREEN, 0.12),
    "FileColor.Orange": mix(ORANGE, 0.12),
    "FileColor.Violet": mix(PURPLE, 0.15),
    "FileColor.Blue": mix(BLUE, 0.12),
    "FileColor.Rose": mix(RED, 0.15),
    "FileColor.Gray": RAISED,
}


def render_theme():
    theme = {
        "name": "Moonlight Italic",
        "dark": True,
        "author": "Dmitry Vorotilin",
        "parentTheme": "Islands Dark",
        "editorScheme": "/Moonlight.xml",
        "colors": ui_colors(),
        "ui": {key: hex_or_reference(value) for key, value in UI.items()},
    }
    return json.dumps(theme, indent=2) + "\n"


def render_attribute(name, values):
    lines = [f'    <option name="{name}">', "      <value>"]
    lines += [f'        <option name="{key}" value="{value}" />' for key, value in values.items()]
    lines += ["      </value>", "    </option>"]
    return "\n".join(lines)


def render():
    colors = "\n".join(
        f'    <option name="{key}" value="{COLORS[key]}" />' for key in sorted(COLORS)
    )
    attributes = "\n".join(render_attribute(key, ATTRIBUTES[key]) for key in sorted(ATTRIBUTES))
    return (
        '<scheme name="Moonlight Italic" version="142" parent_scheme="Darcula">\n'
        f"  <colors>\n{colors}\n  </colors>\n"
        f"  <attributes>\n{attributes}\n  </attributes>\n"
        "</scheme>\n"
    )


def main(src):
    Path(src, "Moonlight.xml").write_text(render())
    Path(src, "Moonlight.theme.json").write_text(render_theme())
    print(f"colors     {len(COLORS)}")
    print(f"attributes {len(ATTRIBUTES)}")
    print(f"ui colors  {len(ui_colors())}")
    print(f"ui keys    {len(UI)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "src")
