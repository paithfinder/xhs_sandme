from __future__ import annotations

import argparse
import re
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_NOTES = ROOT / "excel" / "xhs_notes_cleaned.xlsx"
DEFAULT_COMMENTS = ROOT / "excel" / "xhs_comments.xlsx"
DEFAULT_SCHEMA = ROOT / "database" / "sqlite_schema.sql"
DEFAULT_DB = ROOT / "database" / "xhs_analytics.sqlite3"


def read_excel(path: Path) -> pd.DataFrame:
    return pd.read_excel(path, dtype=str, keep_default_na=False)


def clean_text(value: object) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    return text


def clean_date(value: object) -> str | None:
    text = clean_text(value)
    if text is None:
        return None
    parsed = pd.to_datetime(text, errors="coerce")
    if pd.isna(parsed):
        return text
    return parsed.strftime("%Y-%m-%d")


def clean_int(value: object, default: int = 0) -> int:
    text = clean_text(value)
    if text is None:
        return default
    text = text.replace(",", "")
    match = re.search(r"\d+", text)
    if match:
        return int(match.group(0))
    return default


def parse_like_count_min(value: object) -> int | None:
    text = clean_text(value)
    if text is None:
        return None
    if text == "赞":
        return None
    text = text.replace(",", "")
    match = re.search(r"\d+", text)
    if match:
        return int(match.group(0))
    return None


def canonical_url(value: object) -> str | None:
    text = clean_text(value)
    if text is None:
        return None
    return text.split("?", 1)[0]


def split_tags(value: object) -> list[str]:
    text = clean_text(value)
    if text is None:
        return []
    parts = [part.strip() for part in text.split("|")]
    result: list[str] = []
    for part in parts:
        cleaned = part.strip().lstrip("#").strip()
        if cleaned:
            result.append(cleaned)
    return result


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


def init_db(db_path: Path, schema_path: Path, overwrite: bool) -> sqlite3.Connection:
    ensure_parent_dir(db_path)
    if db_path.exists():
        if overwrite:
            db_path.unlink()
        else:
            raise FileExistsError(f"Database already exists: {db_path}")
    journal_path = db_path.with_name(db_path.name + "-journal")
    if overwrite and journal_path.exists():
        journal_path.unlink()

    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = MEMORY;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA temp_store = MEMORY;")
    schema_sql = schema_path.read_text(encoding="utf-8")
    conn.executescript(schema_sql)
    return conn


def insert_source_runs(conn: sqlite3.Connection, notes_df: pd.DataFrame, comments_df: pd.DataFrame, notes_path: Path, comments_path: Path) -> str:
    notes_mtime = datetime.fromtimestamp(notes_path.stat().st_mtime).strftime("%Y%m%d-%H%M%S")
    notes_run_id = f"notes-{notes_mtime}"
    conn.execute(
        """
        INSERT INTO source_runs (run_id, source_name, source_file, row_count, remark)
        VALUES (?, 'notes', ?, ?, ?)
        """,
        (notes_run_id, str(notes_path), len(notes_df), "Synthetic run id for notes workbook"),
    )

    comment_run_rows: list[tuple[str, str, str, int, str | None]] = []
    for run_id, group in comments_df.groupby("run_id", dropna=False):
        run_id_text = clean_text(run_id)
        if run_id_text is None:
            continue
        comment_run_rows.append(
            (
                run_id_text,
                "comments",
                str(comments_path),
                len(group),
                None,
            )
        )

    conn.executemany(
        """
        INSERT INTO source_runs (run_id, source_name, source_file, row_count, remark)
        VALUES (?, ?, ?, ?, ?)
        """,
        comment_run_rows,
    )
    return notes_run_id


