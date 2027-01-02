"""Testes unitários para libs/gerar_index_pages.py."""

from pathlib import Path

from libs import gerar_index_pages as pages


OUTPUT_XML_MINIMO = """<?xml version="1.0" encoding="UTF-8"?>
<robot generator="Robot 7.4.2" generated="2027-01-02T00:00:00.000000" rpa="false" schemaversion="5">
  <suite id="s1" name="Api Suite Demo">
    <test id="s1-t1" name="Cenario 1">
      <status status="PASS" start="2027-01-02T00:00:00.000000" elapsed="0.500000"/>
    </test>
    <test id="s1-t2" name="Cenario 2">
      <status status="PASS" start="2027-01-02T00:00:00.500000" elapsed="0.750000"/>
    </test>
    <status status="PASS" start="2027-01-02T00:00:00.000000" elapsed="1.250000"/>
  </suite>
</robot>
"""


def test_gerar_index_html_consolida_suites_planilhas_e_screenshots(tmp_path: Path):
    suite_dir = tmp_path / "web"
    shot_dir = suite_dir / "browser" / "screenshot"
    shot_dir.mkdir(parents=True)

    (suite_dir / "output.xml").write_text(OUTPUT_XML_MINIMO, encoding="utf-8")
    (suite_dir / "report.html").write_text("<html>report</html>", encoding="utf-8")
    (suite_dir / "log.html").write_text("<html>log</html>", encoding="utf-8")
    (shot_dir / "evidencia_login_1.png").write_bytes(b"fake-png")
    (tmp_path / "massa_checkout_resultado_prerun.xlsx").write_bytes(b"fake-xlsx")

    # Arquivos dentro de pabot_results devem ser ignorados
    pabot_dir = suite_dir / "pabot_results" / "0"
    pabot_dir.mkdir(parents=True)
    (pabot_dir / "output.xml").write_text(OUTPUT_XML_MINIMO, encoding="utf-8")
    (pabot_dir / "ignorar.png").write_bytes(b"fake-png")

    index_path = pages.gerar_index_html(
        tmp_path,
        commit_sha="abcdef1234567890",
        run_url="https://github.com/sthefanyricardo/robot-test-template/actions/runs/999",
    )

    assert index_path.exists()
    assert (tmp_path / ".nojekyll").exists()

    html_content = index_path.read_text(encoding="utf-8")
    assert "Api Suite Demo" in html_content
    assert "web/report.html" in html_content
    assert "web/log.html" in html_content
    assert "web/browser/screenshot/evidencia_login_1.png" in html_content
    assert "massa_checkout_resultado_prerun.xlsx" in html_content
    assert "abcdef1" in html_content
    assert "ignorar.png" not in html_content
    assert "Status: PASS" in html_content
