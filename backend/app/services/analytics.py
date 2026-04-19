from __future__ import annotations

import json
import sqlite3
from collections import defaultdict
from statistics import mean

from app.core.database import fetch_all, fetch_one, fetch_value


def _load_json(value: str | None) -> list[str]:
    if not value:
        return []
    try:
        payload = json.loads(value)
    except json.JSONDecodeError:
        return []
    if not isinstance(payload, list):
        return []
    return [str(item) for item in payload if str(item).strip()]


def get_system_status(conn: sqlite3.Connection) -> dict:
    note_analysis_count = int(fetch_value(conn, "SELECT COUNT(*) FROM note_analysis_results", default=0) or 0)
    comment_analysis_count = int(fetch_value(conn, "SELECT COUNT(*) FROM comment_analysis_results", default=0) or 0)
    agg_count = int(fetch_value(conn, "SELECT COUNT(*) FROM agg_entity_daily_stats", default=0) or 0)
    latest_job = fetch_one(
        conn,
        """
        SELECT job_type, status, finished_at
        FROM analysis_jobs
        ORDER BY job_id DESC
        LIMIT 1
        """,
    )
    return {
        "analysisReady": bool(note_analysis_count and comment_analysis_count and agg_count),
        "noteAnalysisCount": note_analysis_count,
        "commentAnalysisCount": comment_analysis_count,
        "aggregateCount": agg_count,
        "latestJob": latest_job,
    }


def get_dashboard_overview(conn: sqlite3.Connection) -> dict:
    total_notes = int(fetch_value(conn, "SELECT COUNT(*) FROM notes", default=0) or 0)
    total_comments = int(fetch_value(conn, "SELECT COUNT(*) FROM v_comments_latest", default=0) or 0)
    total_brands = int(fetch_value(conn, "SELECT COUNT(DISTINCT brand_name) FROM note_analysis_results WHERE brand_name IS NOT NULL AND brand_name <> ''", default=0) or 0)
    total_categories = int(fetch_value(conn, "SELECT COUNT(DISTINCT category_name) FROM note_analysis_results WHERE category_name IS NOT NULL AND category_name <> ''", default=0) or 0)
    total_authors = int(fetch_value(conn, "SELECT COUNT(DISTINCT author_user_id) FROM notes", default=0) or 0)
    total_tags = int(fetch_value(conn, "SELECT COUNT(DISTINCT tag_name) FROM note_tags", default=0) or 0)
    date_span = fetch_one(
        conn,
        """
        SELECT MIN(upload_date) AS startDate, MAX(upload_date) AS endDate
        FROM notes
        WHERE upload_date IS NOT NULL
        """,
    ) or {"startDate": None, "endDate": None}
    avg_likes = float(fetch_value(conn, "SELECT AVG(liked_count) FROM notes", default=0) or 0)
    avg_collects = float(fetch_value(conn, "SELECT AVG(collected_count) FROM notes", default=0) or 0)

    return {
        "metrics": [
            {"key": "notes", "label": "有效笔记", "value": total_notes, "hint": "当前原始笔记总量"},
            {"key": "comments", "label": "最新评论", "value": total_comments, "hint": "视图 v_comments_latest"},
            {"key": "brands", "label": "识别品牌", "value": total_brands, "hint": "规则识别后的品牌数"},
            {"key": "categories", "label": "识别品类", "value": total_categories, "hint": "规则识别后的品类数"},
        ],
        "summary": {
            "authors": total_authors,
            "tags": total_tags,
            "avgLikes": round(avg_likes, 1),
            "avgCollects": round(avg_collects, 1),
            "dateRange": date_span,
        },
    }


def get_dashboard_trend(conn: sqlite3.Connection, limit: int = 120) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            upload_date AS statDate,
            COUNT(*) AS noteCount,
            SUM(liked_count) AS totalLikes,
            SUM(collected_count) AS totalCollects,
            SUM(comment_count) AS totalComments
        FROM notes
        WHERE upload_date IS NOT NULL
        GROUP BY upload_date
        ORDER BY upload_date DESC
        LIMIT ?
        """,
        (limit,),
    )[::-1]


def _get_entity_top(conn: sqlite3.Connection, dimension_type: str, limit: int = 8) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            entity_name AS name,
            SUM(note_count) AS noteCount,
            SUM(comment_count) AS commentCount,
            SUM(total_likes) AS totalLikes,
            SUM(total_collects) AS totalCollects,
            SUM(total_note_comments) AS totalNoteComments
        FROM agg_entity_daily_stats
        WHERE dimension_type = ?
        GROUP BY entity_name
        ORDER BY totalLikes DESC, noteCount DESC
        LIMIT ?
        """,
        (dimension_type, limit),
    )


