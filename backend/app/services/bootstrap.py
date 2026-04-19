from __future__ import annotations

import json
import re
import sqlite3
from collections import defaultdict
from typing import Iterable

from app.core.database import fetch_all, fetch_value, read_schema_sql


BRAND_RULES: dict[str, tuple[str, ...]] = {
    "JOOCYEE": ("joocyee", "酵色"),
    "Judydoll": ("judydoll", "橘朵"),
    "Perfect Diary": ("perfect diary", "完美日记"),
    "Florasis": ("florasis", "花西子"),
    "INTO YOU": ("into you",),
    "Colorkey": ("colorkey", "珂拉琪"),
    "Canmake": ("canmake",),
    "3CE": ("3ce",),
    "Girlcult": ("girlcult", "怪美莉"),
    "Flower Knows": ("flower knows", "花知晓"),
    "Kaleidos": ("kaleidos", "万花镜"),
    "M·A·C": ("m·a·c", "mac", "魅可"),
    "NARS": ("nars",),
    "Dior": ("dior", "迪奥"),
    "YSL": ("ysl", "圣罗兰"),
    "Givenchy": ("givenchy", "纪梵希"),
    "CLIO": ("clio", "珂莱欧"),
    "rom&nd": ("romand", "rom&nd"),
    "Bobbi Brown": ("bobbi brown", "芭比波朗"),
    "Maybelline": ("maybelline", "美宝莲"),
    "Lancome": ("lancome", "兰蔻"),
    "Estee Lauder": ("estee lauder", "雅诗兰黛"),
    "Rare Beauty": ("rare beauty",),
    "Fenty Beauty": ("fenty beauty", "fenty"),
    "毛戈平": ("毛戈平", "maogeping"),
}

CATEGORY_RULES: dict[str, tuple[str, ...]] = {
    "眼妆": ("眼影", "眼妆", "眼线", "卧蚕", "烟熏妆", "眼部打底"),
    "唇妆": ("口红", "唇釉", "唇泥", "唇蜜", "唇膏", "唇妆"),
    "底妆": ("粉底", "气垫", "底妆", "散粉", "粉饼", "定妆", "遮瑕"),
    "面部修饰": ("腮红", "高光", "修容", "阴影", "面中提亮"),
    "眉部": ("眉毛", "眉笔", "眉粉", "染眉"),
    "睫毛": ("睫毛", "假睫毛", "睫毛膏", "接睫毛"),
    "护肤": ("护肤", "面霜", "精华", "水乳", "防晒", "面膜", "洁面"),
    "妆容风格": ("妆容", "复古妆", "旗袍妆", "新中式", "欧美妆", "泰妆", "韩妆", "纯欲"),
}

EFFECT_RULES: dict[str, tuple[str, ...]] = {
    "显白": ("显白", "提亮肤色"),
    "持妆": ("持妆", "持久", "不脱妆"),
    "自然": ("自然", "日常", "通勤"),
    "放大双眼": ("放大双眼", "放大眼睛", "眼型放大"),
    "减龄": ("减龄", "幼态"),
    "高级感": ("高级感", "氛围感", "精致"),
    "裸感清透": ("裸妆", "清透", "通透"),
    "遮瑕": ("遮瑕", "遮黑眼圈", "隐形毛孔"),
    "卷翘纤长": ("卷翘", "纤长"),
    "服帖细腻": ("服帖", "细腻", "不浮粉", "不卡粉"),
}

SKIN_TYPE_RULES: dict[str, tuple[str, ...]] = {
    "干皮": ("干皮", "沙漠皮"),
    "油皮": ("油皮",),
    "混油": ("混油", "混合偏油"),
    "混干": ("混干", "混合偏干"),
    "敏感肌": ("敏感肌", "敏肌"),
    "中性皮": ("中性皮",),
}

SKIN_ISSUE_RULES: dict[str, tuple[str, ...]] = {
    "暗沉": ("暗沉", "发黄"),
    "黑眼圈": ("黑眼圈",),
    "痘痘": ("痘痘", "痘肌"),
    "闭口": ("闭口",),
    "毛孔": ("毛孔", "毛孔粗大"),
    "浮肿": ("浮肿", "肿眼泡"),
    "卡粉": ("卡粉",),
    "脱妆": ("脱妆",),
    "黑头": ("黑头",),
    "泪沟": ("泪沟",),
}

TREND_RULES: dict[str, tuple[str, ...]] = {
    "国风复古": ("旗袍", "新中式", "复古", "国风", "古典"),
    "妆教教程": ("教程", "教学", "新手", "步骤", "怎么画", "手把手"),
    "日常通勤": ("通勤", "日常", "上班", "上学", "晨间"),
    "氛围感妆容": ("氛围感", "纯欲", "清冷", "甜酷", "韩系", "欧美", "泰妆"),
    "产品测评": ("测评", "试色", "空瓶", "好物", "合集", "推荐"),
    "节点灵感": ("春日", "夏日", "秋冬", "约会", "婚礼", "节日"),
}

