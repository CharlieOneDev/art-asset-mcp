"""Deterministic lexical relevance, not visual quality or semantic understanding."""

import re

from .models import Asset, Filters

SYNONYMS = {
    "木地板": "wood floor",
    "胡桃木": "walnut wood",
    "深色": "dark",
    "细腻": "fine",
    "灰泥": "plaster",
    "室内": "indoor interior",
    "墙面": "wall",
    "针织": "knitted fabric",
    "织物": "fabric",
    "材质": "texture",
    "现代": "modern",
    "木质": "wood",
    "床头柜": "bedside nightstand",
    "装饰": "decoration decor",
    "温馨": "cozy",
    "女性": "female woman",
    "角色": "character",
    "绑定": "rigged",
    "暖色": "warm",
    "暖光": "warm",
    "地板": "floor",
    "模型": "model",
    "木纹": "wood",
    "沙发": "sofa couch",
    "wooden": "wood",
    "knitted": "knit fabric",
    "nightstand": "bedside",
    "plaster": "plaster stucco",
    "couch": "sofa",
    "woman": "female",
}
STOP = {
    "a",
    "an",
    "the",
    "with",
    "for",
    "and",
    "of",
    "pbr",
    "hdri",
    "high",
    "quality",
    "realistic",
    "stylized",
    "material",
    "texture",
    "model",
    "3d",
}


def tokens(query):
    q = query.casefold()
    chinese = [k for k in SYNONYMS if re.search("[\u4e00-\u9fff]", k)]
    q = re.sub("|".join(sorted(chinese, key=len, reverse=True)), lambda m: " " + SYNONYMS[m[0]] + " ", q)
    for k, v in SYNONYMS.items():
        if k not in chinese:
            q = re.sub(r"\b" + k + r"\b", v, q)
    return list(dict.fromkeys(t for t in re.findall(r"[a-z0-9]+|[\u4e00-\u9fff]+", q) if t not in STOP))[:40]


def relevance(a: Asset, query):
    terms = tokens(query)
    hay = " ".join(
        [
            a.asset_id,
            a.name or "",
            a.description or "",
            " ".join(a.tags or []),
            " ".join(a.categories or []),
            str(a.attributes or {}),
        ]
    ).casefold()
    matched = [t for t in terms if re.search(r"\b" + re.escape(t) + r"\b", hay.replace("_", " "))]
    return {
        "score": round(100 * len(matched) / len(terms), 2) if terms else 0,
        "matched_terms": matched,
        "query_terms": terms,
        "method": "fraction of expanded query tokens present in provider metadata; not visual quality",
    }


def conditions(a: Asset, f: Filters):
    states = {}

    def check(key, actual, wanted, predicate=lambda x, y: x == y):
        if wanted is not None:
            states[key] = (
                "unknown" if actual is None else ("match" if predicate(actual, wanted) else "mismatch")
            )

    check("asset_type", a.asset_type, f.asset_type)
    check("license", a.license, f.license, lambda a, b: a.casefold() == b.casefold())
    check("downloadable", a.downloadable, f.downloadable)
    check("rigged", a.rigged, f.rigged)
    check("animated", a.animated, f.animated)
    check("max_polygons", a.polygon_count, f.max_polygons, lambda a, b: a <= b)
    check("min_resolution", a.texture_resolution, f.min_resolution, lambda a, b: max(a, default=0) >= b)
    if f.formats:
        check(
            "formats",
            a.available_formats,
            f.formats,
            lambda a, b: all(t.casefold() in [x.casefold() for x in a] for t in b),
        )
    if f.tags:
        check("tags", a.tags, f.tags, lambda a, b: all(t.casefold() in [x.casefold() for x in a] for t in b))
    if f.categories:
        check(
            "categories",
            a.categories,
            f.categories,
            lambda a, b: all(
                any(t.casefold() == x.casefold() or x.casefold().startswith(t.casefold() + "/") for x in a)
                for t in b
            ),
        )
    for key, value in f.attributes.items():
        actual = (a.attributes or {}).get(key)
        check(
            "attribute:" + key,
            actual,
            value,
            lambda a, b: b.casefold() in [str(x).casefold() for x in (a if isinstance(a, list) else [a])],
        )
    match_count = list(states.values()).count("match")
    return {
        "conditions": states,
        "technical_score": round(100 * match_count / len(states), 2) if states else None,
        "score_explanation": "equal weight per requested condition; unknown and mismatch earn zero; no visual-quality score",
        "eligible": all(v == "match" or (v == "unknown" and f.include_unknown) for v in states.values()),
    }