def get_dashboard_top_brands(conn: sqlite3.Connection) -> list[dict]:
    return _get_entity_top(conn, "brand", 6)


def get_dashboard_top_categories(conn: sqlite3.Connection) -> list[dict]:
    return _get_entity_top(conn, "category", 6)


def get_dashboard_sentiment_summary(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            sentiment_label AS label,
            COUNT(*) AS value
        FROM note_analysis_results
        GROUP BY sentiment_label
        ORDER BY value DESC
        """
    )


def get_statistics_categories(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            category_name AS name,
            COUNT(*) AS noteCount,
            SUM(n.liked_count) AS totalLikes,
            SUM(n.collected_count) AS totalCollects,
            ROUND(AVG(n.comment_count), 1) AS avgComments
        FROM note_analysis_results nar
        JOIN notes n ON n.note_id = nar.note_id
        WHERE category_name IS NOT NULL AND category_name <> ''
        GROUP BY category_name
        ORDER BY noteCount DESC, totalLikes DESC
        LIMIT 12
        """
    )


def get_statistics_effects(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            entity_name AS name,
            SUM(note_count) AS noteCount,
            SUM(total_likes) AS totalLikes,
            SUM(total_collects) AS totalCollects,
            SUM(total_note_comments) AS totalComments
        FROM agg_entity_daily_stats
        WHERE dimension_type = 'effect'
        GROUP BY entity_name
        ORDER BY noteCount DESC, totalLikes DESC
        LIMIT 12
        """
    )


def get_statistics_skin_types(conn: sqlite3.Connection) -> dict:
    skin_types = fetch_all(
        conn,
        """
        SELECT
            entity_name AS name,
            SUM(note_count) AS noteCount
        FROM agg_entity_daily_stats
        WHERE dimension_type = 'skin_type'
        GROUP BY entity_name
        ORDER BY noteCount DESC
        LIMIT 8
        """
    )
    skin_issues = fetch_all(
        conn,
        """
        SELECT
            entity_name AS name,
            SUM(note_count) AS noteCount
        FROM agg_entity_daily_stats
        WHERE dimension_type = 'skin_issue'
        GROUP BY entity_name
        ORDER BY noteCount DESC
        LIMIT 8
        """
    )
    return {"skinTypes": skin_types, "skinIssues": skin_issues}


def get_statistics_tags(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            tag_name AS name,
            COUNT(*) AS noteCount
        FROM note_tags
        GROUP BY tag_name
        ORDER BY noteCount DESC
        LIMIT 20
        """
    )


def get_heat_brands(conn: sqlite3.Connection) -> list[dict]:
    rows = _get_entity_top(conn, "brand", 12)
    for row in rows:
        row["heatScore"] = int(row["totalLikes"] + row["totalCollects"] * 2 + row["totalNoteComments"] * 3)
    return rows


def get_heat_products(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            COALESCE(product_name, title) AS name,
            COUNT(*) AS noteCount,
            SUM(n.liked_count) AS totalLikes,
            SUM(n.collected_count) AS totalCollects,
            SUM(n.comment_count) AS totalComments
        FROM note_analysis_results nar
        JOIN notes n ON n.note_id = nar.note_id
        WHERE COALESCE(product_name, title) IS NOT NULL
        GROUP BY COALESCE(product_name, title)
        HAVING noteCount >= 2
        ORDER BY totalLikes DESC, totalCollects DESC
        LIMIT 12
        """
    )


def get_heat_note_types(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            note_type AS name,
            COUNT(*) AS noteCount,
            ROUND(AVG(liked_count), 1) AS avgLikes,
            ROUND(AVG(collected_count), 1) AS avgCollects,
            ROUND(AVG(comment_count), 1) AS avgComments
        FROM notes
        GROUP BY note_type
        ORDER BY avgLikes DESC
        """
    )


