"""Runs the scripts on a small test site. Needs a browser."""
import functools
import json
import re
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from PIL import Image

ROOT = Path(__file__).parents[1]
SKILL = ROOT / "skills/recreate-website"
sys.path.insert(0, str(SKILL / "scripts"))
from capture import blocked, capture, summary  # noqa: E402
from compare import compare, similarity  # noqa: E402

FIXTURE = Path(__file__).parent / "fixture"


@pytest.fixture(scope="module")
def site(tmp_path_factory):
    folder = tmp_path_factory.mktemp("site")
    page = (FIXTURE / "index.html").read_text()
    (folder / "index.html").write_text(page)
    (folder / "login.html").write_text("<title>Sign in</title><h1>Sign in</h1><form><input type=email><input type=password><input name=cvc></form>")
    (folder / "late.html").write_text("<title>App</title><div id=root></div><script>setTimeout(()=>{root.innerHTML='<section style=height:500px><h1>Late</h1></section><section style=height:300px>two</section>'},1500)</script>")
    (folder / "empty.html").write_text("<title>Nothing</title>")
    (folder / "one.html").write_text("<title>One</title><header style='position:sticky;top:0;height:0'><nav style='height:50px'>Menu</nav></header><main><section style='height:300px'>Only one</section></main>")
    (folder / "wide.html").write_text(page.replace("<footer>", "<footer style='width:900px'>"))
    (folder / "cards.html").write_text(page.replace("repeat(3,1fr)", "1fr"))
    (folder / "longer.html").write_text(page.replace("</footer>", "</footer><div style='height:900px;background:#123'>more</div>"))
    (folder / "worse.html").write_text(page.replace("repeat(3,1fr)", "1fr").replace("padding:110px 40px", "padding:10px"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(SimpleHTTPRequestHandler, directory=str(folder)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture(scope="module")
def captured(site, tmp_path_factory):
    out = tmp_path_factory.mktemp("capture")
    return capture(site, out), out


def test_measures_the_design(captured):
    r, out = captured
    d = r["screens"]["desktop"]
    assert [s["tag"] for s in d["sections"]] == ["header", "section", "section", "section", "footer"]
    assert [s["columns"] for s in d["sections"]][1:4] == [1, 3, 2]
    assert d["body"]["background"] == "#fbf7ef" and d["breakpoints"] == ["760px"]
    assert d["sections"][1]["background"].startswith("#")            # written as oklch() in the page
    assert d["sections"][0]["sticky"] and d["shapes"]["max_widths"][0]["value"] == "1120px"
    assert [s["columns"] for s in r["screens"]["phone"]["sections"]][-3:-1] == [1, 1]
    assert Image.open(out / "phone.png").width == 390
    assert "Learn to surf" in summary(r)


def test_same_page_matches_and_changed_page_does_not(site, captured, tmp_path):
    same = compare(captured[1], site, tmp_path / "a")
    worse = compare(captured[1], site + "/worse.html", tmp_path / "b")
    assert same["desktop"]["layout_match"] > 0.99
    assert worse["desktop"]["layout_match"] < 0.75
    assert (tmp_path / "a/desktop.png").exists()


def test_report_says_where_the_difference_starts(site, captured, tmp_path):
    assert all(x["different"] == [] for x in compare(captured[1], site, tmp_path / "same").values())
    # the cards are under each other now, so everything below them moves too
    cards = compare(captured[1], site + "/cards.html", tmp_path / "cards")["desktop"]["different"]
    assert cards[0]["starts_in"] == "section 'Beginner'" and 300 < cards[0]["from_y"] < 700
    longer = compare(captured[1], site + "/longer.html", tmp_path / "longer")["desktop"]["different"]
    assert longer[-1]["to_y"] > captured[0]["screens"]["desktop"]["page_height"] and longer[0]["from_y"] > 1000


def test_too_wide_on_the_phone_is_found(site, captured, tmp_path):
    r = compare(captured[1], site + "/wide.html", tmp_path)
    assert r["phone"]["sideways_scroll"] and not r["desktop"]["sideways_scroll"]


def test_login_and_payment_fields_are_reported(site, tmp_path):
    r = capture(site + "/login.html", tmp_path)
    assert r["sensitive_forms"] == ["password", "payment"] and "STOP AND READ" in summary(r)


def test_app_that_draws_late_is_captured(site, tmp_path):
    d = capture(site + "/late.html", tmp_path)["screens"]["desktop"]
    assert [s["headings"][0]["text"] for s in d["sections"] if s["headings"]] == ["Late"] and len(d["sections"]) == 2


def test_empty_page_stops(site, tmp_path):
    with pytest.raises(SystemExit, match="stayed empty"):
        capture(site + "/empty.html", tmp_path)


def test_floating_menu_and_single_section_are_found(site, tmp_path):
    d = capture(site + "/one.html", tmp_path)["screens"]["desktop"]
    assert [s["tag"] for s in d["sections"]] == ["nav", "section"]


def test_content_width_inside_a_full_band(captured):
    cards = captured[0]["screens"]["desktop"]["sections"][2]
    assert cards["box"]["w"] == 1120 and 950 < cards["content"]["width"] < 1040


def test_error_page_stops(site, tmp_path):
    with pytest.raises(SystemExit, match="error 404"):
        capture(site + "/nothing.html", tmp_path)


def test_unreachable_site_gives_a_clear_message(tmp_path):
    with pytest.raises(SystemExit, match="could not open"):
        capture("http://127.0.0.1:1/", tmp_path)


@pytest.mark.parametrize("url", ["file:///etc/passwd", "example.com", "javascript:alert(1)"])
def test_only_web_addresses(url, tmp_path):
    with pytest.raises(SystemExit):
        capture(url, tmp_path)


def test_bot_check_is_recognised():
    assert blocked(200, "Just a moment...", 12) and not blocked(200, "Just a moment to relax", 900)


def test_missing_half_of_the_page_costs_points():
    a = Image.effect_noise((360, 800), 80)
    assert similarity(a, a) > 0.99 > similarity(a, a.crop((0, 0, 360, 400))) + 0.3


# --- the skill itself
def test_skill_file_is_valid():
    text = (SKILL / "SKILL.md").read_text()
    head = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
    assert head[1] == "recreate-website" and len(head[2]) <= 1024 and not re.search("[<>]", head[2])
    for ref in re.findall(r"`((?:references|scripts)/[\w.-]+)`", text):
        assert (SKILL / ref).exists(), ref


def test_versions_agree():
    v = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]
    assert f"## {v}" in (ROOT / "CHANGELOG.md").read_text()


def test_directory_edition_has_no_scripts_and_the_same_version():
    folder = ROOT / "directory-edition"
    assert {f.suffix for f in folder.rglob("*") if f.is_file()} <= {".md", ".json", ".png", ""}
    text = "\n".join(f.read_text() for f in folder.rglob("*.md"))
    assert not re.search(r"capture\.py|compare\.py|design\.json|pip install", text)
    skill = folder / "skills/recreate-website"
    for ref in re.findall(r"`(references/[\w.-]+)`", (skill / "SKILL.md").read_text()):
        assert (skill / ref).exists(), ref
    versions = {json.loads((p / ".claude-plugin/plugin.json").read_text())["version"] for p in (ROOT, folder)}
    assert len(versions) == 1
