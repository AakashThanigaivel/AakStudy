from __future__ import annotations

import html
import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "pages"

DOCUMENTS = [
    {
        "id": "ds-ml-ai",
        "title": "Data, ML & AI",
        "description": "Statistics, machine learning, MLOps, and AI system design.",
        "source": "DSMLAI_Basics.md",
        "pdf": "DSMLAI_Basics.pdf",
    },
    {
        "id": "databricks-etl-agents",
        "title": "Databricks, ETL & AI Agents",
        "description": "Databricks lakehouse, ETL pipelines, agent creation, evaluation, and governance.",
        "source": "Databricks_ETL_Agents.md",
        "pdf": None,
    },
    {
        "id": "databricks-deployment",
        "title": "Databricks Apps Deployment",
        "description": "Deploy Python AI agents with app.yaml, user authorization, app authorization, and OAuth.",
        "source": "databricks_deployment.md",
        "pdf": None,
    },
    {
        "id": "python",
        "title": "Python",
        "description": "Python foundations, APIs, concurrency, and AI services.",
        "source": "Python_Basics.md",
        "pdf": "Python_Basics.pdf",
    },
    {
        "id": "rag",
        "title": "RAG & Graph RAG",
        "description": "Retrieval, Graph RAG, evaluation, and production patterns.",
        "source": "RAG&GRAPHRAG.md",
        "pdf": "RAG&GRAPHRAG.pdf",
    },
    {
        "id": "rag-architecture",
        "title": "RAG Architecture",
        "description": "Hybrid + Graph RAG blueprint: OCR, chunking, FAISS, BM25, Neo4j, reranking.",
        "source": "RAG_Architecture.md",
        "pdf": "RAG_Architecture.pdf",
    },
    {
        "id": "llm-architecture",
        "title": "LLM Architecture",
        "description": "Transformers, MoE, inference, and architecture trade-offs.",
        "source": "LLMArchitecture.md",
        "pdf": "LLMArchitecture.pdf",
    },
    {
        "id": "transformer-moe",
        "title": "Transformer & MoE",
        "description": "Transformer internals, self-attention, sparse routing, and MoE interview preparation.",
        "source": "transformer_moe_arch.md",
        "pdf": "transformer_moe_arch.pdf",
    },
    {
        "id": "langchain",
        "title": "LangChain & LangGraph",
        "description": "Chains, agents, graphs, state, and workflow patterns.",
        "source": "LangChain&LangGraph.md",
        "pdf": "LangChain&LangGraph.pdf",
    },
    {
        "id": "operations",
        "title": "Deployment & Ops",
        "description": "Cloud, Kubernetes, CI/CD, observability, and reliability.",
        "source": "OPS_Related.md",
        "pdf": "OPS_Related.pdf",
    },
    {
        "id": "interview-theory",
        "title": "Interview Theory",
        "description": "Notes and explanations from previous interviews.",
        "source": "Previous_Interview_theory.md",
        "pdf": "Previous_Interview_theory.pdf",
    },
    {
        "id": "interview-practical",
        "title": "Interview Practical",
        "description": "Practical RAG and system design interview notes.",
        "source": "Previous_Interview_practical.md",
        "pdf": "Previous_Interview_practical.pdf",
    },
    {
        "id": "work-experience",
        "title": "Work Experience",
        "description": "Interview-ready notes for your multi-agent and Graph RAG projects.",
        "source": "Work_Expirience_Detailed.md",
        "pdf": "Work_Expirience_Detailed.pdf",
    },
    {
        "id": "project-evaluation",
        "title": "Project Evaluation",
        "description": "How to evaluate the Photon, Graph RAG, and KYS projects with honest metrics.",
        "source": "eval.md",
        "pdf": None,
    },
]


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^\w\s-]", "", value)
    return re.sub(r"[-\s]+", "-", value).strip("-") or "section"