POSITIVE_TERMS = (
    "喜欢",
    "爱了",
    "爱死",
    "好看",
    "推荐",
    "绝了",
    "绝美",
    "神仙",
    "高级",
    "惊艳",
    "实用",
    "好用",
    "值得",
    "回购",
    "出片",
    "自然",
    "服帖",
    "细腻",
)

NEGATIVE_TERMS = (
    "翻车",
    "鸡肋",
    "难用",
    "失望",
    "踩雷",
    "卡粉",
    "脱妆",
    "飞粉",
    "显脏",
    "不适合",
    "尴尬",
    "失败",
    "油腻",
    "无语",
    "问题",
)


def initialize_platform(conn: sqlite3.Connection) -> None:
    conn.executescript(read_schema_sql())
    note_analysis_count = int(fetch_value(conn, "SELECT COUNT(*) FROM note_analysis_results", default=0) or 0)
    comment_analysis_count = int(fetch_value(conn, "SELECT COUNT(*) FROM comment_analysis_results", default=0) or 0)
    agg_count = int(fetch_value(conn, "SELECT COUNT(*) FROM agg_entity_daily_stats", default=0) or 0)

    if note_analysis_count and comment_analysis_count and agg_count:
        return

    rebuild_analysis_cache(conn)


def rebuild_analysis_cache(conn: sqlite3.Connection) -> None:
    conn.execute("DELETE FROM agg_entity_daily_stats")
    conn.execute("DELETE FROM comment_analysis_results")
    conn.execute("DELETE FROM note_analysis_results")

    note_job_id = _create_job(conn, "note_analysis")
    _build_note_analysis_results(conn, note_job_id)
    _finish_job(conn, note_job_id)

    comment_job_id = _create_job(conn, "comment_analysis")
    _build_comment_analysis_results(conn, comment_job_id)
    _finish_job(conn, comment_job_id)

    agg_job_id = _create_job(conn, "aggregation")
    _build_aggregate_stats(conn, agg_job_id)
    _finish_job(conn, agg_job_id)


def _create_job(conn: sqlite3.Connection, job_type: str) -> int:
    cursor = conn.execute(
        """
        INSERT INTO analysis_jobs (job_type, status, started_at)
        VALUES (?, 'running', datetime('now'))
        """,
        (job_type,),
    )
    return int(cursor.lastrowid)


def _finish_job(conn: sqlite3.Connection, job_id: int) -> None:
    conn.execute(
        """
        UPDATE analysis_jobs
        SET status = 'success', finished_at = datetime('now')
        WHERE job_id = ?
        """,
        (job_id,),
    )


