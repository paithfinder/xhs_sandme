# 小红书美妆分析平台

小红书美妆分析平台是一个面向毕业设计展示场景的数据可视化系统。项目基于本仓库 `docs` 目录中的系统设计方案实现，采用前后端分离架构，将 Excel 原始数据导入 SQLite，并通过 FastAPI 提供查询接口，前端使用 Vue 3、TypeScript、Tailwind CSS 和 ECharts 完成数据展示。

当前版本优先保证“能登录、能查询、能展示、能答辩演示”。系统已经实现登录页、平台概览、统计分析、热度分析、情感分析、趋势洞察和笔记详情页，并为后续扩展更精细的品牌词典、情感词典、筛选条件和分析算法预留了接口与数据结构。

## 技术栈

| 层级 | 技术 | 说明 |
|---|---|---|
| 前端 | Vue 3、TypeScript、Vite | 页面开发与构建 |
| 样式 | Tailwind CSS | 设计令牌、布局、卡片和响应式样式 |
| 图表 | ECharts | 趋势图、柱状图、饼图、堆叠图 |
| 状态 | Pinia | 登录态、系统状态 |
| 路由 | Vue Router | 登录页、业务页和详情页路由 |
| 请求 | Axios | 调用 FastAPI 接口 |
| 后端 | FastAPI | REST API、登录认证、数据查询 |
| 数据库 | SQLite | 原始数据、分析结果、聚合统计 |
| 数据处理 | Python | Excel 入库、规则分析和聚合缓存 |
| 包管理 | pnpm | 前端依赖管理 |

## 目录结构

```text
xhs_web/
  backend/
    app/
      api/routes/        接口路由
      core/              配置、数据库连接、认证工具
      services/          数据查询、分析缓存初始化
      main.py            FastAPI 入口
    .env.example         后端环境变量示例
    requirements.txt     后端依赖
  frontend/
    src/
      api/modules/       前端接口封装
      components/        基础组件、业务组件、布局组件
      layouts/           登录布局、主应用布局
      router/            路由配置和登录守卫
      stores/            Pinia 状态
      styles/            全局样式和设计令牌
      types/             接口类型定义
      views/             页面视图
    package.json
    pnpm-lock.yaml
    vite.config.ts
  database/
    build_xhs_sqlite.py  Excel 入库脚本
    sqlite_schema.sql    SQLite 表结构
    xhs_analytics.sqlite3 当前数据库
  docs/
    database-design.md
    system-design-vue3.md
    ui-tailwind-guidelines.md
  excel/
    xhs_notes_cleaned.xlsx
    xhs_comments.xlsx
  start.bat              Windows 一键启动脚本
  start.sh               Bash 一键启动脚本
```

## 一键启动

Windows：

```powershell
cd G:\开源项目\xhs_web
.\start.bat
```

Git Bash / macOS / Linux：

```bash
cd /path/to/xhs_web
bash ./start.sh
```

一键启动脚本会检查后端依赖和前端 pnpm 依赖，缺失时自动安装，然后同时启动：

| 服务 | 地址 |
|---|---|
| 后端 API | `http://127.0.0.1:8000` |
| 前端页面 | `http://127.0.0.1:5174` |
| FastAPI 文档 | `http://127.0.0.1:8000/docs` |

默认登录账号：

```text
账号：admin
密码：admin123
```

## 手动启动

### 启动后端

```powershell
cd G:\开源项目\xhs_web
python -m pip install -r backend\requirements.txt
cd backend
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

后端启动时会执行平台初始化检查。如果分析结果表为空，会自动基于现有 `notes`、`comment_snapshots`、`note_tags` 等表补齐：

- `note_analysis_results`
- `comment_analysis_results`
- `agg_entity_daily_stats`

### 启动前端

```powershell
cd G:\开源项目\xhs_web\frontend
pnpm install
pnpm dev
```

前端开发服务默认端口为 `5174`。打开：

```text
http://127.0.0.1:5174
```

## 环境配置

### 后端配置

后端配置示例文件为 `backend/.env.example`。如果需要修改默认账号、数据库路径或 CORS，可以复制为 `backend/.env`。

| 变量 | 默认值 | 说明 |
|---|---|---|
| `APP_ENV` | `development` | 运行环境 |
| `APP_NAME` | `小红书美妆分析平台` | FastAPI 应用名称 |
| `APP_CORS_ORIGINS` | `http://localhost:5174,http://127.0.0.1:5174` | 允许跨域访问的前端地址 |
| `APP_DATABASE_PATH` | `../database/xhs_analytics.sqlite3` | SQLite 数据库路径 |
| `APP_ADMIN_USERNAME` | `admin` | 登录账号 |
| `APP_ADMIN_PASSWORD` | `admin123` | 明文开发密码 |
| `APP_ADMIN_PASSWORD_HASH` | 空 | 可选密码摘要，支持 `sha256:<hash>` |
| `APP_JWT_SECRET` | `change-this-secret-in-production` | 登录令牌签名密钥 |
| `APP_ACCESS_TOKEN_EXPIRES_MINUTES` | `480` | 登录令牌有效分钟数 |