def inline_markdown(value: str) -> str:
    placeholders: list[str] = []

    def store(rendered: str) -> str:
        placeholders.append(rendered)
        return f"\x00{len(placeholders) - 1}\x00"

    def replace_link(match: re.Match[str]) -> str:
        label, url = match.groups()
        if not url.startswith(("https://", "http://", "mailto:", "/", "#", "./", "../")):
            return html.escape(match.group(0))
        return store(
            '<a href="{}"{}>{}</a>'.format(
                html.escape(url, quote=True),
                ' target="_blank" rel="noopener noreferrer"'
                if url.startswith(("https://", "http://"))
                else "",
                inline_markdown(label),
            )
        )

    value = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", replace_link, value)
    value = html.escape(value)

    def replace_code(match: re.Match[str]) -> str:
        return store("<code>{}</code>".format(match.group(1)))

    value = re.sub(r"`([^`]+)`", replace_code, value)
    value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value)
    value = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", value)
    value = re.sub(r"~~(.+?)~~", r"<del>\1</del>", value)
    for index, rendered in enumerate(placeholders):
        value = value.replace(f"\x00{index}\x00", rendered)
    return value


def render_markdown(source: str) -> tuple[str, list[tuple[str, str, int]]]:
    lines = source.splitlines()
    output: list[str] = []
    headings: list[tuple[str, str, int]] = []
    used_ids: set[str] = set()
    index = 0
    heading_offset = 0

    def heading_id(title: str) -> str:
        base = slugify(title)
        value = base
        suffix = 2
        while value in used_ids:
            value = f"{base}-{suffix}"
            suffix += 1
        used_ids.add(value)
        return value

    def is_table_separator(line: str) -> bool:
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        return bool(cells) and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue

        fence = re.match(r"^\s*(```+|~~~+)\s*([\w+-]*)", line)
        if fence:
            marker, language = fence.groups()
            index += 1
            code_lines = []
            while index < len(lines) and not lines[index].strip().startswith(marker):
                code_lines.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            language_class = f' class="language-{html.escape(language, quote=True)}"' if language else ""
            output.append(
                f"<pre><code{language_class}>{html.escape(chr(10).join(code_lines))}</code></pre>"
            )
            continue

        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", stripped)
        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()
            anchor = heading_id(title)
            if level == 1 and not headings:
                index += 1
                continue
            if level == 1:
                heading_offset = 1
            rendered_level = min(level + heading_offset, 6)
            headings.append((title, anchor, rendered_level))
            output.append(
                f'<h{rendered_level} id="{anchor}">{inline_markdown(title)}</h{rendered_level}>'
            )
            index += 1
            continue

        if index + 1 < len(lines) and "|" in line and is_table_separator(lines[index + 1]):
            headers = [cell.strip() for cell in stripped.strip("|").split("|")]
            index += 2
            rows = []
            while index < len(lines) and lines[index].strip() and "|" in lines[index]:
                rows.append([cell.strip() for cell in lines[index].strip().strip("|").split("|")])
                index += 1
            table = ["<div class=\"table-wrap\"><table><thead><tr>"]
            table.extend(f"<th>{inline_markdown(cell)}</th>" for cell in headers)
            table.append("</tr></thead><tbody>")
            for row in rows:
                table.append("<tr>")
                for column, cell in enumerate(headers):
                    table.append(
                        "<td>{}</td>".format(
                            inline_markdown(row[column]) if column < len(row) else ""
                        )
                    )
                table.append("</tr>")
            table.append("</tbody></table></div>")
            output.append("".join(table))
            continue

        if re.match(r"^\s*([-*_]\s*){3,}$", line):
            output.append("<hr>")
            index += 1
            continue

        if stripped.startswith(">"):
            quote_lines = []
            while index < len(lines) and lines[index].strip().startswith(">"):
                quote_lines.append(re.sub(r"^\s*>\s?", "", lines[index]))
                index += 1
            output.append(
                "<blockquote><p>{}</p></blockquote>".format(
                    inline_markdown(" ".join(quote_lines))
                )
            )
            continue

        unordered = re.match(r"^\s*[-+*]\s+(.+)$", line)
        ordered = re.match(r"^\s*\d+[.)]\s+(.+)$", line)
        if unordered or ordered:
            ordered_list = ordered is not None
            tag = "ol" if ordered_list else "ul"
            items = []
            while index < len(lines):
                item_match = re.match(
                    r"^\s*(?:[-+*]|\d+[.)])\s+(.+)$", lines[index]
                )
                if not item_match:
                    break
                items.append(f"<li>{inline_markdown(item_match.group(1).strip())}</li>")
                index += 1
            output.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue

        paragraph = [stripped]
        index += 1
        while index < len(lines):
            next_line = lines[index]
            next_stripped = next_line.strip()
            if (
                not next_stripped
                or next_stripped.startswith((">", "#", "```", "~~~"))
                or re.match(r"^\s*([-+*]|\d+[.)])\s+", next_line)
                or (index + 1 < len(lines) and "|" in next_line and is_table_separator(lines[index + 1]))
            ):
                break
            paragraph.append(next_stripped)
            index += 1
        output.append(f"<p>{inline_markdown(' '.join(paragraph))}</p>")

    return "\n".join(output), headings


