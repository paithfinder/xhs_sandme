# 小红书美妆分析平台数据库设计说明

## 1. 设计目标

本系统的数据来源为两份 Excel 文件：

- `xhs_notes_cleaned.xlsx`：存储小红书笔记主数据
- `xhs_comments.xlsx`：存储笔记评论明细数据

本次数据库设计的目标不是简单将 Excel 原样导入，而是构建一套适合平台查询、统计分析和趋势展示的结构化数据模型。结合当前毕设需求，数据库设计主要服务于以下目标：

1. 稳定保存笔记、评论、标签、业务用户和抓取批次等核心数据。
2. 保留评论的多批次抓取历史，避免后续分析时误判为重复脏数据。
3. 直接支撑首页、统计分析、热度分析、情感分析和趋势洞察等页面查询。
4. 在万级笔记、数万级评论的数据规模下，保持轻量、易部署、易维护。
5. 让数据库结构足够规范，便于论文中描述数据层设计。

综合开发成本、部署便利性和数据规模，系统选用 `SQLite` 作为数据库。

## 2. 关于登录认证的说明

本系统需要一个基础登录页面，但根据当前需求，登录认证不采用复杂权限表设计，也不单独在数据库中维护系统账户。平台登录采用“环境变量 + 后端校验”的轻量方案：

- 登录账号从环境变量读取，例如 `APP_ADMIN_USERNAME`
- 登录密码摘要或原始密码从环境变量读取，例如 `APP_ADMIN_PASSWORD_HASH`
- 前端登录页提交账号密码后，由后端接口校验
- 校验成功后签发登录态，可采用 `JWT` 或服务端 Session

因此，数据库仅负责保存业务分析数据，不承担系统账号管理职责。这种方式更适合当前毕设场景，结构更简单，开发和答辩都更好解释。

## 3. 数据源与现有数据特征

根据当前导入结果，数据库中的分析数据规模如下：

- `notes`：16189 条
- `comment_snapshots`：63173 条
- `v_comments_latest`：55579 条
- `users`：45249 条
- `note_tags`：57188 条
- `source_runs`：30 条

对原始数据分析后，得到以下关键结论：

1. `notes` 表中的 `note_id` 唯一性良好，可直接作为笔记主键。
2. `comments` 数据中存在同一 `comment_id` 在不同 `run_id` 中重复出现的情况，当前共有 `6948` 个评论跨批次重复，因此评论不能只用 `comment_id` 作为唯一键。
3. 评论数据中有 `72` 个 `note_id` 只出现在评论表中，而不存在于笔记主表中，因此需要引入中间引用表。
4. 标签字段本质上是组合文本，需要拆分为独立标签明细表，才能支持统计、筛选和排行榜功能。
5. 评论点赞字段存在 `10+`、`赞` 等非纯数字值，因此既要保留原始文本，也要提取可统计字段。

因此，本系统数据库采用“两级数据层”的设计方式：

1. 原始事实层：保存笔记、评论、标签、用户和抓取批次等基础数据。
2. 分析结果层：保存品牌、品类、功效、肤质、情感、趋势等离线分析结果，以及页面需要的聚合统计结果。

## 4. 总体设计思路

数据库设计遵循以下原则：

- 以笔记、评论、标签和业务用户为核心分析实体。
- 评论采用快照表设计，保留多批次抓取记录。
- 通过中间引用表解决评论存在但笔记主表缺失的问题。
- 使用视图提供“最新评论结果”和“按笔记聚合的评论统计结果”。
- 在原始数据层之上增加分析结果层，由第二阶段离线 ETL 统一写入。
- 在必要位置保留原始文本字段，避免信息损失。
- 对高频筛选、排序和分组字段建立索引，提高查询效率。

## 5. 概念结构设计

数据库核心实体关系如下：

