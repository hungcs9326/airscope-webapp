"""Ingest, retrieve, gate and render the campus-rain LLM Wiki. No API key needed."""

from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
MINIMUM = 5
RETRY_LIMIT = 2


class GateError(ValueError):
    def __init__(self, gate, back, reason):
        super().__init__(f"{gate}：{reason}（退回 {back}）")
        self.gate, self.back, self.reason = gate, back, reason


def require(condition, gate, back, reason):
    if not condition:
        raise GateError(gate, back, reason)


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def encoded(data):
    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def sync(files, check=False):
    for name, body in files.items():
        file = ROOT / name
        data = body.encode("utf-8")
        if file.is_file() and file.read_bytes() == data:
            continue
        require(not check, "生成檔檢查", "對應渲染", f"{name} 缺失或不同步")
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)


def intake(raw, knowledge):
    gate, back = "匯入證據檢查", "取得來源／證據卡"
    source_map, excerpts, seen_urls = {}, {}, set()
    for source in raw:
        ident = source["id"]
        url = urlsplit(source["url"])
        require(re.fullmatch(r"S\d{2}", ident) and ident not in source_map, gate, back, f"來源編號無效或重複：{ident}")
        require(url.scheme == "https" and url.hostname and not url.username and not url.password and source["url"] not in seen_urls, gate, back, f"{ident} 網址無效或重複")
        require(all(source[k].strip() for k in ("title", "publisher", "accessed", "retrieval")), gate, back, f"{ident} 缺書目")
        require(source["excerpts"], gate, back, f"{ident} 沒有原文片段，不能只匯入網址")
        require(sum(len(ex["quote"].split()) for ex in source["excerpts"]) <= 25, gate, back, f"{ident} 摘錄超出 25 字詞上限")
        seen_urls.add(source["url"])
        for ex in source["excerpts"]:
            key = f"{ident}:{ex['id']}"
            require(re.fullmatch(r"[A-Z]", ex["id"]) and key not in excerpts and ex["quote"].strip() and ex["locator"].strip(), gate, back, f"{key} 缺位置、原文或編號重複")
            excerpts[key] = True
        source_map[ident] = source

    require(len(source_map) >= MINIMUM, gate, back, f"至少需有 {MINIMUM} 篇已讀來源")
    summaries = {s["id"]: s for s in knowledge["intake"]}
    require(len(summaries) == len(knowledge["intake"]) and set(summaries) == set(source_map), gate, back, "每個原始來源必須有唯一整理頁")

    def valid_refs(refs):
        return bool(refs) and len(refs) == len(set(refs)) and all(ref in excerpts for ref in refs)

    for ident, summary in summaries.items():
        refs = summary["evidence"]
        require(summary["summary"].strip() and summary["limits"].strip() and valid_refs(refs) and all(ref.startswith(ident + ":") for ref in refs), gate, back, f"{ident} 摘要缺引用或適用限制")

    concepts, claims = {}, set()
    for concept in knowledge["concepts"]:
        ident = concept["id"]
        require(re.fullmatch(r"K\d{2}", ident) and ident not in concepts, gate, back, f"概念編號無效或重複：{ident}")
        require(all(concept[k].strip() for k in ("title", "summary", "limits")) and concept["claims"] and concept["tags"], gate, back, f"{ident} 概念卡未完成")
        concepts[ident] = concept
        for claim in concept["claims"]:
            key = claim["id"]
            require(re.fullmatch(re.escape(ident) + r"\.\d+", key) and key not in claims and claim["text"].strip(), gate, back, f"{key} 主張編號或文字無效")
            require(claim["kind"] in {"source", "derived"} and valid_refs(claim["evidence"]), gate, back, f"{key} 主張缺有效證據")
            claims.add(key)

    for ident, concept in concepts.items():
        links = concept["related"]
        require(bool(links) and ident not in links and len(set(links)) == len(links) and set(links) <= concepts.keys(), gate, back, f"{ident} 的延伸連結有缺漏")
    referenced = {ref.split(":")[0] for concept in concepts.values() for claim in concept["claims"] for ref in claim["evidence"]}
    require(referenced == set(source_map), gate, back, "存在沒有被任何概念使用的來源")

    sources = [{**source, "summary": summaries[ident]["summary"], "limits": summaries[ident]["limits"],
                "concepts": [c["id"] for c in concepts.values() if any(ref.startswith(ident + ":") for claim in c["claims"] for ref in claim["evidence"])]}
               for ident, source in source_map.items()]
    return {"sources": sources, "concepts": list(concepts.values())}


