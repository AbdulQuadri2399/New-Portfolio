"""Port canvas boards (design/boards/*.dc.html) into React client components.

Each board holds an HTML template with {{ holes }} and <sc-if> blocks, a <style>
block, and a `class Component extends DCLogic` whose API matches a React class
component (state, setState, componentDidMount, componentWillUnmount). This script
turns the template into JSX, keeps the logic as written, and writes one .jsx file
per board into components/boards/.

Run from the repo root:  python3 -I scripts/port_dc.py
"""
import json
import re
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "design" / "boards"
OUT = ROOT / "components" / "boards"

BOARDS = {
    "HomeV17": "HomeBoard",
    "StackPage": "StackBoard",
    "QuizPage": "QuizBoard",
    "ResumePage": "ResumeBoard",
}

# Fonts come from next/font, exposed as CSS variables in app/layout.tsx.
FONTS = [
    ("'Host Grotesk'", "var(--font-host)"),
    ("'Schibsted Grotesk'", "var(--font-schibsted)"),
    ("'JetBrains Mono'", "var(--font-mono)"),
    ("'Instrument Sans'", "var(--font-instrument)"),
    ('font-family="JetBrains Mono"', 'font-family="var(--font-mono)"'),
]

# Placeholder links in the designs that now have real routes (every board).
LINKS_ALL = [
    ('<a href="#" aria-label="Abdulquadri Odeshina, home"', '<a href="/" aria-label="Abdulquadri Odeshina, home"'),
    ('<a class="tap ghost" href="#"', '<a class="tap ghost" href="/"'),
]

# Fixes that only make sense in a real browser, added after the board's own CSS.
BUILD_CSS = {
    # Keep the intro's text at its open width while the column slides, so it
    # never reflows mid-animation; it fades out and is clipped instead.
    "HomeV17": "@media (min-width:821px){.left>*:not(.rule){width:calc(30vw - 104px);flex:none;box-sizing:border-box}}"
    # The hide button rides on the divider: same slide as the columns. (.tap's own
    # transition rule otherwise wins and the button jumps ahead of the line.)
    ".shell .ctog{transition:left .65s cubic-bezier(0.65,0,0.35,1) .12s,background-color .15s,border-color .15s,transform .15s}",
}

LINKS = {
    # "See how I use this in my work" at the end of the quiz.
    "QuizPage": [('<a class="tap" href="#" style', '<a class="tap" href="/" style')],
    "HomeV17": [
        ('<a role="menuitem" class="ri" style="--i: 2" href="#" target="_blank" rel="noopener">View resume',
         '<a role="menuitem" class="ri" style="--i: 2" href="/resume">View resume'),
        ('<a class="mi" href="#" target="_blank" rel="noopener">View my resume',
         '<a class="mi" href="/resume">View my resume'),
    ],
}