```mermaid
erDiagram
    SOURCE_RUNS ||--o{ NOTE_REFS : creates
    SOURCE_RUNS ||--o{ COMMENT_SNAPSHOTS : imports
    USERS ||--o{ NOTES : publishes
    USERS ||--o{ COMMENT_SNAPSHOTS : writes
    NOTE_REFS ||--o| NOTES : maps
    NOTES ||--o{ NOTE_TAGS : contains
    NOTE_REFS ||--o{ COMMENT_SNAPSHOTS : receives
    ANALYSIS_JOBS ||--o{ NOTE_ANALYSIS_RESULTS : builds
    ANALYSIS_JOBS ||--o{ COMMENT_ANALYSIS_RESULTS : builds
    ANALYSIS_JOBS ||--o{ AGG_ENTITY_DAILY_STATS : aggregates
    NOTES ||--o| NOTE_ANALYSIS_RESULTS : enriches
    COMMENT_SNAPSHOTS ||--o| COMMENT_ANALYSIS_RESULTS : enriches
```

其中：

- `users` 表用于统一管理笔记作者与评论用户。
- `note_refs` 表用于收纳所有出现过的笔记编号，解决评论引用缺失问题。
- `notes` 表保存完整笔记主数据。
- `note_tags` 表保存拆分后的标签明细。
- `comment_snapshots` 表保存评论抓取快照。
- `source_runs` 表保存导入和抓取批次信息。
- `analysis_jobs` 表记录第二阶段分析任务执行情况。
- `note_analysis_results` 表保存逐条笔记的品牌、品类、功效、肤质、情感和趋势识别结果。
- `comment_analysis_results` 表保存逐条评论的情感与主题识别结果。
- `agg_entity_daily_stats` 表保存页面常用的日粒度聚合统计结果。
- `v_comments_latest` 与 `v_note_comment_stats` 为前端查询服务。

## 6. 逻辑结构设计

### 6.1 source_runs 表

用途：记录数据导入与抓取批次，用于区分评论的多次抓取结果和笔记导入批次。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `run_id` | TEXT | PK | 批次编号 |
| `source_name` | TEXT | NOT NULL | 数据来源，取值为 `notes` 或 `comments` |
| `source_file` | TEXT |  | 来源文件路径 |
| `imported_at` | TEXT | NOT NULL | 导入时间 |
| `row_count` | INTEGER |  | 本批次记录数 |
| `remark` | TEXT |  | 备注信息 |

### 6.2 users 表

用途：统一管理笔记作者和评论用户信息。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `user_id` | TEXT | PK | 业务用户唯一标识 |
| `latest_nickname` | TEXT |  | 最新昵称 |
| `latest_avatar_url` | TEXT |  | 最新头像地址 |
| `latest_home_url` | TEXT |  | 最新主页地址 |
| `first_seen_at` | TEXT |  | 首次出现时间 |
| `last_seen_at` | TEXT |  | 最后出现时间 |
| `note_count` | INTEGER | NOT NULL | 发布笔记数 |
| `comment_count` | INTEGER | NOT NULL | 发表评论数 |

说明：由于业务用户昵称、头像、主页链接可能变化，因此表中保存的是“最新状态”，不记录完整历史版本。

### 6.3 note_refs 表

用途：存储所有出现过的笔记编号，作为评论与笔记之间的统一引用入口。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `note_id` | TEXT | PK | 笔记唯一标识 |
| `latest_note_url` | TEXT |  | 最新笔记链接 |
| `first_seen_source` | TEXT | NOT NULL | 首次来源，`notes` 或 `comments` |
| `first_seen_run_id` | TEXT | FK | 首次出现的批次编号 |
| `created_at` | TEXT | NOT NULL | 创建时间 |

说明：该表是为了解决“评论中存在该笔记，但笔记主表中不存在”的引用缺口。

### 6.4 notes 表

