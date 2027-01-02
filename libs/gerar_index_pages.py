"""Gera um portal index.html estático para o GitHub Pages com todas as evidências de teste.

Lê automaticamente os diretórios de saída do Robot Framework (output.xml, report.html, log.html),
os screenshots (.png) da Browser Library e as planilhas de resultado (.xlsx), montando um dashboard
navegável pronto para publicação via GitHub Actions Pages ou visualização local.
"""

from datetime import datetime, timezone
import html
import os
from pathlib import Path
import sys
from typing import Any

from robot.api import ExecutionResult


def coletar_resumo_suite(diretorio_suite: Path, raiz_site: Path) -> dict[str, Any] | None:
    """Extrai métricas de um output.xml e monta os links relativos para report.html e log.html."""
    output_xml = diretorio_suite / "output.xml"
    if not output_xml.exists():
        return None

    result = ExecutionResult(str(output_xml))
    stats = result.statistics.total
    rel_dir = diretorio_suite.relative_to(raiz_site).as_posix()
    prefixo = "" if rel_dir == "." else f"{rel_dir}/"

    report_path = diretorio_suite / "report.html"
    log_path = diretorio_suite / "log.html"
    screenshots = sorted(
        p.relative_to(raiz_site).as_posix()
        for p in diretorio_suite.rglob("*.png")
        if "pabot_results" not in p.parts
    )

    return {
        "nome": result.suite.name,
        "pasta": rel_dir,
        "passed": stats.passed,
        "failed": stats.failed,
        "skipped": stats.skipped,
        "total": stats.total,
        "elapsed_s": round(result.suite.elapsed_time.total_seconds(), 2),
        "report_href": f"{prefixo}report.html" if report_path.exists() else "",
        "log_href": f"{prefixo}log.html" if log_path.exists() else "",
        "screenshots": screenshots,
    }


def descobrir_suites(raiz_site: Path) -> list[dict[str, Any]]:
    """Localiza todos os output.xml relevantes sob raiz_site (ignorando pastas temporárias do pabot)."""
    suites: list[dict[str, Any]] = []
    for output_xml in sorted(raiz_site.rglob("output.xml")):
        if "pabot_results" in output_xml.parts:
            continue
        resumo = coletar_resumo_suite(output_xml.parent, raiz_site)
        if resumo is not None:
            suites.append(resumo)
    return suites


def descobrir_planilhas(raiz_site: Path) -> list[dict[str, str]]:
    """Localiza todas as planilhas .xlsx de resultado disponíveis para download."""
    return [
        {
            "nome": p.name,
            "href": p.relative_to(raiz_site).as_posix(),
        }
        for p in sorted(raiz_site.rglob("*.xlsx"))
        if "pabot_results" not in p.parts
    ]


def descobrir_screenshots(raiz_site: Path) -> list[dict[str, str]]:
    """Localiza todos os screenshots .png para montar a galeria visual de evidências."""
    imagens: list[dict[str, str]] = []
    for img in sorted(raiz_site.rglob("*.png")):
        if "pabot_results" in img.parts:
            continue
        rel = img.relative_to(raiz_site).as_posix()
        suite_origem = img.relative_to(raiz_site).parts[0] if len(img.relative_to(raiz_site).parts) > 1 else "root"
        imagens.append({"nome": img.name, "suite": suite_origem, "href": rel})
    return imagens