### 前端配置

前端配置示例文件为 `frontend/.env.example`。可复制为 `frontend/.env`。

| 变量 | 默认值 | 说明 |
|---|---|---|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000/api` | 前端请求的 API 基础地址 |

## 页面功能说明

### 登录页

路由：`/login`

登录页是系统入口，采用左右双栏布局。左侧展示平台定位、能力标签和视觉介绍，右侧提供账号密码登录表单。

主要功能：

- 输入管理员账号和密码
- 调用 `POST /api/auth/login`
- 登录成功后保存本地 token
- 自动跳转到 `/dashboard`
- 登录失败时展示错误提示

### 平台概览

路由：`/dashboard`

平台概览用于答辩开场展示系统整体数据规模和关键趋势。

主要功能：

- 展示有效笔记数、最新评论数、识别品牌数、识别品类数
- 展示作者覆盖、标签数、平均点赞、平均收藏和数据时间跨度
- 展示笔记发布时间趋势
- 展示热门品牌 Top 榜
- 展示热门品类 Top 榜
- 展示整体情感分布
- 提供品牌榜单表格

主要接口：

- `GET /api/dashboard/overview`
- `GET /api/dashboard/trend`
- `GET /api/dashboard/top-brands`
- `GET /api/dashboard/top-categories`
- `GET /api/dashboard/sentiment-summary`

### 统计分析

路由：`/statistics`

统计分析页用于展示基础内容统计和用户关注主题。

主要功能：

- 品类讨论数量统计
- 功效需求关键词统计
- 肤质分布统计
- 肌肤问题分布统计
- 标签热度云式展示
- 品类排行表
- 功效关键词排行表

主要接口：

- `GET /api/statistics/categories`
- `GET /api/statistics/effects`
- `GET /api/statistics/skin-types`
- `GET /api/statistics/tags`

### 热度分析

路由：`/heat`

热度分析页用于说明品牌、产品和笔记类型在互动层面的表现。

主要功能：

- 展示互动热度趋势
- 展示不同笔记类型的平均点赞、收藏、评论
- 展示品牌热度排行
- 展示产品或标题热度排行
- 使用综合热度值辅助排序

热度值当前按以下思路计算：

```text
热度值 = 点赞数 + 收藏数 * 2 + 评论数 * 3
```

主要接口：

- `GET /api/heat/brands`
- `GET /api/heat/products`
- `GET /api/heat/note-types`
- `GET /api/heat/timeline`

### 情感分析

路由：`/sentiment`

情感分析页用于展示品牌、品类和功效相关的口碑倾向。

主要功能：

- 品牌维度正向、中性、负向分布
- 品类维度正向、中性、负向分布
- 功效词维度情感构成
- 正向评论样本展示
- 负向评论样本展示

当前情感分析采用规则词典方法，优先保证可解释性，适合毕业设计答辩说明。后续可以替换为更复杂的情感模型。

主要接口：

- `GET /api/sentiment/brands`
- `GET /api/sentiment/categories`
- `GET /api/sentiment/effects`
- `GET /api/sentiment/samples`

### 趋势洞察

路由：`/trends`

趋势洞察页用于展示 OCR 补充价值、主题演化和证据样本。

主要功能：

- OCR 覆盖笔记数量
- OCR 增强笔记数量
- OCR 增强覆盖率
- 趋势主题时间线
- 典型笔记样本
- 典型评论样本
- 点击样本进入笔记详情页

主要接口：

- `GET /api/trends/ocr-summary`
- `GET /api/trends/topic-timeline`
- `GET /api/trends/note-samples`
- `GET /api/trends/comment-samples`

### 笔记详情

路由：`/notes/:id`

笔记详情页用于展示单条笔记的原始内容、互动指标、结构化分析结果和评论样本。

主要功能：

- 展示笔记标题、作者、发布时间、笔记类型
- 展示点赞、收藏、评论指标
- 展示正文摘要
- 展示品牌、品类、趋势主题和情感标签
- 展示功效词、肤质词、肌肤问题词和主题词
- 展示最新评论样本

主要接口：

- `GET /api/notes/{note_id}`
- `GET /api/notes/{note_id}/comments`
- `GET /api/notes/{note_id}/analysis`

## 接口说明

所有业务接口默认前缀为 `/api`。除登录接口外，其他接口都需要携带登录后返回的 Bearer Token。

请求头示例：

```http
Authorization: Bearer <access_token>
```

### 健康检查

| 方法 | 路径 | 是否登录 | 说明 |
|---|---|---|---|
| `GET` | `/health` | 否 | 检查后端服务是否可用 |

返回示例：

```json
{
  "status": "ok",
  "environment": "development"
}
```

### 认证接口

| 方法 | 路径 | 是否登录 | 说明 |
|---|---|---|---|
| `POST` | `/api/auth/login` | 否 | 登录并返回 access token |
| `GET` | `/api/auth/me` | 是 | 获取当前登录用户 |

登录请求示例：

```json
{
  "username": "admin",
  "password": "admin123"
}
```

登录返回示例：

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 28800,
  "user": {
    "username": "admin",
    "displayName": "平台管理员"
  }
}
```