用途：保存笔记主数据，是平台分析的核心事实表之一。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `note_id` | TEXT | PK/FK | 笔记编号 |
| `note_url` | TEXT | UNIQUE | 笔记链接 |
| `note_type` | TEXT | NOT NULL | 笔记类型 |
| `author_user_id` | TEXT | FK | 作者编号 |
| `author_nickname` | TEXT |  | 作者昵称 |
| `author_avatar_url` | TEXT |  | 作者头像 |
| `author_home_url` | TEXT |  | 作者主页 |
| `title` | TEXT |  | 标题 |
| `description` | TEXT |  | 描述文本 |
| `main_text` | TEXT | NOT NULL | 主文本内容 |
| `liked_count` | INTEGER | NOT NULL | 点赞数 |
| `collected_count` | INTEGER | NOT NULL | 收藏数 |
| `comment_count` | INTEGER | NOT NULL | 评论数 |
| `beauty_relation` | TEXT | NOT NULL | 美妆相关性 |
| `upload_date` | TEXT |  | 发布时间 |
| `img_ocr_text` | TEXT |  | 原始 OCR 文本 |
| `img_ocr_text_fixed` | TEXT |  | 修复后的 OCR 文本 |
| `img_ocr_confidence` | TEXT |  | OCR 置信度 |
| `created_at` | TEXT | NOT NULL | 创建时间 |
| `updated_at` | TEXT | NOT NULL | 更新时间 |

### 6.5 note_tags 表

用途：对笔记标签进行拆分和规范化，支撑标签统计、分类检索和主题聚类分析。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `note_id` | TEXT | PK/FK | 笔记编号 |
| `tag_order` | INTEGER | PK | 标签顺序 |
| `tag_name` | TEXT | NOT NULL | 标签名称 |
| `created_at` | TEXT | NOT NULL | 创建时间 |

说明：原始数据中的 `tags` 为组合文本，如 `#单眼皮如何画眼妆 | #烟熏妆`。拆分后写入该表，便于标签维度统计。

### 6.6 comment_snapshots 表

用途：保存评论快照，是评论分析、情感分析和趋势分析的核心事实表。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `comment_id` | TEXT | PK | 评论编号 |
| `run_id` | TEXT | PK/FK | 抓取批次编号 |
| `note_id` | TEXT | FK | 所属笔记编号 |
| `note_url` | TEXT |  | 所属笔记链接 |
| `user_id` | TEXT | FK | 评论用户编号 |
| `nickname` | TEXT |  | 评论用户昵称 |
| `avatar_url` | TEXT |  | 评论用户头像 |
| `home_url` | TEXT |  | 评论用户主页 |
| `content` | TEXT |  | 评论内容 |
| `show_tag` | TEXT |  | 评论标识，如作者评论、回复评论 |
| `like_count_raw` | TEXT | NOT NULL | 点赞原始文本 |
| `like_count_min` | INTEGER |  | 可统计的最小点赞值 |
| `upload_date` | TEXT | NOT NULL | 评论发布时间 |
| `ip_location` | TEXT |  | IP 属地 |
| `pictures_json` | TEXT |  | 评论图片信息 |
| `collected_raw` | TEXT |  | 收藏相关原始信息 |
| `imported_at` | TEXT | NOT NULL | 入库时间 |

说明：本表采用 `(comment_id, run_id)` 联合主键，以完整保留同一评论在不同抓取批次中的快照记录。

### 6.7 analysis_jobs 表

用途：记录第二阶段离线分析任务执行情况，用于标记品牌识别、情感分析和聚合统计的生成批次。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `job_id` | INTEGER | PK | 分析任务编号 |
| `job_type` | TEXT | NOT NULL | 任务类型，如笔记分析、评论分析、聚合统计 |
| `status` | TEXT | NOT NULL | 执行状态 |
| `source_run_ids` | TEXT |  | 本次分析依赖的数据批次 |
| `started_at` | TEXT |  | 开始时间 |
| `finished_at` | TEXT |  | 完成时间 |
| `remark` | TEXT |  | 备注信息 |
| `created_at` | TEXT | NOT NULL | 创建时间 |

说明：该表用于把“原始导入”和“分析产物生成”区分开，便于后续追踪哪一批分析结果来源于哪次离线处理。

### 6.8 note_analysis_results 表

