"""Build the fieldbook from JSON using only the Python standard library."""

import argparse
import html
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
CATEGORIES = {
    "air": ("空氣品質", "air-sensor.svg", "光線被懸浮微粒散射，水分可能影響感測結果的示意"),
    "hydrology": ("水文", "rain-roof.svg", "降雨落到屋頂後沿集水管流入水槽的示意"),
    "water": ("水處理", "water-jars.svg", "三杯水樣的混凝沉澱比較示意，非實驗照片"),
}
SECTIONS = (
    ("question", "現場問題"), ("concepts", "先懂這些觀念"), ("steps", "三步驟"),
    ("example", "教學案例"), ("limits", "適用限制"), ("quiz", "自我檢查"), ("sources", "資料來源"),
)
REQUIRED = {
    "slug", "order", "category", "minutes", "title", "summary", "question",
    "concepts", "steps", "example", "limits", "quiz", "sources",
}
GENERATED = "<!-- 此頁由 scripts/build.py 生成；修改內容請編輯 content/notes/。 -->\n"


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def text(value, field):
    expect(isinstance(value, str) and bool(value.strip()), f"{field} 必須是非空文字")


def fields(value, names, field):
    expect(isinstance(value, dict) and set(value) == set(names), f"{field} 欄位應為 {', '.join(names)}")


def text_list(value, field, minimum, maximum=None):
    expect(isinstance(value, list) and len(value) >= minimum and (maximum is None or len(value) <= maximum), f"{field} 筆數不符")
    for item in value:
        text(item, field)


def validate(note, path):
    expect(isinstance(note, dict) and REQUIRED <= set(note) <= REQUIRED | {"tool"}, "缺少必要欄位或有未定義欄位")
    for key in ("slug", "category", "title", "summary", "question"):
        text(note[key], key)
    expect(bool(SLUG.fullmatch(note["slug"])) and note["slug"] == path.stem, "slug 與檔名須一致，且使用小寫英文、數字、連字號")
    expect(note["category"] in CATEGORIES, "category 必須是 air、hydrology 或 water")
    expect(type(note["order"]) is int and note["order"] > 0, "order 必須是正整數")
    expect(type(note["minutes"]) is int and 1 <= note["minutes"] <= 15, "minutes 必須是 1–15 的整數")
    expect(isinstance(note["concepts"], list) and 2 <= len(note["concepts"]) <= 3, "concepts 需 2–3 個")
    for item in note["concepts"]:
        fields(item, ("title", "text"), "concepts")
        for key in item:
            text(item[key], key)
    text_list(note["steps"], "steps", 3, 3)
    text_list(note["limits"], "limits", 1, 3)
    example = note["example"]
    fields(example, ("title", "text", "columns", "rows", "takeaway"), "example")
    for key in ("title", "text", "takeaway"):
        text(example[key], f"example.{key}")
    text_list(example["columns"], "example.columns", 2)
    expect(isinstance(example["rows"], list) and bool(example["rows"]), "example.rows 至少一列")
    for row in example["rows"]:
        text_list(row, "example.rows", len(example["columns"]), len(example["columns"]))
    fields(note["quiz"], ("question", "answer"), "quiz")
    for key, value in note["quiz"].items():
        text(value, key)
    expect(isinstance(note["sources"], list) and bool(note["sources"]), "sources 至少一筆")
    for source in note["sources"]:
        fields(source, ("title", "url", "detail"), "sources")
        for key, value in source.items():
            text(value, key)
        url = urlsplit(source["url"])
        expect(url.scheme == "https" and url.hostname and not url.username and not url.password, "引用網址須是 HTTPS")
    if "tool" in note:
        expect(note["tool"] == "rain-volume" and note["slug"] == "roof-rainfall", "rain-volume 僅用於 roof-rainfall")


def load_notes():
    notes, order_numbers = [], set()
    for path in sorted((ROOT / "content/notes").glob("*.json")):
        try:
            note = json.loads(path.read_text(encoding="utf-8"))
            validate(note, path)
            expect(note["order"] not in order_numbers, "order 重複")
        except (ValueError, OSError) as error:
            raise ValueError(f"{path.relative_to(ROOT)}：{error}") from error
        order_numbers.add(note["order"])
        notes.append(note)
    expect(bool(notes), "缺少 content/notes 的筆記")
    return sorted(notes, key=lambda note: note["order"])


def e(value):
    return html.escape(str(value), quote=True)


def template(name, **values):
    return Template((ROOT / "templates" / name).read_text(encoding="utf-8")).substitute(values)


def list_items(values):
    return "".join(f"<li>{e(value)}</li>" for value in values)


def wrap(title, description, root, main):
    page = template("layout.html", title=e(title), description=e(description), root=root, main=main)
    return page.replace("<!doctype html>\n", "<!doctype html>\n" + GENERATED, 1)