### 系统接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/system/status` | 返回分析缓存是否就绪、分析记录数和最近任务状态 |

返回字段说明：

| 字段 | 说明 |
|---|---|
| `analysisReady` | 分析缓存是否已经可用 |
| `noteAnalysisCount` | 笔记分析结果数量 |
| `commentAnalysisCount` | 评论分析结果数量 |
| `aggregateCount` | 聚合统计结果数量 |
| `latestJob` | 最近一次分析任务 |

### 首页接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/dashboard/overview` | 核心指标卡和摘要数据 |
| `GET` | `/api/dashboard/trend` | 笔记发布时间趋势 |
| `GET` | `/api/dashboard/top-brands` | 热门品牌 Top 列表 |
| `GET` | `/api/dashboard/top-categories` | 热门品类 Top 列表 |
| `GET` | `/api/dashboard/sentiment-summary` | 整体情感分布 |

### 统计分析接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/statistics/categories` | 品类统计 |
| `GET` | `/api/statistics/effects` | 功效词统计 |
| `GET` | `/api/statistics/skin-types` | 肤质和肌肤问题统计 |
| `GET` | `/api/statistics/tags` | 热门标签统计 |

### 热度分析接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/heat/brands` | 品牌热度排行 |
| `GET` | `/api/heat/products` | 产品或标题热度排行 |
| `GET` | `/api/heat/note-types` | 不同笔记类型互动差异 |
| `GET` | `/api/heat/timeline` | 热度时间线 |

### 情感分析接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/sentiment/brands` | 品牌情感分布 |
| `GET` | `/api/sentiment/categories` | 品类情感分布 |
| `GET` | `/api/sentiment/effects` | 功效词情感分布 |
| `GET` | `/api/sentiment/samples` | 评论情感样本 |

### 趋势洞察接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/trends/ocr-summary` | OCR 覆盖和增强统计 |
| `GET` | `/api/trends/topic-timeline` | 趋势主题时间线 |
| `GET` | `/api/trends/note-samples` | 典型笔记样本 |
| `GET` | `/api/trends/comment-samples` | 典型评论样本 |