def _build_note_analysis_results(conn: sqlite3.Connection, job_id: int) -> None:
    notes = fetch_all(
        conn,
        """
        SELECT
            n.note_id,
            n.title,
            n.description,
            n.main_text,
            n.img_ocr_text,
            n.img_ocr_text_fixed,
            n.note_type,
            n.upload_date,
            GROUP_CONCAT(nt.tag_name, '||') AS tag_names
        FROM notes n
        LEFT JOIN note_tags nt ON nt.note_id = n.note_id
        GROUP BY n.note_id
        """,
    )

    rows: list[tuple[object, ...]] = []
    for note in notes:
        tags = [item for item in (note.get("tag_names") or "").split("||") if item]
        base_text = " ".join(
            filter(
                None,
                [
                    note.get("title"),
                    note.get("description"),
                    note.get("main_text"),
                    " ".join(tags),
                ],
            )
        )
        ocr_text = " ".join(filter(None, [note.get("img_ocr_text_fixed"), note.get("img_ocr_text")]))
        full_text = " ".join(filter(None, [base_text, ocr_text]))

        brand_name = _choose_single(full_text, BRAND_RULES)
        category_name = _choose_single(full_text, CATEGORY_RULES) or _fallback_category_from_tags(tags)
        effect_terms = _extract_terms(full_text, EFFECT_RULES)
        skin_type_terms = _extract_terms(full_text, SKIN_TYPE_RULES)
        skin_issue_terms = _extract_terms(full_text, SKIN_ISSUE_RULES)
        trend_topic = _choose_single(full_text, TREND_RULES) or _infer_trend_from_tags(tags)
        topic_terms = _build_topic_terms(tags, category_name, effect_terms, trend_topic)
        sentiment_label, sentiment_score = _analyze_sentiment(full_text)
        ocr_enhanced = int(bool(ocr_text and _has_ocr_only_match(base_text, ocr_text)))
        product_name = _derive_product_name(note.get("title"), brand_name, category_name)
        keyword_summary = _build_keyword_summary(brand_name, category_name, effect_terms, trend_topic)

        rows.append(
            (
                note["note_id"],
                job_id,
                brand_name,
                category_name,
                product_name,
                json.dumps(effect_terms, ensure_ascii=False),
                json.dumps(skin_type_terms, ensure_ascii=False),
                json.dumps(skin_issue_terms, ensure_ascii=False),
                json.dumps(topic_terms, ensure_ascii=False),
                trend_topic,
                sentiment_label,
                sentiment_score,
                ocr_enhanced,
                keyword_summary,
            )
        )

    conn.executemany(
        """
        INSERT INTO note_analysis_results (
            note_id,
            analysis_job_id,
            brand_name,
            category_name,
            product_name,
            effect_terms_json,
            skin_type_terms_json,
            skin_issue_terms_json,
            topic_terms_json,
            trend_topic,
            sentiment_label,
            sentiment_score,
            ocr_enhanced,
            keyword_summary
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _build_comment_analysis_results(conn: sqlite3.Connection, job_id: int) -> None:
    comments = fetch_all(
        conn,
        """
        SELECT
            comment_id,
            run_id,
            note_id,
            content,
            show_tag,
            like_count_min
        FROM comment_snapshots
        """
    )

    rows: list[tuple[object, ...]] = []
    for comment in comments:
        content = comment.get("content") or ""
        extra_context = comment.get("show_tag") or ""
        full_text = f"{content} {extra_context}".strip()
        sentiment_label, sentiment_score = _analyze_sentiment(full_text)
        effect_terms = _extract_terms(full_text, EFFECT_RULES)
        topic_terms = _build_topic_terms([], None, effect_terms, _choose_single(full_text, TREND_RULES))
        representative = int(
            bool(
                content
                and (
                    abs(sentiment_score) >= 0.4
                    or (comment.get("like_count_min") or 0) >= 10
                    or len(content) >= 24
                )
            )
        )
        rows.append(
            (
                comment["comment_id"],
                comment["run_id"],
                job_id,
                comment["note_id"],
                sentiment_label,
                sentiment_score,
                json.dumps(effect_terms, ensure_ascii=False),
                json.dumps(topic_terms, ensure_ascii=False),
                representative,
            )
        )

    conn.executemany(
        """
        INSERT INTO comment_analysis_results (
            comment_id,
            run_id,
            analysis_job_id,
            note_id,
            sentiment_label,
            sentiment_score,
            effect_terms_json,
            topic_terms_json,
            is_representative_sample
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        rows,
    )


def _build_aggregate_stats(conn: sqlite3.Connection, job_id: int) -> None:
    rows = fetch_all(
        conn,
        """
        SELECT
            n.note_id,
            n.upload_date,
            n.liked_count,
            n.collected_count,
            COALESCE(v.latest_crawled_comment_count, n.comment_count) AS latest_comment_count,
            nar.brand_name,
            nar.category_name,
            nar.effect_terms_json,
            nar.skin_type_terms_json,
            nar.skin_issue_terms_json,
            nar.trend_topic,
            nar.sentiment_label
        FROM notes n
        JOIN note_analysis_results nar ON nar.note_id = n.note_id
        LEFT JOIN v_note_comment_stats v ON v.note_id = n.note_id
        WHERE n.upload_date IS NOT NULL
        """
    )

    stats: dict[tuple[str, str, str], dict[str, int]] = {}
    for row in rows:
        stat_date = row["upload_date"]
        dimensions: list[tuple[str, str]] = []
        if row.get("brand_name"):
            dimensions.append(("brand", row["brand_name"]))
        if row.get("category_name"):
            dimensions.append(("category", row["category_name"]))
        if row.get("trend_topic"):
            dimensions.append(("trend_topic", row["trend_topic"]))
        dimensions.extend(("effect", item) for item in _load_json_list(row.get("effect_terms_json")))
        dimensions.extend(("skin_type", item) for item in _load_json_list(row.get("skin_type_terms_json")))
        dimensions.extend(("skin_issue", item) for item in _load_json_list(row.get("skin_issue_terms_json")))

        for dimension_type, entity_name in dimensions:
            key = (stat_date, dimension_type, entity_name)
            current = stats.setdefault(
                key,
                {
                    "note_count": 0,
                    "comment_count": 0,
                    "total_likes": 0,
                    "total_collects": 0,
                    "total_note_comments": 0,
                    "positive_count": 0,
                    "neutral_count": 0,
                    "negative_count": 0,
                },
            )
            current["note_count"] += 1
            current["comment_count"] += int(row.get("latest_comment_count") or 0)
            current["total_likes"] += int(row.get("liked_count") or 0)
            current["total_collects"] += int(row.get("collected_count") or 0)
            current["total_note_comments"] += int(row.get("latest_comment_count") or 0)
            sentiment = row.get("sentiment_label") or "neutral"
            count_key = f"{sentiment}_count"
            current[count_key] += 1

    insert_rows = [
        (
            stat_date,
            dimension_type,
            entity_name,
            payload["note_count"],
            payload["comment_count"],
            payload["total_likes"],
            payload["total_collects"],
            payload["total_note_comments"],
            payload["positive_count"],
            payload["neutral_count"],
            payload["negative_count"],
            job_id,
        )
        for (stat_date, dimension_type, entity_name), payload in stats.items()
    ]

    conn.executemany(
        """
        INSERT INTO agg_entity_daily_stats (
            stat_date,
            dimension_type,
            entity_name,
            note_count,
            comment_count,
            total_likes,
            total_collects,
            total_note_comments,
            positive_count,
            neutral_count,
            negative_count,
            analysis_job_id
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        insert_rows,
    )


def _normalize_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", (value or "")).strip().lower()


def _score_rule_hits(text: str, rules: dict[str, tuple[str, ...]]) -> list[tuple[str, int]]:
    normalized = _normalize_text(text)
    scores: list[tuple[str, int]] = []
    for label, keywords in rules.items():
        score = sum(normalized.count(keyword.lower()) for keyword in keywords)
        if score:
            scores.append((label, score))
    scores.sort(key=lambda item: (-item[1], item[0]))
    return scores


def _choose_single(text: str, rules: dict[str, tuple[str, ...]]) -> str | None:
    scores = _score_rule_hits(text, rules)
    return scores[0][0] if scores else None


def _extract_terms(text: str, rules: dict[str, tuple[str, ...]]) -> list[str]:
    return [label for label, _ in _score_rule_hits(text, rules)]


def _load_json_list(value: str | None) -> list[str]:
    if not value:
        return []
    try:
        payload = json.loads(value)
    except json.JSONDecodeError:
        return []
    if not isinstance(payload, list):
        return []
    return [str(item) for item in payload if str(item).strip()]


def _fallback_category_from_tags(tags: Iterable[str]) -> str | None:
    joined = " ".join(tags)
    return _choose_single(joined, CATEGORY_RULES)


def _infer_trend_from_tags(tags: Iterable[str]) -> str | None:
    joined = " ".join(tags)
    return _choose_single(joined, TREND_RULES) or ("妆容分享" if joined else None)


def _has_ocr_only_match(base_text: str, ocr_text: str) -> bool:
    base = _normalize_text(base_text)
    ocr = _normalize_text(ocr_text)
    all_rules = [BRAND_RULES, CATEGORY_RULES, EFFECT_RULES, SKIN_TYPE_RULES, SKIN_ISSUE_RULES, TREND_RULES]
    for rules in all_rules:
        for keywords in rules.values():
            if any(keyword.lower() in ocr and keyword.lower() not in base for keyword in keywords):
                return True
    return False


def _derive_product_name(title: str | None, brand_name: str | None, category_name: str | None) -> str | None:
    clean_title = re.sub(r"\s+", " ", (title or "")).strip()
    if brand_name and category_name:
        return f"{brand_name} {category_name}"
    if clean_title:
        return clean_title[:32]
    if category_name:
        return category_name
    return None


def _build_topic_terms(tags: list[str], category_name: str | None, effect_terms: list[str], trend_topic: str | None) -> list[str]:
    terms: list[str] = []
    for item in [*tags[:3], category_name, *effect_terms[:2], trend_topic]:
        if item and item not in terms:
            terms.append(item)
    return terms


def _build_keyword_summary(brand_name: str | None, category_name: str | None, effect_terms: list[str], trend_topic: str | None) -> str:
    parts = []
    if brand_name:
        parts.append(f"品牌 {brand_name}")
    if category_name:
        parts.append(f"品类 {category_name}")
    if effect_terms:
        parts.append(f"功效 {effect_terms[0]}")
    if trend_topic:
        parts.append(f"主题 {trend_topic}")
    return " / ".join(parts) if parts else "待补充结构化分析"


def _analyze_sentiment(text: str) -> tuple[str, float]:
    normalized = _normalize_text(text)
    positive_score = sum(normalized.count(term) for term in POSITIVE_TERMS)
    negative_score = sum(normalized.count(term) for term in NEGATIVE_TERMS)
    score = positive_score - negative_score
    if score > 0:
        return "positive", min(round(score / max(positive_score + negative_score + 1, 2), 3), 1.0)
    if score < 0:
        return "negative", max(round(score / max(positive_score + negative_score + 1, 2), 3), -1.0)
    return "neutral", 0.0
