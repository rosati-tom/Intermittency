"""Regenerate the three GitHub Pages files with python3 build/build.py.

The paper is typeset from to-read.tex and the other pages use the HTML
fragments here. PDFs are linked in place and compiled separately. The
conversion supports the environments in this manuscript, not arbitrary TeX.
"""
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = 'https://github.com/rosati-tom/Intermittency/blob/main/'
PAGES = {'Overview': '', 'Paper': 'paper/', 'Notes': 'notes/'}
TEMPLATE = (HERE / 'template.html').read_text(encoding='utf-8')


def page(title, body):
    root = '../' if PAGES[title] else './'
    links = []
    for name, path in PAGES.items():
        active = ' class="current" aria-current="page"' if title == name else ''
        links.append(f'<a href="{root}{path}"{active}>{name}</a>')
    menu = '<span class="sep">·</span>'.join(links)
    html = (TEMPLATE.replace('@TITLE@', title).replace('@ROOT@', root)
            .replace('@MENU@', menu).replace('@BODY@', body).replace('@REPO@', REPO))
    dest = ROOT / PAGES[title] / 'index.html'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(html, encoding='utf-8')


# Preserve math verbatim, with the paper's macros supplied to MathJax.
MATH = re.compile(r'\\\(.*?\\\)|\\\[.*?\\\]|\$.*?\$|'
                  r'\\begin\{(equation|align\*)\}.*?\\end\{\1\}', re.S)


def paper():
    src = (ROOT / 'to-read.tex').read_text(encoding='utf-8')
    body, refs = src.split(r'\end{center}', 1)[1].split(r'\clearpage', 1)
    entries = re.findall(r'\\bibitem(?:\[.*?\])?\{([^}]+)\}\s*(.*?)(?=\\bibitem|\\end\{thebibliography\})', refs, re.S)
    numbers, math, contents = {}, [], []
    section = subsection = equation = 0

    def heading(m):
        nonlocal section, subsection, equation
        kind, name, key = m.groups()
        if kind == 'section':
            section += 1
            equation = subsection = 0
            contents.append(f'<a href="#{key}">{section}. {name}</a>')
            return f'\n\n<h3 id="{key}">{section}. {name}</h3>\n\n'
        subsection += 1
        return f'\n\n<h4 id="s{section}-{subsection}">{section}.{subsection} {name}</h4>\n\n'

    def typeset(m):
        nonlocal equation
        tex = m[0]
        attr = ''
        if tex.startswith(r'\begin{equation}'):
            equation += 1
            key = re.search(r'\\label\{([^}]+)\}', tex)[1]
            if key in numbers:
                raise ValueError(f'Duplicate label {key}')
            numbers[key] = f'{section}.{equation}'
            attr = f' id="eq-{key}"'
            inner = tex.replace(r'\begin{equation}', '').replace(r'\end{equation}', '')
            inner = re.sub(r'\\label\{[^}]+\}', '', inner)
            tex = r'\[' + inner + r'\tag{' + numbers[key] + r'}\]'
        elif tex.startswith(r'\begin{align*}'):
            tex = r'\[' + tex.replace('{align*}', '{aligned}') + r'\]'
        kind = 'inline' if tex.startswith((r'\(', '$')) else 'display'
        math.append(f'<span class="math {kind}"{attr}>{escape(tex, quote=False)}</span>')
        return f'@@{len(math)-1}@@'

    def cite(m):
        note, keys = m.groups()
        items = ', '.join(f'<a href="#bib-{k}">{k}</a>' for k in keys.split(','))
        return '[' + items + (', ' + note if note else '') + ']'

    def prose(text):
        for old, new in [(r'\k{e}', 'ę'), (r'\"o', 'ö'), (r'\^o', 'ô'),
                         (r"\'e", 'é'), (r"\'E", 'É'), (r'\S', '§'),
                         (r'\#', '#'), ('--', '–'), ('~', '&nbsp;')]:
            text = text.replace(old, new)
        text = re.sub(r'\\eqref\{([^}]+)\}', lambda m: f'<a href="#eq-{m[1]}">({numbers[m[1]]})</a>', text)
        text = re.sub(r'\\cite(?:\[(.*?)\])?\{([^}]+)\}', cite, text)
        text = re.sub(r'\\(?:textit|emph)\{([^}]+)\}', r'<em>\1</em>', text)
        text = re.sub(r'\\textbf\{([^}]+)\}', r'<strong>\1</strong>', text)
        text = re.sub(r'\\footnote\{([^}]+)\}', r' <small>(\1)</small>', text)
        text = re.sub(r'\\href\{([^}]+)\}\{([^}]+)\}', r'<a href="\1">\2</a>', text)
        text = re.sub(r'\\doi\{([^}]+)\}', r'<a href="https://doi.org/\1">doi:\1</a>', text)
        text = re.sub(r'\\arx\{([^}]+)\}', r'<a href="https://arxiv.org/abs/\1">arXiv:\1</a>', text)
        if '\\' in text:
            raise ValueError('Unknown TeX outside math: ' + text[:200])
        return re.sub(r'@@(\d+)@@', lambda m: math[int(m[1])], text)

    # Process each section in order to preserve the PDF equation numbers.
    chunks = re.split(r'(?=\\(?:sub)?section\{)', body)
    parts = []
    for chunk in chunks:
        chunk = re.sub(r'\\(section|subsection)\{([^}]+)\}(?:\\label\{([^}]+)\})?', heading, chunk)
        chunk = MATH.sub(typeset, chunk)
        chunk = re.sub(r'\\topic\{([^}]+)\}', r'\n\n<em>\1.</em> ', chunk)
        chunk = chunk.replace(r'\begin{theorem}', '\n\n<div class="thm thm-plain">\n\n<strong>Theorem.</strong> ')
        chunk = chunk.replace(r'\end{theorem}', '\n\n</div>\n\n')
        chunk = chunk.replace(r'\begin{proof}[Proof of the theorem]', '\n\n<em>Proof of the theorem.</em> ')
        chunk = chunk.replace(r'\end{proof}', ' <span class="qed">□</span>')
        parts.extend(t.strip() for t in re.split(r'\n\s*\n', chunk) if t.strip())

    out = ['<p><a href="../to-read.pdf">PDF</a> &nbsp;·&nbsp; <a href="@REPO@to-read.tex">LaTeX source</a></p>',
           '<p class="ai-note">This working draft was prepared with AI assistance. The arguments need independent review.</p>',
           '<details><summary>Contents</summary><ul>' + ''.join('<li>'+x+'</li>' for x in contents) + '</ul></details>']
    for part in parts:
        block = prose(part)
        out.append(block if block.startswith(('<h3', '<h4', '<div', '</div')) else f'<p>{block}</p>')
    out.append('<h3 id="references">References</h3>\n<ul class="bib">')
    for key, text in entries:
        out.append(f'<li id="bib-{key}">[{key}] {prose(MATH.sub(typeset, text.strip()))}</li>')
    out.append('</ul>\n<hr>\n<p><a href="../to-read.pdf">PDF</a> &nbsp;·&nbsp; <a href="../notes/">Notes</a></p>')
    return '\n'.join(out)


if __name__ == '__main__':
    page('Overview', (HERE / 'overview.html').read_text(encoding='utf-8'))
    page('Notes', (HERE / 'notes.html').read_text(encoding='utf-8') +
         (HERE / 'formula.html').read_text(encoding='utf-8'))
    page('Paper', paper())