VOID = {"area", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
SVG = {"svg", "path", "circle", "rect", "line", "polyline", "polygon", "g", "text", "defs", "ellipse"}
ATTR = {"class": "className", "for": "htmlFor", "tabindex": "tabIndex", "viewbox": "viewBox",
        "preserveaspectratio": "preserveAspectRatio", "readonly": "readOnly", "maxlength": "maxLength"}
HOLE = re.compile(r"\{\{\s*([\w.]+)\s*\}\}")


def path_expr(key):
    parts = key.split(".")
    return "v." + "?.".join(parts)


def js_value(raw):
    """A string that may contain holes -> a JS expression."""
    if not HOLE.search(raw):
        return json.dumps(raw, ensure_ascii=False)
    m = HOLE.fullmatch(raw.strip())
    if m:
        return path_expr(m.group(1))
    esc = raw.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
    return "`" + HOLE.sub(lambda m: "${" + path_expr(m.group(1)) + "}", esc) + "`"


def camel(prop):
    if prop.startswith("--"):
        return prop
    if prop.startswith("-"):
        prop = prop[1:]
        head, *rest = prop.split("-")
        return head.capitalize() + "".join(p.capitalize() for p in rest)
    head, *rest = prop.split("-")
    return head + "".join(p.capitalize() for p in rest)


def split_decls(style):
    out, buf, depth, quote = [], "", 0, None
    for ch in style:
        if quote:
            buf += ch
            if ch == quote:
                quote = None
            continue
        if ch in "'\"":
            quote = ch
        elif ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
        elif ch == ";" and depth == 0:
            out.append(buf)
            buf = ""
            continue
        buf += ch
    out.append(buf)
    return [d.strip() for d in out if d.strip()]


def style_expr(style):
    items = []
    for decl in split_decls(style):
        if ":" not in decl:
            continue
        k, val = decl.split(":", 1)
        items.append(f"{json.dumps(camel(k.strip()))}: {js_value(val.strip())}")
    return "{{" + ", ".join(items) + "}}"


def attr_name(name, in_svg):
    low = name.lower()
    if low in ATTR:
        return ATTR[low]
    if name.startswith(("aria-", "data-")) or name.startswith("on"):
        return name
    if "-" in name or ":" in name:
        return camel(name.replace(":", "-"))
    return name


class JSX(HTMLParser):
    """HTMLParser lowercases attribute names; `cased` restores them (onClick, viewBox, ...)."""

    def __init__(self, cased):
        super().__init__(convert_charrefs=True)
        self.cased = cased
        self.out = []
        self.stack = []

    def svg_depth(self):
        return any(t in SVG for t in self.stack)

    def handle_starttag(self, tag, attrs):
        if tag == "sc-if":
            cond = dict(attrs).get("value", "")
            m = HOLE.fullmatch(cond.strip())
            self.out.append("{(" + (path_expr(m.group(1)) if m else "false") + ") ? (<>")
            self.stack.append(tag)
            return
        parts = []
        for name, val in attrs:
            name = self.cased.get(name, name)
            if name == "hint-placeholder-val":
                continue
            if val is None:
                parts.append(f'{name}=""')
                continue
            if name == "style":
                parts.append(f"style={style_expr(val)}")
                continue
            if name == "ref" or name.startswith("on"):
                m = HOLE.fullmatch(val.strip())
                parts.append(f"{name}={{{path_expr(m.group(1)) if m else 'undefined'}}}")
                continue
            parts.append(f"{attr_name(name, self.svg_depth())}={{{js_value(val)}}}")
        attrs_s = (" " + " ".join(parts)) if parts else ""
        if tag in VOID:
            self.out.append(f"<{tag}{attrs_s} />")
        else:
            self.out.append(f"<{tag}{attrs_s}>")
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID and self.stack and self.stack[-1] == tag:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        while self.stack:
            top = self.stack.pop()
            if top == "sc-if":
                self.out.append("</>) : null}")
            else:
                self.out.append(f"</{top}>")
            if top == tag:
                break

    def handle_data(self, data):
        if not data:
            return
        if not data.strip():
            if not self.svg_depth() and self.stack:
                self.out.append('{" "}')
            return
        pos = 0
        for m in HOLE.finditer(data):
            if m.start() > pos:
                self.out.append("{" + json.dumps(data[pos:m.start()], ensure_ascii=False) + "}")
            self.out.append("{" + path_expr(m.group(1)) + "}")
            pos = m.end()
        if pos < len(data):
            self.out.append("{" + json.dumps(data[pos:], ensure_ascii=False) + "}")


def port(name, comp):
    src = (SRC / f"{name}.dc.html").read_text(encoding="utf-8")
    for a, b in FONTS:
        src = src.replace(a, b)
    for a, b in LINKS_ALL:
        src = src.replace(a, b)
    for a, b in LINKS.get(name, []):
        assert a in src, (name, a[:60])
        src = src.replace(a, b)
    helmet = src.split("<helmet>", 1)[1].split("</helmet>", 1)[0]
    css = "\n".join(re.findall(r"<style>([\s\S]*?)</style>", helmet)) + "\n" + BUILD_CSS.get(name, "")
    tpl = src.split("</helmet>", 1)[1].split("</x-dc>", 1)[0]
    logic = re.search(r"data-dc-script[^>]*>([\s\S]*?)</script>", src).group(1)
    props = json.loads(re.search(r"data-props='([^']*)'", src).group(1))
    defaults = {k: v.get("default") for k, v in props.items() if not k.startswith("$") and isinstance(v, dict)}

    cased = {n.lower(): n for n in re.findall(r"\s([A-Za-z][\w:-]*)=", tpl) if n != n.lower()}
    p = JSX(cased)
    p.feed(tpl)
    p.close()
    jsx = "".join(p.out)

    logic = logic.replace("class Component extends DCLogic", f"class {comp}Logic extends DCLogic")
    body = f'''"use client";
// Generated by scripts/port_dc.py from design/boards/{name}.dc.html. Edit the board or the script, not this file.
/* eslint-disable */
import React from "react";
import {{ DCLogic, withSavedTheme }} from "./DCLogic";

const CSS = {json.dumps(css, ensure_ascii=False)};

{logic.strip()}

{comp}Logic.prototype.render = function render() {{
  const v = this.renderVals();
  return (<>{jsx}</>);
}};

withSavedTheme({comp}Logic);

const DEFAULTS = {json.dumps(dict(defaults, startDark=True) if "startDark" in defaults else defaults)};

export default function {comp}(props) {{
  return (
    <>
      <style dangerouslySetInnerHTML={{{{ __html: CSS }}}} />
      <{comp}Logic {{...DEFAULTS}} {{...props}} />
    </>
  );
}}
'''
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{comp}.jsx").write_text(body, encoding="utf-8")
    print(f"{name} -> components/boards/{comp}.jsx ({len(body)//1024} KB)")


if __name__ == "__main__":
    for n, c in BOARDS.items():
        port(n, c)