def build_users(notes_df: pd.DataFrame, comments_df: pd.DataFrame) -> list[tuple[str, str | None, str | None, str | None, str | None, str | None, int, int]]:
    note_users = notes_df[["user_id", "nickname", "avatar", "home_url", "upload_time"]].copy()
    note_users["source_order"] = 1
    note_users["event_date"] = note_users["upload_time"].map(clean_date)
    note_users["sort_key"] = note_users["event_date"].fillna("") + "|note|"
    note_users["note_count"] = 1
    note_users["comment_count"] = 0

    comment_users = comments_df[["user_id", "nickname", "avatar", "home_url", "upload_time", "run_id", "comment_id"]].copy()
    comment_users["source_order"] = 2
    comment_users["event_date"] = comment_users["upload_time"].map(clean_date)
    comment_users["sort_key"] = (
        comment_users["event_date"].fillna("")
        + "|"
        + comment_users["run_id"].map(clean_text).fillna("")
        + "|"
        + comment_users["comment_id"].map(clean_text).fillna("")
    )
    comment_users["note_count"] = 0
    comment_users["comment_count"] = 1

    combined = pd.concat(
        [
            note_users[["user_id", "nickname", "avatar", "home_url", "event_date", "sort_key", "source_order", "note_count", "comment_count"]],
            comment_users[["user_id", "nickname", "avatar", "home_url", "event_date", "sort_key", "source_order", "note_count", "comment_count"]],
        ],
        ignore_index=True,
    )
    combined = combined[combined["user_id"].map(clean_text).notna()].copy()
    combined["user_id"] = combined["user_id"].map(clean_text)
    combined["nickname"] = combined["nickname"].map(clean_text)
    combined["avatar"] = combined["avatar"].map(clean_text)
    combined["home_url"] = combined["home_url"].map(canonical_url)
    combined = combined.sort_values(["user_id", "sort_key", "source_order"], kind="stable")

    note_counts = notes_df["user_id"].map(clean_text).dropna().value_counts()
    comment_counts = comments_df.drop_duplicates(subset=["comment_id"])["user_id"].map(clean_text).dropna().value_counts()

    users: list[tuple[str, str | None, str | None, str | None, str | None, str | None, int, int]] = []
    for user_id, group in combined.groupby("user_id", sort=False):
        latest = group.iloc[-1]
        dated_group = group["event_date"].replace("", pd.NA).dropna()
        first_seen_at = dated_group.iloc[0] if not dated_group.empty else None
        last_seen_at = clean_text(latest["event_date"])
        users.append(
            (
                user_id,
                clean_text(latest["nickname"]),
                clean_text(latest["avatar"]),
                clean_text(latest["home_url"]),
                first_seen_at,
                last_seen_at,
                int(note_counts.get(user_id, 0)),
                int(comment_counts.get(user_id, 0)),
            )
        )
    return users