def get_heat_timeline(conn: sqlite3.Connection, limit: int = 120) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            upload_date AS statDate,
            SUM(liked_count + collected_count + comment_count) AS heatScore,
            SUM(liked_count) AS totalLikes,
            SUM(collected_count) AS totalCollects,
            SUM(comment_count) AS totalComments
        FROM notes
        WHERE upload_date IS NOT NULL
        GROUP BY upload_date
        ORDER BY upload_date DESC
        LIMIT ?
        """,
        (limit,),
    )[::-1]


def _sentiment_breakdown_query(field_name: str) -> str:
    return f"""
        SELECT
            {field_name} AS name,
            SUM(CASE WHEN sentiment_label = 'positive' THEN 1 ELSE 0 END) AS positiveCount,
            SUM(CASE WHEN sentiment_label = 'neutral' THEN 1 ELSE 0 END) AS neutralCount,
            SUM(CASE WHEN sentiment_label = 'negative' THEN 1 ELSE 0 END) AS negativeCount,
            COUNT(*) AS totalCount
        FROM note_analysis_results
        WHERE {field_name} IS NOT NULL AND {field_name} <> ''
        GROUP BY {field_name}
        ORDER BY totalCount DESC
        LIMIT 10
    """


def get_sentiment_brands(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(conn, _sentiment_breakdown_query("brand_name"))


def get_sentiment_categories(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(conn, _sentiment_breakdown_query("category_name"))


def get_sentiment_effects(conn: sqlite3.Connection) -> list[dict]:
    rows = fetch_all(
        conn,
        """
        SELECT
            entity_name AS name,
            SUM(positive_count) AS positiveCount,
            SUM(neutral_count) AS neutralCount,
            SUM(negative_count) AS negativeCount,
            SUM(note_count) AS totalCount
        FROM agg_entity_daily_stats
        WHERE dimension_type = 'effect'
        GROUP BY entity_name
        ORDER BY totalCount DESC
        LIMIT 10
        """
    )
    return rows


def get_sentiment_samples(conn: sqlite3.Connection) -> dict:
    comments = fetch_all(
        conn,
        """
        SELECT
            car.sentiment_label AS sentimentLabel,
            cs.comment_id,
            cs.note_id,
            cs.nickname,
            cs.content,
            cs.like_count_raw,
            cs.upload_date
        FROM comment_analysis_results car
        JOIN comment_snapshots cs
            ON cs.comment_id = car.comment_id
           AND cs.run_id = car.run_id
        WHERE car.is_representative_sample = 1
          AND cs.content IS NOT NULL
          AND cs.content <> ''
        ORDER BY ABS(car.sentiment_score) DESC, COALESCE(cs.like_count_min, 0) DESC
        LIMIT 24
        """
    )
    grouped: dict[str, list[dict]] = {"positive": [], "negative": [], "neutral": []}
    for row in comments:
        grouped[row["sentimentLabel"]].append(row)
    return grouped


def get_trends_ocr_summary(conn: sqlite3.Connection) -> dict:
    total_ocr = int(fetch_value(conn, "SELECT COUNT(*) FROM notes WHERE COALESCE(img_ocr_text_fixed, img_ocr_text) IS NOT NULL AND COALESCE(img_ocr_text_fixed, img_ocr_text) <> ''", default=0) or 0)
    enhanced = int(fetch_value(conn, "SELECT COUNT(*) FROM note_analysis_results WHERE ocr_enhanced = 1", default=0) or 0)
    return {
        "ocrNotes": total_ocr,
        "enhancedNotes": enhanced,
        "coverageRate": round(enhanced / total_ocr, 3) if total_ocr else 0,
    }


def get_trends_topic_timeline(conn: sqlite3.Connection, limit: int = 120) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            stat_date AS statDate,
            entity_name AS topic,
            SUM(note_count) AS noteCount
        FROM agg_entity_daily_stats
        WHERE dimension_type = 'trend_topic'
        GROUP BY stat_date, entity_name
        ORDER BY stat_date DESC, noteCount DESC
        LIMIT ?
        """,
        (limit * 4,),
    )