def gerar_index_html(
    raiz_site: str | Path,
    titulo: str = "robot-test-template — Portal de Evidências QA",
    commit_sha: str = "",
    run_url: str = "",
) -> Path:
    """Gera index.html e .nojekyll dentro de raiz_site e retorna o Path do index.html criado."""
    raiz = Path(raiz_site).resolve()
    raiz.mkdir(parents=True, exist_ok=True)

    suites = descobrir_suites(raiz)
    planilhas = descobrir_planilhas(raiz)
    screenshots = descobrir_screenshots(raiz)

    total_passed = sum(s["passed"] for s in suites)
    total_failed = sum(s["failed"] for s in suites)
    total_skipped = sum(s["skipped"] for s in suites)
    total_tests = sum(s["total"] for s in suites)
    taxa_sucesso = round((total_passed / total_tests) * 100, 1) if total_tests else 0.0
    status_geral = "PASS" if total_failed == 0 and total_tests > 0 else ("FAIL" if total_failed > 0 else "SEM DADOS")
    badge_class = "badge-pass" if status_geral == "PASS" else ("badge-fail" if status_geral == "FAIL" else "badge-warn")

    gerado_em = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sha_curto = html.escape(commit_sha[:7]) if commit_sha else "local"
    meta_run = (
        f'<a href="{html.escape(run_url)}" target="_blank" rel="noopener">Ver execução no GitHub Actions ↗</a>'
        if run_url
        else "Execução local"
    )

    linhas_suites = []
    for s in suites:
        status_cls = "badge-pass" if s["failed"] == 0 else "badge-fail"
        status_txt = "PASS" if s["failed"] == 0 else "FAIL"
        links = []
        if s["report_href"]:
            links.append(f'<a class="btn" href="{html.escape(s["report_href"])}" target="_blank">Report</a>')
        if s["log_href"]:
            links.append(f'<a class="btn btn-secondary" href="{html.escape(s["log_href"])}" target="_blank">Log</a>')
        linhas_suites.append(
            f"""
            <tr>
              <td><strong>{html.escape(s["nome"])}</strong><div class="muted">{html.escape(s["pasta"])}</div></td>
              <td><span class="badge {status_cls}">{status_txt}</span></td>
              <td class="num pass">{s["passed"]}</td>
              <td class="num fail">{s["failed"]}</td>
              <td class="num warn">{s["skipped"]}</td>
              <td class="num">{s["elapsed_s"]:.2f}s</td>
              <td>{' '.join(links)}</td>
            </tr>"""
        )

    tabela_suites_html = (
        "".join(linhas_suites)
        if linhas_suites
        else '<tr><td colspan="7" class="muted">Nenhum output.xml encontrado neste diretório.</td></tr>'
    )

    itens_planilhas = "".join(
        f'<li><a class="file-link" href="{html.escape(p["href"])}" download>📊 {html.escape(p["nome"])}</a></li>'
        for p in planilhas
    )
    secao_planilhas = (
        f'<ul class="file-list">{itens_planilhas}</ul>'
        if itens_planilhas
        else '<p class="muted">Nenhuma planilha de resultado (.xlsx) gerada nesta execução.</p>'
    )

    cards_screenshots = "".join(
        f"""
        <figure class="shot-card">
          <a href="{html.escape(img["href"])}" target="_blank" rel="noopener">
            <img src="{html.escape(img["href"])}" alt="{html.escape(img["nome"])}" loading="lazy" />
          </a>
          <figcaption>
            <span class="shot-name">{html.escape(img["nome"])}</span>
            <span class="muted">{html.escape(img["suite"])}</span>
          </figcaption>
        </figure>"""
        for img in screenshots
    )
    secao_galeria = (
        f'<div class="gallery">{cards_screenshots}</div>'
        if cards_screenshots
        else '<p class="muted">Nenhum screenshot (.png) capturado nesta execução.</p>'
    )

    conteudo = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(titulo)}</title>
  <style>
    :root {{
      --bg: #0d1117;
      --surface: #161b22;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #58a6ff;
      --pass: #3fb950;
      --fail: #f85149;
      --warn: #d29922;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    .container {{ max-width: 1180px; margin: 0 auto; padding: 32px 20px 64px; }}
    header {{
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 16px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 20px;
      margin-bottom: 28px;
    }}
    h1 {{ margin: 0 0 6px; font-size: 1.65rem; }}
    h2 {{ margin: 36px 0 14px; font-size: 1.2rem; border-left: 4px solid var(--accent); padding-left: 10px; }}
    .meta {{ color: var(--muted); font-size: 0.9rem; }}
    .meta a {{ color: var(--accent); text-decoration: none; }}
    .meta a:hover {{ text-decoration: underline; }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 14px;
      margin-bottom: 24px;
    }}
    .card {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 16px 18px;
    }}
    .card-label {{ font-size: 0.82rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    .card-value {{ font-size: 1.8rem; font-weight: 700; margin-top: 4px; }}
    .pass {{ color: var(--pass); }}
    .fail {{ color: var(--fail); }}
    .warn {{ color: var(--warn); }}
    .muted {{ color: var(--muted); font-size: 0.84rem; }}
    .badge {{
      display: inline-block;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 0.78rem;
      font-weight: 700;
    }}
    .badge-pass {{ background: rgba(63, 185, 80, 0.16); color: var(--pass); border: 1px solid rgba(63, 185, 80, 0.4); }}
    .badge-fail {{ background: rgba(248, 81, 73, 0.16); color: var(--fail); border: 1px solid rgba(248, 81, 73, 0.4); }}
    .badge-warn {{ background: rgba(210, 153, 34, 0.16); color: var(--warn); border: 1px solid rgba(210, 153, 34, 0.4); }}
    .table-wrap {{
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      overflow-x: auto;
    }}
    table {{ width: 100%; border-collapse: collapse; }}
    th, td {{ padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--border); }}
    th {{ font-size: 0.8rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
    tr:last-child td {{ border-bottom: none; }}
    td.num, th.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
    .btn {{
      display: inline-block;
      padding: 5px 12px;
      border-radius: 6px;
      background: var(--accent);
      color: #0d1117;
      font-weight: 600;
      font-size: 0.82rem;
      text-decoration: none;
      margin-right: 6px;
    }}
    .btn-secondary {{
      background: transparent;
      color: var(--text);
      border: 1px solid var(--border);
    }}
    .btn:hover {{ opacity: 0.88; }}
    .file-list {{ list-style: none; padding: 0; margin: 0; display: flex; flex-wrap: wrap; gap: 12px; }}
    .file-link {{
      display: inline-block;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 14px;
      color: var(--accent);
      text-decoration: none;
      font-weight: 500;
    }}
    .file-link:hover {{ border-color: var(--accent); }}
    .gallery {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 16px;
    }}
    .shot-card {{
      margin: 0;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 10px;
      overflow: hidden;
    }}
    .shot-card img {{
      width: 100%;
      height: 165px;
      object-fit: cover;
      display: block;
      background: #010409;
    }}
    .shot-card figcaption {{
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }}
    .shot-name {{ font-size: 0.86rem; font-weight: 600; word-break: break-all; }}
  </style>
</head>
<body>
  <div class="container">
    <header>
      <div>
        <h1>{html.escape(titulo)}</h1>
        <div class="meta">Gerado em {gerado_em} · Commit <code>{sha_curto}</code> · {meta_run}</div>
      </div>
      <span class="badge {badge_class}" style="font-size: 0.95rem; padding: 6px 14px;">Status: {status_geral}</span>
    </header>

    <section class="cards">
      <div class="card"><div class="card-label">Total de Testes</div><div class="card-value">{total_tests}</div></div>
      <div class="card"><div class="card-label">Aprovados</div><div class="card-value pass">{total_passed}</div></div>
      <div class="card"><div class="card-label">Falhas</div><div class="card-value fail">{total_failed}</div></div>
      <div class="card"><div class="card-label">Taxa de Sucesso</div><div class="card-value">{taxa_sucesso}%</div></div>
      <div class="card"><div class="card-label">Evidências (Prints)</div><div class="card-value">{len(screenshots)}</div></div>
    </section>

    <h2>Relatórios das Suítes (Robot Framework)</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Suíte</th>
            <th>Status</th>
            <th class="num">Pass</th>
            <th class="num">Fail</th>
            <th class="num">Skip</th>
            <th class="num">Tempo</th>
            <th>Relatórios</th>
          </tr>
        </thead>
        <tbody>
          {tabela_suites_html}
        </tbody>
      </table>
    </div>

    <h2>Planilhas de Saída (.xlsx)</h2>
    {secao_planilhas}

    <h2>Galeria de Evidências ({len(screenshots)} screenshots)</h2>
    {secao_galeria}
  </div>
</body>
</html>
"""

    index_path = raiz / "index.html"
    index_path.write_text(conteudo, encoding="utf-8")
    (raiz / ".nojekyll").write_text("", encoding="utf-8")
    return index_path


if __name__ == "__main__":
    destino_cli = sys.argv[1] if len(sys.argv) > 1 else "results"
    sha = os.environ.get("GITHUB_SHA", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    url_execucao = f"https://github.com/{repo}/actions/runs/{run_id}" if repo and run_id else ""
    arquivo_gerado = gerar_index_html(destino_cli, commit_sha=sha, run_url=url_execucao)
    print(f"Portal de evidências gerado em: {arquivo_gerado}")