用途：保存逐条笔记的结构化分析结果，是统计分析、热度分析、情感分析和趋势洞察页的核心结果表。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `note_id` | TEXT | PK/FK | 笔记编号 |
| `analysis_job_id` | INTEGER | FK | 分析任务编号 |
| `brand_name` | TEXT |  | 识别出的品牌名 |
| `category_name` | TEXT |  | 识别出的品类名 |
| `product_name` | TEXT |  | 识别出的产品名 |
| `effect_terms_json` | TEXT |  | 功效词集合 |
| `skin_type_terms_json` | TEXT |  | 肤质词集合 |
| `skin_issue_terms_json` | TEXT |  | 肌肤问题词集合 |
| `topic_terms_json` | TEXT |  | 主题关键词集合 |
| `trend_topic` | TEXT |  | 趋势主题归类 |
| `sentiment_label` | TEXT |  | 笔记情感标签 |
| `sentiment_score` | REAL |  | 笔记情感分值 |
| `ocr_enhanced` | INTEGER | NOT NULL | 是否由 OCR 信息增强 |
| `keyword_summary` | TEXT |  | 关键词摘要 |
| `updated_at` | TEXT | NOT NULL | 更新时间 |

说明：该表是原始笔记数据和业务页面之间最关键的桥梁。首页之外的大多数分析页，不应直接从 `notes.main_text` 现场提取品牌、品类和功效，而应优先基于本表查询。

### 6.9 comment_analysis_results 表

用途：保存逐条评论的分析结果，主要支撑情感分析页、评论样本展示和口碑分析。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `comment_id` | TEXT | PK/FK | 评论编号 |
| `run_id` | TEXT | PK/FK | 抓取批次编号 |
| `analysis_job_id` | INTEGER | FK | 分析任务编号 |
| `note_id` | TEXT | FK | 所属笔记编号 |
| `sentiment_label` | TEXT | NOT NULL | 评论情感标签 |
| `sentiment_score` | REAL |  | 评论情感分值 |
| `effect_terms_json` | TEXT |  | 评论中涉及的功效词 |
| `topic_terms_json` | TEXT |  | 评论主题词 |
| `is_representative_sample` | INTEGER | NOT NULL | 是否作为代表样本 |
| `updated_at` | TEXT | NOT NULL | 更新时间 |

说明：该表不取代 `comment_snapshots`，而是作为其结构化分析结果层。这样评论原文、评论快照和评论情感结果能够解耦，查询更稳定。

### 6.10 agg_entity_daily_stats 表

用途：保存品牌、品类、功效、肤质、问题和趋势主题的日粒度聚合统计结果，供首页、热度分析和趋势分析直接读取。

| 字段名 | 类型 | 约束 | 说明 |
|---|---|---|---|
| `stat_date` | TEXT | PK | 统计日期 |
| `dimension_type` | TEXT | PK | 统计维度类型 |
| `entity_name` | TEXT | PK | 统计对象名称 |
| `note_count` | INTEGER | NOT NULL | 笔记数量 |
| `comment_count` | INTEGER | NOT NULL | 评论数量 |
| `total_likes` | INTEGER | NOT NULL | 点赞总数 |
| `total_collects` | INTEGER | NOT NULL | 收藏总数 |
| `total_note_comments` | INTEGER | NOT NULL | 笔记评论总数 |
| `positive_count` | INTEGER | NOT NULL | 正向数量 |
| `neutral_count` | INTEGER | NOT NULL | 中性数量 |
| `negative_count` | INTEGER | NOT NULL | 负向数量 |
| `analysis_job_id` | INTEGER | FK | 分析任务编号 |
| `updated_at` | TEXT | NOT NULL | 更新时间 |

说明：该表属于聚合结果缓存层，适合支撑日趋势、Top 榜、情感对比等高频查询，避免页面每次访问时从原始明细全量现算。

## 7. 视图设计

### 7.1 v_comments_latest

用途：保留每个 `comment_id` 的最新一条抓取记录，供前端页面和接口直接查询。

设计意义：

- 屏蔽多批次抓取带来的重复问题。
- 简化前端和接口层去重逻辑。
- 保证统计页面默认展示最新评论结果。

### 7.2 v_note_comment_stats

用途：按笔记粒度汇总评论统计结果，服务首页指标卡片、热度分析和趋势分析。