def insert_users(conn: sqlite3.Connection, users: list[tuple[str, str | None, str | None, str | None, str | None, str | None, int, int]]) -> None:
    conn.executemany(
        """
        INSERT INTO users (
            user_id, latest_nickname, latest_avatar_url, latest_home_url,
            first_seen_at, last_seen_at, note_count, comment_count
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        users,
    )


def insert_note_refs(conn: sqlite3.Connection, notes_df: pd.DataFrame, comments_df: pd.DataFrame, notes_run_id: str) -> None:
    note_ref_rows: list[tuple[str, str | None, str, str | None]] = []
    for row in notes_df.itertuples(index=False):
        note_id = clean_text(getattr(row, "note_id", None))
        if note_id is None:
            continue
        note_ref_rows.append((note_id, clean_text(getattr(row, "note_url", None)), "notes", notes_run_id))

    conn.executemany(
        """
        INSERT INTO note_refs (note_id, latest_note_url, first_seen_source, first_seen_run_id)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(note_id) DO NOTHING
        """,
        note_ref_rows,
    )

    comment_ref_rows: list[tuple[str, str | None, str, str | None]] = []
    deduped = comments_df.sort_values(["run_id", "note_id"], kind="stable").drop_duplicates(subset=["note_id"], keep="first")
    for row in deduped.itertuples(index=False):
        note_id = clean_text(getattr(row, "note_id", None))
        if note_id is None:
            continue
        comment_ref_rows.append(
            (
                note_id,
                clean_text(getattr(row, "note_url", None)),
                "comments",
                clean_text(getattr(row, "run_id", None)),
            )
        )

    conn.executemany(
        """
        INSERT INTO note_refs (note_id, latest_note_url, first_seen_source, first_seen_run_id)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(note_id) DO NOTHING
        """,
        comment_ref_rows,
    )


def insert_notes(conn: sqlite3.Connection, notes_df: pd.DataFrame) -> None:
    note_rows: list[tuple[object, ...]] = []
    for row in notes_df.itertuples(index=False):
        note_rows.append(
            (
                clean_text(getattr(row, "note_id", None)),
                clean_text(getattr(row, "note_url", None)),
                clean_text(getattr(row, "note_type", None)) or "unknown",
                clean_text(getattr(row, "user_id", None)),
                clean_text(getattr(row, "nickname", None)),
                clean_text(getattr(row, "avatar", None)),
                canonical_url(getattr(row, "home_url", None)),
                clean_text(getattr(row, "title", None)),
                clean_text(getattr(row, "desc", None)),
                clean_text(getattr(row, "main_text", None)) or "",
                clean_int(getattr(row, "liked_count", None)),
                clean_int(getattr(row, "collected_count", None)),
                clean_int(getattr(row, "comment_count", None)),
                clean_text(getattr(row, "beauty_relation", None)) or "unknown",
                clean_date(getattr(row, "upload_time", None)),
                clean_text(getattr(row, "img_ocr_text", None)),
                clean_text(getattr(row, "img_ocr_text_fixed", None)),
                clean_text(getattr(row, "img_ocr_confidence", None)),
            )
        )

    conn.executemany(
        """
        INSERT INTO notes (
            note_id, note_url, note_type, author_user_id, author_nickname,
            author_avatar_url, author_home_url, title, description, main_text,
            liked_count, collected_count, comment_count, beauty_relation,
            upload_date, img_ocr_text, img_ocr_text_fixed, img_ocr_confidence
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        note_rows,
    )


def insert_note_tags(conn: sqlite3.Connection, notes_df: pd.DataFrame) -> None:
    tag_rows: list[tuple[str, int, str]] = []
    for row in notes_df[["note_id", "tags"]].itertuples(index=False):
        note_id = clean_text(row.note_id)
        if note_id is None:
            continue
        seen: set[str] = set()
        for idx, tag in enumerate(split_tags(row.tags), start=1):
            if tag in seen:
                continue
            seen.add(tag)
            tag_rows.append((note_id, idx, tag))

    conn.executemany(
        """
        INSERT INTO note_tags (note_id, tag_order, tag_name)
        VALUES (?, ?, ?)
        """,
        tag_rows,
    )


def insert_comment_snapshots(conn: sqlite3.Connection, comments_df: pd.DataFrame) -> None:
    comment_rows: list[tuple[object, ...]] = []
    for row in comments_df.itertuples(index=False):
        comment_rows.append(
            (
                clean_text(getattr(row, "comment_id", None)),
                clean_text(getattr(row, "run_id", None)),
                clean_text(getattr(row, "note_id", None)),
                clean_text(getattr(row, "note_url", None)),
                clean_text(getattr(row, "user_id", None)),
                clean_text(getattr(row, "nickname", None)),
                clean_text(getattr(row, "avatar", None)),
                canonical_url(getattr(row, "home_url", None)),
                clean_text(getattr(row, "content", None)),
                clean_text(getattr(row, "show_tags", None)),
                clean_text(getattr(row, "like_count", None)) or "",
                parse_like_count_min(getattr(row, "like_count", None)),
                clean_date(getattr(row, "upload_time", None)) or "",
                clean_text(getattr(row, "ip_location", None)),
                clean_text(getattr(row, "pictures", None)),
                clean_text(getattr(row, "collected", None)),
            )
        )

    conn.executemany(
        """
        INSERT INTO comment_snapshots (
            comment_id, run_id, note_id, note_url, user_id, nickname,
            avatar_url, home_url, content, show_tag, like_count_raw,
            like_count_min, upload_date, ip_location, pictures_json, collected_raw
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        comment_rows,
    )


def collect_stats(conn: sqlite3.Connection) -> dict[str, int]:
    stats: dict[str, int] = {}
    for key, sql in {
        "source_runs": "SELECT COUNT(*) FROM source_runs",
        "users": "SELECT COUNT(*) FROM users",
        "note_refs": "SELECT COUNT(*) FROM note_refs",
        "notes": "SELECT COUNT(*) FROM notes",
        "note_tags": "SELECT COUNT(*) FROM note_tags",
        "comment_snapshots": "SELECT COUNT(*) FROM comment_snapshots",
        "comments_latest": "SELECT COUNT(*) FROM v_comments_latest",
    }.items():
        stats[key] = int(conn.execute(sql).fetchone()[0])
    return stats


def main() -> None:
    parser = argparse.ArgumentParser(description="Build SQLite database from XHS notes/comments Excel files.")
    parser.add_argument("--notes", type=Path, default=DEFAULT_NOTES)
    parser.add_argument("--comments", type=Path, default=DEFAULT_COMMENTS)
    parser.add_argument("--schema", type=Path, default=DEFAULT_SCHEMA)
    parser.add_argument("--db", type=Path, default=DEFAULT_DB)
    parser.add_argument("--overwrite", action="store_true", help="Overwrite the target database file if it exists.")
    args = parser.parse_args()

    notes_df = read_excel(args.notes)
    comments_df = read_excel(args.comments)

    conn = init_db(args.db, args.schema, overwrite=args.overwrite)
    try:
        notes_run_id = insert_source_runs(conn, notes_df, comments_df, args.notes, args.comments)
        insert_users(conn, build_users(notes_df, comments_df))
        insert_note_refs(conn, notes_df, comments_df, notes_run_id)
        insert_notes(conn, notes_df)
        insert_note_tags(conn, notes_df)
        insert_comment_snapshots(conn, comments_df)
        conn.commit()

        stats = collect_stats(conn)
        print(f"Database created: {args.db}")
        for key, value in stats.items():
            print(f"{key}: {value}")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
