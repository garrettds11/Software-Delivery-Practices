#!/usr/bin/env python3
"""Build templates/intake-tool.html from templates/intake.md.

    python3 scripts/build_intake_tool.py          # write the page
    python3 scripts/build_intake_tool.py --check  # fail if it is out of date

The questions, answers, defaults and LLM prompt all come from intake.md, so edit that file.
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "templates" / "intake.md"
TARGET = ROOT / "templates" / "intake-tool.html"
SITE = "https://garrettds11.github.io/Software-Delivery-Practices"


def split_answers(text):
    """Split on commas that are not inside parentheses."""
    return [part.strip() for part in re.split(r",\s*(?![^()]*\))", text) if part.strip()]


def parse(markdown):
    prompt = re.search(r"```text\n(.*?)```", markdown, re.S).group(1).strip()
    sections = []
    for title, body in re.findall(r"^## (\d+\. .+?)\n(.*?)(?=^## |\Z)", markdown, re.M | re.S):
        rows = [[c.strip() for c in line.strip().strip("|").split("|")]
                for line in body.splitlines() if line.startswith("|")]
        header, data = rows[0], rows[2:]
        note = " ".join(l for l in body.strip().splitlines() if l and not l.startswith("|"))
        sections.append((title, note, [dict(zip(header, row)) for row in data]))
    if not sections:
        raise SystemExit("No numbered sections with tables found in intake.md")
    return prompt, sections


def field(row):
    esc = html.escape
    qid = esc(row["ID"])
    if "Feature" in row:  # version 1 features: required, plus a measurable target
        return (f'<fieldset data-id="{qid}" data-label="{esc(row["Feature"])}" data-kind="feature">'
                f'<legend>{qid} {esc(row["Feature"])}</legend>'
                f'<label><input type="checkbox"> Required for version 1</label>'
                f'<input type="text" placeholder="Target, for example: {esc(row["Example target"])}"></fieldset>')
    label = row.get("Question") or row.get("Need")
    answers = row.get("Answers", "yes, no, later")
    default = row.get("Default", "")
    options = split_answers(answers)
    many = "(all that apply)" in label
    match = next((o for o in options if o.lower() == default.lower()), None)
    out = f'<fieldset data-id="{qid}" data-label="{esc(label)}"><legend>{qid} {esc(label)}</legend>'
    if default and not match:  # a ranking or a sentence: show the choices, prefill the default
        out += (f'<p class="hint">Choices: {esc(answers)}</p>'
                f'<input type="text" value="{esc(default)}">')
    else:
        kind = "checkbox" if many else "radio"
        for option in options:
            checked = " checked" if option == match else ""
            out += f'<label><input type="{kind}" name="{qid}" value="{esc(option)}"{checked}> {esc(option)}</label>'
        out += '<input type="text" placeholder="Notes or another answer (optional)">'
    return out + "</fieldset>"


def build():
    prompt, sections = parse(SOURCE.read_text(encoding="utf-8"))
    body = ""
    for title, note, rows in sections:
        body += (f'<details data-title="{html.escape(title)}" open><summary>{html.escape(title)}</summary>'
                 + (f'<p class="hint">{html.escape(note).replace("**", "")}</p>' if note else "")
                 + "".join(field(r) for r in rows) + "</details>\n")
    return (PAGE.replace("__SITE__", SITE)
            .replace("__PROMPT__", html.escape(prompt))
            .replace("__SECTIONS__", body))


PAGE = """<!DOCTYPE html>
<!-- Generated from intake.md by scripts/build_intake_tool.py. Do not edit by hand. -->
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Application intake tool</title>
<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
<style>
  body { font-family: system-ui, sans-serif; max-width: 800px; margin: 0 auto; padding: 2rem 1rem; line-height: 1.6; color: #111827; }
  a { color: #6d28d9; }
  details { margin: 1.25rem 0; border: 1px solid #e6e6e6; border-radius: .5rem; padding: .5rem 1rem; }
  summary { cursor: pointer; font-weight: 600; font-size: 1.05rem; padding: .25rem 0; }
  fieldset { border: 0; border-top: 1px solid #eee; margin: 0; padding: .75rem 0; }
  legend { font-weight: 600; padding-top: .75rem; }
  label { display: inline-block; margin-right: 1rem; }
  input[type=text] { display: block; width: 100%; box-sizing: border-box; margin-top: .35rem; padding: .4rem .6rem; border: 1px solid #ccc; border-radius: .4rem; }
  pre { white-space: pre-wrap; background: #f9fafb; border: 1px solid #ececec; border-radius: .5rem; padding: .75rem; }
  textarea { width: 100%; min-height: 14rem; box-sizing: border-box; padding: .5rem; border: 1px solid #ccc; border-radius: .5rem; font-family: monospace; }
  button { background: #111827; color: #fff; border: 0; padding: .45rem .8rem; border-radius: 6px; cursor: pointer; margin-right: .5rem; }
  .hint { color: #6b7280; font-size: .9rem; margin: .25rem 0; }
  .snackbar { position: fixed; left: 50%; transform: translateX(-50%); bottom: 1.25rem; background: #111827; color: #fff; padding: .5rem .9rem; border-radius: 6px; display: none; }
</style>
</head>
<body>
<p><a href="__SITE__/templates/intake.html">&larr; Application intake: rules and how to change the questions</a> &middot; <a href="https://github.com/garrettds11/Software-Delivery-Practices" target="_blank" rel="noopener"><svg style="vertical-align:text-bottom" viewBox="0 0 16 16" width="18" height="18" aria-hidden="true" fill="currentColor"><path d="M6.766 11.328c-2.063-.25-3.516-1.734-3.516-3.656 0-.781.281-1.625.75-2.188-.203-.515-.172-1.609.063-2.062.625-.078 1.468.25 1.968.703.594-.187 1.219-.281 1.985-.281.765 0 1.39.094 1.953.265.484-.437 1.344-.765 1.969-.687.218.422.25 1.515.046 2.047.5.593.766 1.39.766 2.203 0 1.922-1.453 3.375-3.547 3.64.531.344.89 1.094.89 1.954v1.625c0 .468.391.734.86.547C13.781 14.359 16 11.53 16 8.03 16 3.61 12.406 0 7.984 0 3.563 0 0 3.61 0 8.031a7.88 7.88 0 0 0 5.172 7.422c.422.156.828-.125.828-.547v-1.25c-.219.094-.5.156-.75.156-1.031 0-1.64-.562-2.078-1.609-.172-.422-.36-.672-.719-.719-.187-.015-.25-.093-.25-.187 0-.188.313-.328.625-.328.453 0 .844.281 1.25.86.313.452.64.655 1.031.655s.641-.14 1-.5c.266-.265.47-.5.657-.656"/></svg> GitHub repository</a></p>
<h1>Application intake tool</h1>
<p>Fill in what you know, then copy or download your answers. Nothing you type is sent or saved, so keep a copy before you close the page.</p>

<details>
  <summary>Rather be asked? Use an LLM</summary>
  <p>Give an assistant this prompt and the <a href="__SITE__/templates/intake.html">intake page</a>.</p>
  <pre id="prompt">__PROMPT__</pre>
  <button type="button" id="copy-prompt">Copy prompt</button>
</details>

<form id="intake" onsubmit="return false">
__SECTIONS__</form>

<h2>Your answers</h2>
<textarea id="out" aria-label="Your answers in Markdown"></textarea>
<p><button type="button" id="copy">Copy answers</button><button type="button" id="download">Download .md</button></p>
<div class="snackbar" role="status"></div>

<script>
(function () {
  var form = document.getElementById('intake'), out = document.getElementById('out');
  function answers() {
    var lines = ['# Application intake answers', '',
      'Apply the decision rules at __SITE__/templates/intake.html and record the results.'];
    form.querySelectorAll('details').forEach(function (section) {
      lines.push('', '## ' + section.dataset.title, '');
      section.querySelectorAll('fieldset').forEach(function (f) {
        var text = f.querySelector('input[type=text]').value.trim(), value;
        var picked = Array.prototype.map.call(f.querySelectorAll('input:checked'), function (i) { return i.value; });
        if (f.dataset.kind === 'feature') {
          value = picked.length ? 'required, target: ' + (text || 'open') : 'not required';
        } else {
          value = picked.concat(text ? [text] : []).join(', ') || 'open';
        }
        lines.push('- ' + f.dataset.id + ' ' + f.dataset.label + ' \u2192 ' + value);
      });
    });
    return lines.join('\\n') + '\\n';
  }
  function update() { out.value = answers(); }
  function say(message) {
    var bar = document.querySelector('.snackbar');
    bar.textContent = message;
    bar.style.display = 'block';
    setTimeout(function () { bar.style.display = 'none'; }, 2500);
  }
  function copy(text) {
    if (!navigator.clipboard) { say('Copy failed: select the text and copy it'); return; }
    navigator.clipboard.writeText(text).then(
      function () { say('Copied'); },
      function () { say('Copy failed: select the text and copy it'); });
  }
  form.addEventListener('input', update);
  document.getElementById('copy').onclick = function () { copy(out.value); };
  document.getElementById('copy-prompt').onclick = function () { copy(document.getElementById('prompt').textContent); };
  document.getElementById('download').onclick = function () {
    var link = document.createElement('a');
    link.href = URL.createObjectURL(new Blob([out.value], { type: 'text/markdown' }));
    link.download = 'intake-answers.md';
    link.click();
  };
  update();
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    page = build()
    if "--check" in sys.argv:
        if not TARGET.exists() or TARGET.read_text(encoding="utf-8") != page:
            raise SystemExit("templates/intake-tool.html is out of date: run python3 scripts/build_intake_tool.py")
    else:
        TARGET.write_text(page, encoding="utf-8")