def plain_text(markdown: str) -> str:
    text = re.sub(r"```.*?```", " ", markdown, flags=re.DOTALL)
    text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"^\s{0,3}#{1,6}\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*[-*+]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"^\s*\d+[.)]\s+", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_>#|]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def page_shell(title: str, description: str, active_id: str, content: str) -> str:
    navigation = "".join(
        '<a href="/pages/{}.html"{}>{}</a>'.format(
            item["id"],
            ' aria-current="page"' if item["id"] == active_id else "",
            html.escape(item["title"]),
        )
        for item in DOCUMENTS
    )
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="theme-color" content="#f6f7f4">
  <meta name="description" content="{description}">
  <title>{title} · AakStudy</title>
  <link rel="stylesheet" href="/styles.css">
  <script src="/app.js" defer></script>
</head>
<body>
  <header class="site-header">
    <a class="brand" href="/index.html" aria-label="AakStudy home"><span class="brand-mark">A</span><span>AakStudy</span></a>
    <a class="home-link" href="/index.html">All topics <span aria-hidden="true">↗</span></a>
  </header>
  <nav class="topic-nav" aria-label="Study topics">{navigation}</nav>
  {content}
  <footer class="site-footer"><span>AakStudy</span><span>Made for focused review, on any screen.</span></footer>
