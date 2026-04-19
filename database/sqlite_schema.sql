PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS source_runs (
    run_id TEXT PRIMARY KEY,
    source_name TEXT NOT NULL CHECK (source_name IN ('notes', 'comments')),
    source_file TEXT,
    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    row_count INTEGER,
    remark TEXT
);

CREATE TABLE IF NOT EXISTS users (
    user_id TEXT PRIMARY KEY,
    latest_nickname TEXT,
    latest_avatar_url TEXT,
    latest_home_url TEXT,
    first_seen_at TEXT,
    last_seen_at TEXT,
    note_count INTEGER NOT NULL DEFAULT 0,
    comment_count INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS note_refs (
    note_id TEXT PRIMARY KEY,
    latest_note_url TEXT,
    first_seen_source TEXT NOT NULL CHECK (first_seen_source IN ('notes', 'comments')),
    first_seen_run_id TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (first_seen_run_id) REFERENCES source_runs(run_id)
);

CREATE TABLE IF NOT EXISTS notes (
    note_id TEXT PRIMARY KEY,
    note_url TEXT NOT NULL UNIQUE,
    note_type TEXT NOT NULL,
    author_user_id TEXT NOT NULL,
    author_nickname TEXT,
    author_avatar_url TEXT,
    author_home_url TEXT,
    title TEXT,
    description TEXT,
    main_text TEXT NOT NULL,
    liked_count INTEGER NOT NULL DEFAULT 0,
    collected_count INTEGER NOT NULL DEFAULT 0,
    comment_count INTEGER NOT NULL DEFAULT 0,
    beauty_relation TEXT NOT NULL,
    upload_date TEXT,
    img_ocr_text TEXT,
    img_ocr_text_fixed TEXT,
    img_ocr_confidence TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (note_id) REFERENCES note_refs(note_id),
    FOREIGN KEY (author_user_id) REFERENCES users(user_id)
);

CREATE INDEX IF NOT EXISTS idx_notes_author_user_id ON notes(author_user_id);
CREATE INDEX IF NOT EXISTS idx_notes_upload_date ON notes(upload_date);
CREATE INDEX IF NOT EXISTS idx_notes_beauty_relation ON notes(beauty_relation);
CREATE INDEX IF NOT EXISTS idx_notes_note_type ON notes(note_type);

CREATE TABLE IF NOT EXISTS note_tags (
    note_id TEXT NOT NULL,
    tag_order INTEGER NOT NULL,
    tag_name TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (note_id, tag_order),
    UNIQUE (note_id, tag_name),
    FOREIGN KEY (note_id) REFERENCES notes(note_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_note_tags_tag_name ON note_tags(tag_name);

CREATE TABLE IF NOT EXISTS comment_snapshots (
    comment_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    note_id TEXT NOT NULL,
    note_url TEXT,
    user_id TEXT NOT NULL,
    nickname TEXT,
    avatar_url TEXT,
    home_url TEXT,
    content TEXT,
    show_tag TEXT,
    like_count_raw TEXT NOT NULL,
    like_count_min INTEGER,
    upload_date TEXT NOT NULL,
    ip_location TEXT,
    pictures_json TEXT,
    collected_raw TEXT,
    imported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (comment_id, run_id),
    FOREIGN KEY (run_id) REFERENCES source_runs(run_id),
    FOREIGN KEY (note_id) REFERENCES note_refs(note_id),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

CREATE INDEX IF NOT EXISTS idx_comment_snapshots_note_id ON comment_snapshots(note_id);
CREATE INDEX IF NOT EXISTS idx_comment_snapshots_user_id ON comment_snapshots(user_id);
CREATE INDEX IF NOT EXISTS idx_comment_snapshots_run_id ON comment_snapshots(run_id);
CREATE INDEX IF NOT EXISTS idx_comment_snapshots_upload_date ON comment_snapshots(upload_date);
CREATE INDEX IF NOT EXISTS idx_comment_snapshots_show_tag ON comment_snapshots(show_tag);

CREATE TABLE IF NOT EXISTS analysis_jobs (
    job_id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_type TEXT NOT NULL CHECK (job_type IN ('note_analysis', 'comment_analysis', 'aggregation')),
    status TEXT NOT NULL CHECK (status IN ('pending', 'running', 'success', 'failed')),
    source_run_ids TEXT,
    started_at TEXT,
    finished_at TEXT,
    remark TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_analysis_jobs_job_type ON analysis_jobs(job_type);
CREATE INDEX IF NOT EXISTS idx_analysis_jobs_status ON analysis_jobs(status);

CREATE TABLE IF NOT EXISTS note_analysis_results (
    note_id TEXT PRIMARY KEY,
    analysis_job_id INTEGER,
    brand_name TEXT,
    category_name TEXT,
    product_name TEXT,
    effect_terms_json TEXT,
    skin_type_terms_json TEXT,
    skin_issue_terms_json TEXT,
    topic_terms_json TEXT,
    trend_topic TEXT,
    sentiment_label TEXT CHECK (sentiment_label IN ('positive', 'neutral', 'negative')),
    sentiment_score REAL,
    ocr_enhanced INTEGER NOT NULL DEFAULT 0 CHECK (ocr_enhanced IN (0, 1)),
    keyword_summary TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (note_id) REFERENCES notes(note_id) ON DELETE CASCADE,
    FOREIGN KEY (analysis_job_id) REFERENCES analysis_jobs(job_id)
);

CREATE INDEX IF NOT EXISTS idx_note_analysis_results_brand_name ON note_analysis_results(brand_name);
CREATE INDEX IF NOT EXISTS idx_note_analysis_results_category_name ON note_analysis_results(category_name);
CREATE INDEX IF NOT EXISTS idx_note_analysis_results_trend_topic ON note_analysis_results(trend_topic);
CREATE INDEX IF NOT EXISTS idx_note_analysis_results_sentiment_label ON note_analysis_results(sentiment_label);

CREATE TABLE IF NOT EXISTS comment_analysis_results (
    comment_id TEXT NOT NULL,
    run_id TEXT NOT NULL,
    analysis_job_id INTEGER,
    note_id TEXT NOT NULL,
    sentiment_label TEXT NOT NULL CHECK (sentiment_label IN ('positive', 'neutral', 'negative')),
    sentiment_score REAL,
    effect_terms_json TEXT,
    topic_terms_json TEXT,
    is_representative_sample INTEGER NOT NULL DEFAULT 0 CHECK (is_representative_sample IN (0, 1)),
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (comment_id, run_id),
    FOREIGN KEY (comment_id, run_id) REFERENCES comment_snapshots(comment_id, run_id) ON DELETE CASCADE,
    FOREIGN KEY (note_id) REFERENCES note_refs(note_id),
    FOREIGN KEY (analysis_job_id) REFERENCES analysis_jobs(job_id)
);

CREATE INDEX IF NOT EXISTS idx_comment_analysis_results_note_id ON comment_analysis_results(note_id);
CREATE INDEX IF NOT EXISTS idx_comment_analysis_results_sentiment_label ON comment_analysis_results(sentiment_label);

CREATE TABLE IF NOT EXISTS agg_entity_daily_stats (
    stat_date TEXT NOT NULL,
    dimension_type TEXT NOT NULL CHECK (dimension_type IN ('brand', 'category', 'effect', 'skin_type', 'skin_issue', 'trend_topic')),
    entity_name TEXT NOT NULL,
    note_count INTEGER NOT NULL DEFAULT 0,
    comment_count INTEGER NOT NULL DEFAULT 0,
    total_likes INTEGER NOT NULL DEFAULT 0,
    total_collects INTEGER NOT NULL DEFAULT 0,
    total_note_comments INTEGER NOT NULL DEFAULT 0,
    positive_count INTEGER NOT NULL DEFAULT 0,
    neutral_count INTEGER NOT NULL DEFAULT 0,
    negative_count INTEGER NOT NULL DEFAULT 0,
    analysis_job_id INTEGER,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (stat_date, dimension_type, entity_name),
    FOREIGN KEY (analysis_job_id) REFERENCES analysis_jobs(job_id)
);

CREATE INDEX IF NOT EXISTS idx_agg_entity_daily_stats_dimension ON agg_entity_daily_stats(dimension_type, entity_name);
CREATE INDEX IF NOT EXISTS idx_agg_entity_daily_stats_stat_date ON agg_entity_daily_stats(stat_date);

CREATE VIEW IF NOT EXISTS v_comments_latest AS
SELECT cs.*
FROM comment_snapshots cs
JOIN (
    SELECT comment_id, MAX(run_id) AS latest_run_id
    FROM comment_snapshots
    GROUP BY comment_id
) latest
    ON latest.comment_id = cs.comment_id
   AND latest.latest_run_id = cs.run_id;

CREATE VIEW IF NOT EXISTS v_note_comment_stats AS
SELECT
    n.note_id,
    n.title,
    n.author_user_id,
    n.comment_count AS note_comment_count,
    COUNT(vcl.comment_id) AS latest_crawled_comment_count,
    COUNT(DISTINCT vcl.user_id) AS latest_comment_user_count,
    MIN(vcl.upload_date) AS earliest_comment_date,
    MAX(vcl.upload_date) AS latest_comment_date
FROM notes n
LEFT JOIN v_comments_latest vcl
    ON vcl.note_id = n.note_id
GROUP BY
    n.note_id,
    n.title,
    n.author_user_id,
    n.comment_count;