def get_trends_note_samples(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            n.note_id,
            n.title,
            n.author_nickname,
            n.upload_date,
            n.note_type,
            n.liked_count,
            n.collected_count,
            n.comment_count,
            nar.brand_name,
            nar.category_name,
            nar.trend_topic,
            nar.keyword_summary,
            SUBSTR(n.main_text, 1, 180) AS excerpt
        FROM note_analysis_results nar
        JOIN notes n ON n.note_id = nar.note_id
        ORDER BY n.liked_count DESC, n.collected_count DESC
        LIMIT 8
        """
    )


def get_trends_comment_samples(conn: sqlite3.Connection) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            cs.comment_id,
            cs.note_id,
            cs.nickname,
            cs.upload_date,
            cs.like_count_raw,
            car.sentiment_label AS sentimentLabel,
            SUBSTR(cs.content, 1, 140) AS excerpt
        FROM comment_analysis_results car
        JOIN comment_snapshots cs
            ON cs.comment_id = car.comment_id
           AND cs.run_id = car.run_id
        WHERE cs.content IS NOT NULL AND cs.content <> ''
        ORDER BY cs.like_count_min DESC, ABS(car.sentiment_score) DESC
        LIMIT 10
        """
    )


def get_note_detail(conn: sqlite3.Connection, note_id: str) -> dict | None:
    note = fetch_one(
        conn,
        """
        SELECT
            n.*,
            nar.brand_name,
            nar.category_name,
            nar.product_name,
            nar.trend_topic,
            nar.sentiment_label,
            nar.keyword_summary,
            nar.effect_terms_json,
            nar.skin_type_terms_json,
            nar.skin_issue_terms_json,
            nar.topic_terms_json,
            v.latest_crawled_comment_count,
            v.latest_comment_user_count,
            v.earliest_comment_date,
            v.latest_comment_date
        FROM notes n
        LEFT JOIN note_analysis_results nar ON nar.note_id = n.note_id
        LEFT JOIN v_note_comment_stats v ON v.note_id = n.note_id
        WHERE n.note_id = ?
        """,
        (note_id,),
    )
    if not note:
        return None
    note["effectTerms"] = _load_json(note.pop("effect_terms_json", None))
    note["skinTypeTerms"] = _load_json(note.pop("skin_type_terms_json", None))
    note["skinIssueTerms"] = _load_json(note.pop("skin_issue_terms_json", None))
    note["topicTerms"] = _load_json(note.pop("topic_terms_json", None))
    return note


def get_note_comments(conn: sqlite3.Connection, note_id: str, limit: int = 20) -> list[dict]:
    return fetch_all(
        conn,
        """
        SELECT
            cs.comment_id,
            cs.note_id,
            cs.nickname,
            cs.content,
            cs.like_count_raw,
            cs.upload_date,
            cs.ip_location,
            car.sentiment_label AS sentimentLabel,
            car.sentiment_score AS sentimentScore
        FROM v_comments_latest cs
        LEFT JOIN comment_analysis_results car
            ON car.comment_id = cs.comment_id
           AND car.run_id = cs.run_id
        WHERE cs.note_id = ?
        ORDER BY COALESCE(cs.like_count_min, 0) DESC, cs.upload_date DESC
        LIMIT ?
        """,
        (note_id, limit),
    )


def get_note_analysis(conn: sqlite3.Connection, note_id: str) -> dict:
    row = fetch_one(
        conn,
        """
        SELECT *
        FROM note_analysis_results
        WHERE note_id = ?
        """,
        (note_id,),
    ) or {}
    return {
        "brandName": row.get("brand_name"),
        "categoryName": row.get("category_name"),
        "productName": row.get("product_name"),
        "effectTerms": _load_json(row.get("effect_terms_json")),
        "skinTypeTerms": _load_json(row.get("skin_type_terms_json")),
        "skinIssueTerms": _load_json(row.get("skin_issue_terms_json")),
        "topicTerms": _load_json(row.get("topic_terms_json")),
        "trendTopic": row.get("trend_topic"),
        "sentimentLabel": row.get("sentiment_label"),
        "sentimentScore": row.get("sentiment_score"),
        "ocrEnhanced": row.get("ocr_enhanced", 0),
        "keywordSummary": row.get("keyword_summary"),
    }