def markdown_files(wiki):
    files = {"wiki/index.json": encoded(wiki)}
    index = ["# 校園雨水路徑｜LLM Wiki", "", "讀者可以從概念找到來源，也可以從來源反查相關概念。", "", "## 概念"]
    for c in wiki["concepts"]:
        ident = c["id"]
        index.append(f"- [{ident} {c['title']}](concepts/{ident}.md)：{c['summary']}")
        s = [f"# {ident} {c['title']}", "", c["summary"], "", "## 可引用主張", ""]
        for claim in c["claims"]:
            citations = []
            for ref in claim["evidence"]:
                source, ex = ref.split(":")
                citations.append(f"[{ref}](../sources/{source}.md#{source.lower()}-{ex.lower()})")
            kind = "原文轉述" if claim["kind"] == "source" else "教學推導"
            s.append(f"- **{claim['id']}｜{kind}**：{claim['text']}（{'、'.join(citations)}）")
        s += ["", "## 適用限制", "", c["limits"], "", "## 延伸概念", ""]
        s += [f"- [{other}]({other}.md)" for other in c["related"]]
        s += ["", "[回索引](../index.md)", ""]
        files[f"wiki/concepts/{ident}.md"] = "\n".join(s)
    index += ["", "## 匯入的來源", ""]
    for source in wiki["sources"]:
        ident = source["id"]
        index.append(f"- [{ident} {source['title']}](sources/{ident}.md)")
        s = [f"# {ident} {source['title']}", "", f"{source['publisher']}｜查閱 {source['accessed']}", "",
             f"[官方原文]({source['url']}) · [原始資料集](../../raw/sources.json)", "", source["retrieval"], "",
             "## 摘要", "", source["summary"], "", "## 適用限制", "", source["limits"], "", "## 原文短摘"]
        for ex in source["excerpts"]:
            s += ["", f"### {ident}-{ex['id']}", "", ex["locator"], "", "> " + ex["quote"]]
        s += ["", "## 對應概念", "", "、".join(f"[{c}](../concepts/{c}.md)" for c in source["concepts"]), "", "[回索引](../index.md)", ""]
        files[f"wiki/sources/{ident}.md"] = "\n".join(s)
    index += ["", "[Ingest／Query／Lint 紀錄](log.md)", ""]
    files["wiki/index.md"] = "\n".join(index)
    return files


def retrieve(wiki, outline):
    gate, back = "大綱覆蓋檢查", "Wiki 查詢／大綱"
    entries = {c["id"]: c for c in wiki["concepts"]}
    steps = []
    selected = set()
    for item in outline:
        terms = item["query"].split()
        def score(concept):
            return sum(4 * (term in concept["tags"]) + 2 * (term in concept["title"]) + (term in concept["summary"]) for term in terms)
        ranks = sorted(((score(c), c["id"]) for c in entries.values()), key=lambda x: (-x[0], x[1]))
        require(bool(terms) and bool(ranks) and ranks[0][0] > 0 and ranks[0][1] == item["expect"], gate, back, f"「{item['query']}」未命中預期概念 {item['expect']}")
        winner = ranks[0][1]
        steps.append({"query": item["query"], "selected": winner, "score": ranks[0][0], "wiki_path": f"wiki/concepts/{winner}.md"})
        selected.add(winner)
    require(selected == set(entries), gate, back, "大綱漏掉概念：" + ", ".join(sorted(set(entries) - selected)))
    chosen = [entry for entry in entries.values() if entry["id"] in selected]
    packet = {"queries": steps, "claims": {fact["id"]: fact for c in chosen for fact in c["claims"]}}
    return packet


def check_lesson(lesson, packet, wiki):
    gate, back = "逐頁稿檢查", "該頁逐頁稿"
    approved = packet["claims"]
    require(8 <= len(lesson["slides"]) <= 15, gate, back, "教學簡報需 8–15 頁")
    seen, eligible = set(), set()
    examples = []
    for slide in lesson["slides"]:
        ident = slide["id"]
        require(re.fullmatch(r"[a-z0-9-]+", ident) and ident not in seen, gate, back, f"頁名重複或無效：{ident}")
        seen.add(ident)
        refs = slide["claims"]
        require(refs and all(ref in approved for ref in refs), gate, back, f"{ident} 沒有已查詢的 Wiki 主張")
        require(slide["title"].strip() and slide["lead"].strip(), gate, back, f"{ident} 缺標題或情境")
        eligible.update(refs)
        if slide["visual"] in {"volume", "quiz"}:
            example = slide.get("example", {})
            require(example.get("quantity") == "rainfall" and "K01.2" in refs and "K01.3" in refs, gate, back, f"{ident}：面積×雨深只能標為降雨總體積")
            try:
                values = [Decimal(str(example[key])) for key in ("depth_mm", "area_m2", "liters")]
            except (InvalidOperation, KeyError):
                raise GateError(gate, back, f"{ident}：例題缺有效數值") from None
            depth, area, liters = values
            require(all(value.is_finite() and value > 0 for value in values) and depth * area == liters, gate, back, f"{ident}：例題數值未通過 mm × m² = L 核算")
            examples.append({"slide": ident, **example})
        else:
            require("example" not in slide, gate, back, f"{ident}：教學數值必須使用指定例題版型")
    expected = {item["id"] for item in wiki["concepts"]}
    require({ref.split(".")[0] for ref in eligible} == expected, "大綱覆蓋檢查", "Wiki 查詢／大綱", "逐頁稿未使用所有大綱概念")
    sources = sorted({ref.split(":")[0] for used in eligible for ref in approved[used]["evidence"]})
    return {"slides": len(seen), "cited_claims": len(eligible), "sources_cited_by_slides": sources, "verified_examples": examples}