</body>
</html>
""".format(
        title=html.escape(title),
        description=html.escape(description, quote=True),
        navigation=navigation,
        content=content,
    )


def build_document(item: dict[str, str | None]) -> tuple[str, list[dict[str, str]]]:
    source_path = ROOT / str(item["source"])
    markdown = source_path.read_text(encoding="utf-8")
    markdown_title = re.search(r"^#\s+(.+)$", markdown, re.MULTILINE)
    title = markdown_title.group(1).strip() if markdown_title else str(item["title"])
    rendered, headings = render_markdown(markdown)
    if not markdown.strip():
        rendered = (
            '<div class="empty-note"><strong>Notes not added yet.</strong>'
            f'<p>The source file <code>{html.escape(str(item["source"]))}</code> is currently empty. '
            "Add your notes there and run <code>python build_site.py</code> to refresh this page.</p></div>"
        )

    toc = "".join(
        '<a class="toc-level-{}" href="#{}">{}</a>'.format(
            min(level, 3), anchor, html.escape(label)
        )
        for label, anchor, level in headings
        if level > 1
    )
    resources = []
    if item["pdf"]:
        resources.append(
            f'<a class="button button-primary" href="/{item["pdf"]}" target="_blank" rel="noopener">Open PDF <span aria-hidden="true">↗</span></a>'
        )
    resources.append(
        f'<a class="button button-secondary" href="/{item["source"]}" download>Download Markdown</a>'
    )
    toc_panel = (
        f'<aside class="toc"><p class="eyebrow">ON THIS PAGE</p>{toc}</aside>'
        if toc
        else ""
    )
    content = f"""
  <main class="reading-layout">
    {toc_panel}
    <article class="article">
      <a class="back-link" href="/index.html">← All study topics</a>
      <p class="eyebrow">STUDY GUIDE</p>
      <h1>{html.escape(title)}</h1>
      <p class="article-intro">{html.escape(str(item["description"]))}</p>
      <div class="resource-row">{''.join(resources)}</div>
      <div class="article-content">{rendered}</div>
    </article>
  </main>"""
    page = page_shell(title, str(item["description"]), str(item["id"]), content)

    search_entries = []
    if headings:
        section_headings = [heading for heading in headings if heading[2] > 1]
        heading_index = 0
        first_heading = True
        source_lines = markdown.splitlines()
        for line_index, line in enumerate(source_lines):
            match = re.match(r"^#{1,6}\s+(.+?)\s*#*\s*$", line.strip())
            if not match:
                continue
            if first_heading:
                first_heading = False
                continue
            if heading_index >= len(section_headings):
                break
            label, anchor, _ = section_headings[heading_index]
            heading_index += 1
            next_heading = line_index + 1
            while next_heading < len(source_lines) and not re.match(
                r"^#{1,6}\s+", source_lines[next_heading].strip()
            ):
                next_heading += 1
            section_text = plain_text("\n".join(source_lines[line_index + 1 : next_heading]))
            search_entries.append(
                {
                    "title": label,
                    "topic": str(item["title"]),
                    "url": f'/pages/{item["id"]}.html#{anchor}',
                    "text": section_text[:2600],
                }
            )
    return page, search_entries


def build_code_page() -> tuple[str, list[dict[str, str]]]:
    source_name = "previous_inteview_coding.py"
    code = (ROOT / source_name).read_text(encoding="utf-8")
    description = (
        "Word-frequency counting, manual bubble sort, run-length decoding, "
        "and length-prefixed list encoding and decoding."
    )
    page_title = "Python Coding Examples: Counting, Sorting, and Strings"
    explanation = (
        "Encode each word as its character length, a '#', and then the word itself; "
        "concatenate the records. The decoder reads the length first, so words can "
        "contain digits, '#', or be empty without making the format ambiguous. "
        "Encoding and decoding take O(total characters) time."
    )
    content = f"""
  <main class="reading-layout">
    <article class="article code-article">
      <a class="back-link" href="/index.html">← All study topics</a>
      <p class="eyebrow">CODE EXAMPLE</p>
      <h1>{html.escape(page_title)}</h1>
      <p class="article-intro">{html.escape(description)}</p>
      <div class="resource-row"><a class="button button-secondary" href="/{source_name}" download>Download Python file</a></div>
      <div class="article-content">
        <h2>Count word frequencies</h2>
        <p>Split the text into words, then use a dictionary to count each one. <code>split()</code> handles runs of whitespace; this example keeps words case-sensitive and does not remove punctuation.</p>
        <h2>Manual bubble sort</h2>
        <p>Compare neighboring numbers and swap them when they are out of order. Repeat passes until the list is sorted. This beginner-friendly algorithm takes O(n²) time and sorts the input list in place.</p>
        <h2>Length-prefix encoding</h2>
        <p>{html.escape(explanation)}</p>
        <p><strong>Example:</strong> <code>["cat", "", "x#4"]</code> becomes <code>3#cat0#3#x#4</code>, then decodes back to the original list.</p>
        <h2>Reference implementation</h2>
        <pre><code class="language-python">{html.escape(code)}</code></pre>
      </div>
    </article>
  </main>"""
    search_entries = [
        {
            "title": "Python Coding Examples: Word Counting and Manual Sorting",
            "topic": "Python Coding",
            "url": "/pages/python-coding.html",
            "text": plain_text(f"{explanation}\n{code}"),
        }
    ]
    return page_shell(page_title, description, "", content), search_entries


def build_home() -> str:
    cards = []
    for number, item in enumerate(DOCUMENTS, start=1):
        pdf_action = (
            f'<a class="card-pdf" href="/{item["pdf"]}" target="_blank" rel="noopener">PDF ↗</a>'
            if item["pdf"]
            else ""
        )
        source = (ROOT / str(item["source"])).read_text(encoding="utf-8")
        status = "Notes coming soon" if not source.strip() else "Open study guide"
        cards.append(
            f"""
      <article class="topic-card">
        <a class="card-main" href="/pages/{item["id"]}.html">
          <span class="card-number">{number:02d}</span>
          <span class="card-copy"><strong>{html.escape(str(item["title"]))}</strong><span>{html.escape(str(item["description"]))}</span></span>
          <span class="card-arrow" aria-hidden="true">↗</span>
        </a>
        <div class="card-bottom"><span>{status}</span>{pdf_action}</div>
      </article>"""
        )
    code_card = """
      <article class="topic-card code-card">
        <a class="card-main" href="/pages/python-coding.html">
          <span class="card-number">10</span>
          <span class="card-copy"><strong>Python Coding Examples</strong><span>Word counting, manual sorting, and string encoding.</span></span>
          <span class="card-arrow" aria-hidden="true">↗</span>
        </a>
        <div class="card-bottom"><span>Code reference</span><a class="card-pdf" href="/previous_inteview_coding.py" download>Python file ↓</a></div>
      </article>"""
    content = f"""
  <main class="home-main">
    <section class="hero">
      <div class="hero-copy">
        <p class="eyebrow">YOUR PERSONAL INTERVIEW LIBRARY</p>
        <h1>Good ideas,<br><span>within reach.</span></h1>
        <p>Interview prep notes organized into quick, readable guides. Pick a topic, keep your place, and study from any device.</p>
        <a class="hero-cta" href="#topics">Browse your library <span aria-hidden="true">↓</span></a>
      </div>
      <div class="hero-art" aria-hidden="true"><div class="art-orbit orbit-one"></div><div class="art-orbit orbit-two"></div><div class="art-card"><span>YOUR NEXT</span><strong>great answer</strong><i>starts here.</i></div><span class="art-star star-one">✳</span><span class="art-star star-two">✦</span></div>
    </section>
    <section class="library-section" id="topics">
      <div class="section-heading"><div><p class="eyebrow">THE LIBRARY</p><h2>Choose what to study</h2></div><span class="topic-count">{len(DOCUMENTS) + 1} resources</span></div>
      <label class="search-wrap"><span aria-hidden="true">⌕</span><input id="study-search" type="search" placeholder="Search questions and topics…" autocomplete="off"><kbd>/</kbd></label>
      <div class="search-results" id="search-results" aria-live="polite"></div>
      <div class="topic-grid">{''.join(cards)}{code_card}</div>
    </section>
    <section class="study-note"><span class="note-icon">✳</span><p><strong>Small sessions add up.</strong> Search across your guides or open a topic to jump between sections.</p></section>
  </main>"""
    return page_shell(
        "Interview Study Library",
        "A mobile-friendly library of interview preparation notes covering Python, AI, RAG, LLMs, and deployment.",
        "",
        content,
    )


def main() -> None:
    PAGES.mkdir(exist_ok=True)
    search_entries = []
    for item in DOCUMENTS:
        page, entries = build_document(item)
        (PAGES / f'{item["id"]}.html').write_text(page, encoding="utf-8")
        search_entries.extend(entries)

    code_page, code_entries = build_code_page()
    (PAGES / "python-coding.html").write_text(code_page, encoding="utf-8")
    search_entries.extend(code_entries)
    (ROOT / "index.html").write_text(build_home(), encoding="utf-8")
    (ROOT / "search-index.json").write_text(
        json.dumps(search_entries, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"Built {len(DOCUMENTS) + 1} study pages and {len(search_entries)} searchable sections.")


if __name__ == "__main__":
    main()