def home(notes):
    choices = [("all", "全部"), *[(key, value[0]) for key, value in CATEGORIES.items() if any(note["category"] == key for note in notes)]]
    filters = "".join(
        f'<button type="button" data-category-filter="{key}" aria-pressed="{str(key == "all").lower()}">{caption}</button>'
        for key, caption in choices
    )
    cards = []
    for note in notes:
        category = note["category"]
        label = CATEGORIES[category][0]
        search = " ".join([note["title"], note["summary"], label, note["question"], *(item["title"] for item in note["concepts"])])
        cards.append(f'''<article class="note-card tone-{category}" data-note data-category="{category}" data-search="{e(search)}">
        <div class="card-top"><span class="badge">{label}</span><span class="note-numeral">NOTE {note['order']:02d}</span></div>
        <h3>{e(note['title'])}</h3><p>{e(note['summary'])}</p>
        <div class="card-action"><span class="reading-time">{note['minutes']} 分鐘</span><a href="notes/{note['slug']}/index.html" aria-label="閱讀：{e(note['title'])}">讀筆記 →</a></div>
      </article>''')
    main = template("home.html", filters=filters, count=len(notes), cards="\n".join(cards))
    return wrap("環工現場簿｜Environmental Fieldnotes", "從空氣、水文到水處理，讀懂環工數字背後的量測條件。", "", main)


def detail(note):
    label, illustration, alt = CATEGORIES[note["category"]]
    toc = "<ol>" + "".join(f'<li><a href="#{key}">{caption}</a></li>' for key, caption in SECTIONS) + "</ol>"
    concepts = "".join(f"<div><h3>{e(item['title'])}</h3><p>{e(item['text'])}</p></div>" for item in note["concepts"])
    example = note["example"]
    columns = "".join(f'<th scope="col">{e(column)}</th>' for column in example["columns"])
    rows = "".join("<tr>" + "".join(f"<td>{e(cell)}</td>" for cell in row) + "</tr>" for row in example["rows"])
    sources = "".join(f'<li><a href="{e(source["url"])}">{e(source["title"])} ↗</a><span>{e(source["detail"])}</span></li>' for source in note["sources"])
    main = template(
        "note.html", category=label, illustration=illustration, alt=e(alt),
        number=f"{note['order']:02d}", minutes=note["minutes"], title=e(note["title"]),
        summary=e(note["summary"]), toc=toc, question=e(note["question"]), concepts=concepts,
        steps=list_items(note["steps"]), example_title=e(example["title"]), example_text=e(example["text"]),
        table_head=columns, table_body=rows, takeaway=e(example["takeaway"]),
        tool=template("rain-tool.html") if note.get("tool") == "rain-volume" else "", limits=list_items(note["limits"]),
        quiz_question=e(note["quiz"]["question"]), quiz_answer=e(note["quiz"]["answer"]), sources=sources,
    )
    return wrap(f"{note['title']}｜環工現場簿", note["summary"], "../../", main)


class Page(HTMLParser):
    def __init__(self, markup):
        super().__init__(convert_charrefs=True)
        self.ids, self.links = set(), []
        self.headings = 0
        self.feed(markup)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if identifier := attrs.get("id"):
            expect(identifier not in self.ids, f"頁面 id 重複：{identifier}")
            self.ids.add(identifier)
        if tag == "h1":
            self.headings += 1
        self.links.extend(value for key, value in attrs.items() if key in ("href", "src") and value)


def validate_links(outputs):
    pages = {path: Page(markup) for path, markup in outputs.items()}
    for path, page in pages.items():
        expect(page.headings == 1 and "main" in page.ids, f"{path.relative_to(ROOT)} 應有單一 h1 與主要內容")
        for link in page.links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                expect(url.scheme == "https", f"外部連結須為 HTTPS：{link}")
                continue
            expect(not url.path.startswith("/"), f"須使用相對路徑：{link}")
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            expect(target.is_relative_to(ROOT) and (target in pages or target.is_file()), f"{path.relative_to(ROOT)} 的連結缺檔：{link}")
            if url.fragment and target in pages:
                expect(unquote(url.fragment) in pages[target].ids, f"找不到頁內錨點：{link}")
    return sum(len(page.links) for page in pages.values())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="只檢查是否能重現提交的 HTML，不寫入檔案")
    args = parser.parse_args()
    try:
        notes = load_notes()
        outputs = {ROOT / "index.html": home(notes)}
        outputs.update({ROOT / "notes" / note["slug"] / "index.html": detail(note) for note in notes})
        link_count = validate_links(outputs)
        stale = set((ROOT / "notes").glob("*/index.html")) - set(outputs)
        expect(not stale, "有已生成但無對應 JSON 的頁面：" + ", ".join(str(path.relative_to(ROOT)) for path in sorted(stale)))
        for path, markup in outputs.items():
            expected = markup.encode("utf-8")
            if args.check:
                expect(path.is_file() and path.read_bytes() == expected, f"{path.relative_to(ROOT)} 未同步；請先執行 python scripts/build.py")
            elif not path.exists() or path.read_bytes() != expected:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(expected)
        print(f"{'驗證通過' if args.check else '建置完成'}：{len(notes)} 篇筆記、{len(outputs)} 個 HTML、{link_count} 個連結項目。")
    except (ValueError, OSError, KeyError) as error:
        parser.exit(1, f"錯誤：{error}\n")


if __name__ == "__main__":
    main()