def make_report(wiki, packet, plan):
    return {"status":"pass", "sources_ingested":len(wiki["sources"]), "evidence_excerpts":sum(len(s["excerpts"]) for s in wiki["sources"]),
            "concept_pages":len(wiki["concepts"]), "wiki_claims":len(packet["claims"]), "outline_matches":len(packet["queries"]),
            "repair_limit_per_issue":RETRY_LIMIT, **plan}


def probes(raw, knowledge, wiki, packet, lesson):
    # Intentional mutations on copies; never write defective evidence or a defective deck.
    results = []
    def run(name, gate, step):
        try:
            step()
        except GateError as error:
            if error.gate != gate:
                raise
            results.append({"case": name, "status":"rejected", "gate":error.gate, "return_to":error.back, "reason":error.reason})
        else:
            raise RuntimeError(f"未攔截測試：{name}")
    missing = copy.deepcopy(raw)
    missing[1]["excerpts"] = []
    run("只給網址，沒有原文", "匯入證據檢查", lambda: intake(missing, knowledge))
    run("大綱缺少雨水花園", "大綱覆蓋檢查", lambda: retrieve(wiki, lesson["outline"][:-1]))
    wrong = copy.deepcopy(lesson)
    next(slide for slide in wrong["slides"] if slide["id"] == "volume")["example"]["quantity"] = "runoff"
    run("把 2,000 L 標成逕流", "逐頁稿檢查", lambda: check_lesson(wrong, packet, wiki))
    wrong = copy.deepcopy(lesson)
    next(slide for slide in wrong["slides"] if slide["id"] == "quiz")["example"]["liters"] = 60
    run("15 × 40 寫成 60 L", "逐頁稿檢查", lambda: check_lesson(wrong, packet, wiki))
    check_lesson(lesson, packet, wiki)
    return {"kind":"有意在複本引入錯誤的回歸試跑，非真實來源失敗次數。", "cases":results, "original_lesson_recheck":"pass"}


def main():
    from render import pages, check_links

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["ingest", "query", "build", "check", "probe"])
    command = p.parse_args().stage
    try:
        raw, knowledge = read_json("raw/sources.json"), read_json("knowledge/wiki.json")
        wiki = intake(raw, knowledge)
        if command in {"ingest", "build", "check"}:
            sync(markdown_files(wiki), check=command == "check")
            print(f"匯入證據檢查通過：{len(wiki['sources'])} 篇來源、{len(wiki['concepts'])} 篇概念卡")
        if command == "ingest":
            return
        checked_wiki = read_json("wiki/index.json")
        require(checked_wiki == wiki, "匯入證據檢查", "重跑 ingest", "已保存的 Wiki 已過期")
        lesson = read_json("knowledge/lesson.json")
        packet = retrieve(checked_wiki, lesson["outline"])
        print("大綱覆蓋通過：" + "、".join(f"{row['query']} → {row['selected']}" for row in packet["queries"]))
        if command == "query":
            sync({"reports/query.json": encoded(packet)})
            return
        plan = check_lesson(lesson, packet, checked_wiki)
        print(f"逐頁稿檢查通過：{plan['slides']} 頁、{len(plan['verified_examples'])} 題換算")
        if command == "probe":
            report = probes(raw, knowledge, checked_wiki, packet, lesson)
            sync({"reports/regressions.json": encoded(report)})
            for item in report["cases"]:
                print(f"攔截：{item['case']} / {item['gate']} / {item['return_to']}")
            print("原始稿重跑通過")
            return
        run = make_report(checked_wiki, packet, plan)
        rendered = pages(ROOT, checked_wiki, packet, lesson, run)
        reports = {"reports/query.json": encoded(packet), "reports/build.json": encoded(run)}
        try:
            count = check_links(rendered, ROOT, pending=reports)
        except ValueError as error:
            raise GateError("渲染檢查", "對應頁面／版型", str(error)) from None
        sync({**rendered, **reports}, check=command == "check")
        print(f"HTML 與相對連結檢查通過：{len(rendered)} 份 HTML、{count} 個本站連結")
    except (GateError, OSError, KeyError, ValueError) as error:
        p.exit(1, f"{error}。最多再修 {RETRY_LIMIT} 輪；證據仍不足時停止。\n")


if __name__ == "__main__":
    main()