### 笔记详情接口

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/notes/{note_id}` | 笔记基础信息、互动指标和结构化分析字段 |
| `GET` | `/api/notes/{note_id}/comments` | 笔记最新评论样本 |
| `GET` | `/api/notes/{note_id}/analysis` | 笔记品牌、品类、功效、肤质、情感和 OCR 增强结果 |

## 数据库说明

当前数据库文件为：

```text
database/xhs_analytics.sqlite3
```

### 原始事实层

| 表或视图 | 说明 |
|---|---|
| `source_runs` | 数据导入和评论抓取批次 |
| `users` | 笔记作者和评论用户 |
| `note_refs` | 所有出现过的笔记编号 |
| `notes` | 笔记主数据 |
| `note_tags` | 拆分后的笔记标签 |
| `comment_snapshots` | 评论抓取快照 |
| `v_comments_latest` | 每个评论的最新快照视图 |
| `v_note_comment_stats` | 笔记维度评论统计视图 |

### 分析结果层

| 表 | 说明 |
|---|---|
| `analysis_jobs` | 分析任务记录 |
| `note_analysis_results` | 笔记级品牌、品类、功效、肤质、主题和情感结果 |
| `comment_analysis_results` | 评论级情感、功效和主题结果 |
| `agg_entity_daily_stats` | 品牌、品类、功效、肤质、问题和趋势主题的日粒度聚合 |

### 当前验证过的数据量

| 数据项 | 数量 |
|---|---:|
| `notes` | 16189 |
| `v_comments_latest` | 55579 |
| `note_analysis_results` | 16189 |
| `comment_analysis_results` | 63173 |
| `agg_entity_daily_stats` | 15366 |

## 数据分析规则说明

当前版本为了保证系统可运行和结果可解释，使用规则词典进行结构化分析。

主要规则位于：

```text
backend/app/services/bootstrap.py
```

当前包含：

- 品牌识别规则：如 `JOOCYEE`、`完美日记`、`花西子`、`橘朵`、`M·A·C` 等
- 品类识别规则：如眼妆、唇妆、底妆、面部修饰、眉部、睫毛、护肤、妆容风格
- 功效词规则：如显白、持妆、自然、放大双眼、减龄、高级感、遮瑕等
- 肤质词规则：如干皮、油皮、混油、混干、敏感肌等
- 肌肤问题规则：如暗沉、黑眼圈、痘痘、闭口、毛孔、卡粉、脱妆等
- 趋势主题规则：如国风复古、妆教教程、日常通勤、氛围感妆容、产品测评等
- 情感词规则：正向词和负向词计数后生成 `positive`、`neutral`、`negative`

这套规则适合毕业设计中解释“如何从文本中得到可视化指标”。如果后续需要提升准确率，可以将规则词典扩展为外部配置文件，或替换为更复杂的 NLP 模型。

## 构建与验证

### 前端构建

```powershell
cd G:\开源项目\xhs_web\frontend
pnpm build
```

构建成功后会输出到：

```text
frontend/dist
```

说明：ECharts 作为大型图表库，构建时可能提示 `echarts` chunk 超过 500KB。这是体积提醒，不影响运行。当前已通过 Vite `manualChunks` 将 ECharts 拆分为独立 chunk。

### 后端导入检查

```powershell
cd G:\开源项目\xhs_web\backend
python -B -c "from app.main import app; print(app.title); print(len(app.routes))"
```

### 接口烟雾测试

```powershell
cd G:\开源项目\xhs_web\backend
@'
from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    login = client.post('/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
    print('login', login.status_code)
    token = login.json().get('access_token')
    headers = {'Authorization': f'Bearer {token}'}
    for path in [
        '/api/system/status',
        '/api/dashboard/overview',
        '/api/dashboard/top-brands',
        '/api/statistics/categories',
        '/api/heat/brands',
        '/api/sentiment/samples',
        '/api/trends/note-samples',
    ]:
        response = client.get(path, headers=headers)
        print(path, response.status_code)
'@ | python -B -
```

## 常见问题

### 访问前端后接口报跨域错误

请确认前端地址是：

```text
http://127.0.0.1:5174
```

如果你改了前端端口，需要同步修改后端 `.env`：

```text
APP_CORS_ORIGINS=http://localhost:新端口,http://127.0.0.1:新端口
```

### 登录失败

默认账号是：

```text
admin / admin123
```

如果创建了 `backend/.env`，请检查：

```text
APP_ADMIN_USERNAME
APP_ADMIN_PASSWORD
APP_ADMIN_PASSWORD_HASH
```

### 前端依赖安装后提示 pnpm ignored build scripts

`pnpm install` 可能提示 `Ignored build scripts: esbuild`。如果本机策略导致 Vite 构建失败，可以执行：

```powershell
cd G:\开源项目\xhs_web\frontend
pnpm approve-builds
```

然后允许 `esbuild` 的构建脚本。

### SQLite 初始化时较慢

后端首次启动时，如果分析结果表为空，会自动补齐分析缓存。当前数据量包含 1.6 万条笔记和 6.3 万条评论，首次初始化可能需要等待一小段时间。

### 终端中文乱码

仓库中前端源码和文档默认按 UTF-8 保存。终端显示乱码不代表文件损坏，修改文件时请显式使用 UTF-8 编码。

## 后续可扩展方向

- 增加页面筛选条件，例如时间范围、品牌、品类、情感标签
- 将规则词典从代码中抽离为 JSON 或 YAML 配置
- 增加导出图表或导出表格功能
- 增加论文静态图生成脚本
- 增加更精细的情感分析算法
- 增加品牌、品类、功效词的人工校正规则
- 增加更多笔记详情跳转和样本证据链
