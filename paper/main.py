"""data/*/out.json から 1ディレクトリ1ページ(B5)の Typst ソース paper.typ を生成する。

out.json の構造: セクション > 文ペア > [英語, 日本語]
  セクション0: 記事本文(先頭はタイトル)
  セクション1以降: 例文・ディスカッション等
各ページは文字サイズを二分探索で調整し、必ず1ページに収める。
"""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OUT = HERE / "paper.typ"

SECTION_LABELS = ["", "Key Sentences", "Discussion", "Discussion"]


def s(text: str) -> str:
    """Python文字列を Typst の文字列リテラルにする"""
    out = []
    for ch in text:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\u{{{ord(ch):x}}}")
        else:
            out.append(ch)
    return '"' + "".join(out) + '"'


PREAMBLE = r"""
#set page(paper: "iso-b5", margin: (x: 12mm, top: 11mm, bottom: 11mm))
#set text(font: ("Noto Sans JP", "Yu Gothic"), lang: "en")
#set par(justify: false)

#let render(date, sections, sz) = {
  set text(size: sz)
  set par(leading: 0.45em, spacing: 0.45em)
  let title = sections.at(0).at(0)
  text(size: sz * 0.8, fill: luma(90))[#date]
  v(0.1em)
  block(below: 0.6em)[
    #text(size: sz * 1.5, weight: "bold")[#title.at(0)] \
    #text(size: sz * 1.1, weight: "bold", fill: luma(60))[#title.at(1)]
  ]
  for (i, sec) in sections.enumerate() {
    let pairs = if i == 0 { sec.slice(1) } else { sec }
    if i > 0 {
      let label = labels.at(i, default: "")
      v(0.4em)
      line(length: 100%, stroke: 0.4pt + luma(160))
      if label != "" {
        block(below: 0.4em, text(size: sz * 0.9, weight: "bold", fill: luma(80))[#label])
      }
    }
    for (k, p) in pairs.enumerate() {
      block(breakable: false, below: 0.55em)[
        #if i > 0 [#text(fill: luma(120))[#(k + 1).] ]#p.at(0) \
        #text(size: sz * 0.82, fill: luma(80))[#p.at(1)]
      ]
    }
  }
}

// 本文が1ページの高さに収まる最大の文字サイズを二分探索で求める
#let fit(date, sections) = layout(size => {
  let lo = 5.0
  let hi = 13.0
  for _ in range(9) {
    let mid = (lo + hi) / 2
    let h = measure(block(width: size.width, render(date, sections, mid * 1pt))).height
    if h <= size.height { lo = mid } else { hi = mid }
  }
  render(date, sections, lo * 1pt)
})
"""


def main() -> None:
    dirs = sorted(d for d in DATA.iterdir() if (d / "out.json").is_file())
    lines = ["#let labels = (" + ", ".join(s(l) for l in SECTION_LABELS) + ",)", PREAMBLE]
    for n, d in enumerate(dirs):
        article = json.loads((d / "out.json").read_text(encoding="utf-8"))
        date = d.name.split("_", 1)[0]
        if len(date) == 8 and date.isdigit():
            date = f"{date[:4]}/{date[4:6]}/{date[6:]}"
        secs = ", ".join(
            "(" + "".join(f"({s(en)}, {s(ja)}), " for en, ja in sec) + ")"
            for sec in article
        )
        if n > 0:
            lines.append("#pagebreak()")
        lines.append(f"#fit({s(date)}, ({secs},))")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(dirs)} pages -> {OUT}")


if __name__ == "__main__":
    main()