核心统计项包括：

- 笔记原始评论数
- 最新抓取评论数
- 评论用户去重数
- 最早评论时间
- 最新评论时间

## 8. 索引设计

为了提高系统响应效率，数据库对以下字段建立索引：

- `notes(author_user_id)`
- `notes(upload_date)`
- `notes(beauty_relation)`
- `notes(note_type)`
- `note_tags(tag_name)`
- `comment_snapshots(note_id)`
- `comment_snapshots(user_id)`
- `comment_snapshots(run_id)`
- `comment_snapshots(upload_date)`
- `comment_snapshots(show_tag)`
- `note_analysis_results(brand_name)`
- `note_analysis_results(category_name)`
- `note_analysis_results(trend_topic)`
- `note_analysis_results(sentiment_label)`
- `comment_analysis_results(note_id)`
- `comment_analysis_results(sentiment_label)`
- `agg_entity_daily_stats(dimension_type, entity_name)`
- `agg_entity_daily_stats(stat_date)`

这些索引主要服务于以下典型查询：

1. 按时间统计笔记或评论趋势。
2. 按标签、品类、品牌进行分组查询。
3. 按用户查看相关笔记和评论。
4. 按笔记查看评论详情。
5. 按抓取批次分析评论覆盖情况。
6. 按品牌、品类、功效等维度加载趋势图和情感统计图。

## 9. 数据入库与清洗规则

本系统的数据导入脚本为 [build_xhs_sqlite.py](/G:/开源项目/xhs_web/database/build_xhs_sqlite.py)，主要规则如下：

### 9.1 第一阶段：原始数据入库

1. Excel 按字符串读取，避免字段类型误判。
2. 日期统一转换为 `YYYY-MM-DD` 格式。
3. 笔记互动数字段尽量转换为整数。
4. 评论点赞同时保留原值 `like_count_raw` 与可统计值 `like_count_min`。
5. 笔记标签按 `|` 拆分并去除 `#` 后写入 `note_tags`。
6. 用户主页链接规范化处理，减少重复。
7. 评论数据按 `(comment_id, run_id)` 保存，避免覆盖历史记录。

### 9.2 第二阶段：离线分析结果入库

在原始数据入库完成后，需执行第二阶段离线 ETL，将结构化分析结果写入结果层表：

1. 基于笔记文本、OCR 文本和规则词典生成 `note_analysis_results`。
2. 基于最新评论或评论快照生成 `comment_analysis_results`。
3. 基于结果表和原始互动数据生成 `agg_entity_daily_stats`。
4. 将每次分析任务登记到 `analysis_jobs`，用于追踪结果来源。

这一步是把系统从“能查原始数据”提升为“能稳定支撑分析页面”的关键环节。

## 10. 数据库设计对平台功能的支撑

- 首页：读取 `notes`、`v_note_comment_stats` 与 `agg_entity_daily_stats` 生成指标卡片、趋势图和排行数据。
- 统计分析：优先基于 `note_analysis_results` 与 `note_tags` 做品类、功效、肤质和问题统计。
- 热度分析：基于 `note_analysis_results`、`agg_entity_daily_stats`、`liked_count`、`collected_count` 和 `comment_count` 实现热度排行与时间分析。
- 情感分析：基于 `note_analysis_results` 与 `comment_analysis_results` 进行品牌、品类与功效情感展示。
- 趋势洞察：结合 `note_analysis_results`、`upload_date`、OCR 文本和样本明细展示主题演化与证据链。

## 11. 小结

本数据库设计采用 `SQLite` 作为核心存储，围绕原始事实层与分析结果层建立了较完整的分析型数据结构。原始层负责保存笔记、评论、标签、用户和抓取批次，结果层负责保存品牌、品类、功效、肤质、情感和趋势等结构化结果及聚合统计结果。登录认证采用环境变量和后端校验的轻量方式，不额外增加数据库认证表，从而保持了数据库本身的简洁性。该设计既满足平台展示与统计分析需求，又兼顾部署简单、开发成本低和论文表达清晰等优点，适合作为毕业设计平台的数据支撑层。
