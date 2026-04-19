# 小红书美妆分析平台系统设计方案（Vue 3 + TypeScript + Tailwind CSS 细化版）

## 1. 方案复核后的最终结论

结合当前毕设目标、数据规模和你提出的新要求，系统最终建议采用如下方案：

- 前端：`Vue 3 + TypeScript + Vite + Tailwind CSS + ECharts + Pinia + Vue Router`
- 后端：`FastAPI`
- 数据分析：`Python + pandas + jieba + matplotlib + seaborn + wordcloud`
- 数据存储：`SQLite`
- 登录方式：`环境变量 + 后端登录校验`

与之前版本相比，这一版方案做了 3 个关键优化：

1. 增加了基础登录页，满足平台入口控制需求。
2. 不再设计复杂权限系统，仅保留基础认证逻辑，降低开发复杂度。
3. 将前端视觉规范进一步细化，统一风格、配色、布局和组件规则，确保整体 UI 更完整、更好看。

## 2. 系统总体定位

本系统的本质是一个“美妆内容分析展示平台”，核心不是在线数据处理，而是离线分析结果的可视化呈现。因此页面不需要做成复杂后台管理系统，而应该聚焦以下目标：

- 页面结构清晰，能支撑答辩展示
- 图表和榜单信息密度高，但不显杂乱
- 支持筛选、查询、详情查看和样本展示
- 视觉风格统一，具备一定产品感
- 登录后进入分析平台，形成完整系统闭环

## 3. 最终技术方案

### 3.1 前端技术栈

| 分类 | 技术 | 说明 |
|---|---|---|
| 构建工具 | `Vite` | 启动快、构建轻量 |
| 前端框架 | `Vue 3` | 使用 Composition API 组织逻辑 |
| 开发语言 | `TypeScript` | 保证接口和组件类型安全 |
| 路由管理 | `Vue Router` | 管理登录页和业务页面 |
| 状态管理 | `Pinia` | 管理登录状态、筛选条件和缓存数据 |
| 样式方案 | `Tailwind CSS` | 用设计令牌统一视觉体系 |
| 图表库 | `ECharts` | 负责所有动态图表展示 |
| 网络请求 | `Axios` | 调用后端接口 |

### 3.2 后端技术栈

| 分类 | 技术 | 说明 |
|---|---|---|
| 后端框架 | `FastAPI` | 更适合前后端分离接口开发 |
| 运行语言 | `Python` | 与分析脚本语言一致 |
| 数据访问 | `sqlite3` 或 `SQLAlchemy` | 面向 SQLite 查询 |
| 数据库 | `SQLite` | 轻量、方便部署、足够支撑当前数据量 |
| 认证方式 | 环境变量校验 | 不引入复杂用户权限表 |

### 3.3 数据分析技术栈

| 分类 | 技术 | 说明 |
|---|---|---|
| 数据处理 | `pandas` | 清洗、聚合与统计分析 |
| 文本分词 | `jieba` | 关键词和主题提取 |
| Excel 处理 | `openpyxl` | 原始数据读写 |
| 论文静态图 | `matplotlib`、`seaborn` | 生成论文所需图表 |
| 词云生成 | `wordcloud` | 生成功效词、问题词云 |
| 情感分析 | 情感词典 + 规则方法 | 可解释、适合毕设实现 |

## 4. 系统架构设计

系统整体采用前后端分离结构，可划分为 4 层：

1. 数据源层
2. 数据分析层
3. 接口服务层
4. 前端表现层

```mermaid
flowchart LR
    A["数据源层\nExcel 原始数据"] --> B["数据分析层\nPython + pandas + jieba + OCR修复 + 情感分析"]
    B --> C["数据存储层\nSQLite"]
    C --> D["接口服务层\nFastAPI + 登录校验"]
    D --> E["前端表现层\nVue 3 + TypeScript + Tailwind CSS + ECharts"]
```

### 4.1 数据源层

数据源层包括：

- `xhs_notes_cleaned.xlsx`
- `xhs_comments.xlsx`

### 4.2 数据分析层

该层负责：

- 数据清洗与缺失值处理
- OCR 文本修复与补充
- 标签拆分与关键词提取
- 情感极性分析
- 趋势分析与样本筛选
- 将笔记级分析结果写入 `note_analysis_results`
- 将评论级分析结果写入 `comment_analysis_results`
- 将页面常用聚合结果写入 `agg_entity_daily_stats`

此部分仍然建议采用离线脚本执行，不单独做页面。

### 4.3 接口服务层

该层由 `FastAPI` 实现，负责：

- 登录认证
- 平台数据查询
- 条件筛选
- 图表数据聚合
- 笔记和评论明细查询

### 4.4 分析结果落地策略

为了保证系统真正可执行，平台不建议在每次页面访问时从原始文本现场提取品牌、品类、功效和情感结果，而应采用“离线分析 + 结果入库 + 接口读取”的方式。

推荐的执行流程如下：

1. 第一阶段：将 Excel 原始数据导入 `notes`、`comment_snapshots`、`note_tags` 等基础表。
2. 第二阶段：运行离线分析脚本，生成 `note_analysis_results`、`comment_analysis_results` 和 `agg_entity_daily_stats`。
3. 第三阶段：前端页面通过 `FastAPI` 直接读取结果表和聚合表。

这样设计后：

- 首页和趋势图不依赖全量实时聚合
- 情感分析页不依赖每次实时分词和规则匹配
- 统计分析页和热度分析页的数据口径更稳定
- 接口性能和页面响应速度更容易控制

### 4.5 前端表现层

该层由 `Vue 3 + Tailwind CSS` 实现，负责：

- 登录页展示与登录校验交互
- 页面布局、导航和模块切换
- 图表、表格、榜单和详情卡片展示
- 页面级筛选与状态管理

## 5. 功能模块设计

整个系统建议收敛为“1 个登录页 + 5 个业务页面”。

### 5.1 登录页

功能定位：作为系统入口，完成账号密码校验并进入平台首页。

主要内容：

- 平台名称与副标题
- 账号输入框
- 密码输入框
- 登录按钮
- 登录错误提示
- 页脚说明信息

设计原则：

- 不做注册功能
- 不做找回密码功能
- 不做复杂角色管理
- 登录成功后直接进入首页

### 5.2 首页

功能定位：展示平台全局概览与关键指标。

主要内容：

- 核心指标卡片：有效笔记数、评论数、品牌数、品类数
- 笔记发布时间趋势图
- 热门品牌 Top5
- 热门品类 Top5
- 整体情感分布图
- 趋势摘要卡片

### 5.3 统计分析页

功能定位：展示基础统计结果和用户关注主题。

主要内容：

- 品类讨论数量统计
- 功效需求关键词统计
- 肤质与皮肤问题分布
- 标签热度排行
- 词云图与榜单表

### 5.4 热度分析页

功能定位：展示品牌、产品和笔记互动热度。

主要内容：

- 品牌热度 Top 榜
- 产品热度排行
- 不同笔记类型互动差异
- 不同时间段热度变化
- 热门笔记明细表

### 5.5 情感分析页

功能定位：展示品牌、品类、功效相关的情感倾向。

主要内容：

- 品牌情感分布图
- 品类情感分布图
- 功效与情感关联图
- 评论正负面样本展示
- 口碑增强分析结果

### 5.6 趋势洞察页

功能定位：展示 OCR 补充信息、综合趋势和证据样本。

主要内容：

- OCR 信息补充统计
- 热门趋势主题演化
- 关键词趋势线
- 典型笔记样本
- 典型评论样本
- 结论性摘要卡片

## 6. 登录认证设计

### 6.1 认证策略

考虑到毕设项目不需要复杂权限控制，推荐采用“环境变量 + 后端校验”的基础登录方案。

建议使用以下环境变量：

- `APP_ADMIN_USERNAME`
- `APP_ADMIN_PASSWORD_HASH`
- `APP_JWT_SECRET`
- `APP_ACCESS_TOKEN_EXPIRES_MINUTES`

其中：

- `APP_ADMIN_USERNAME` 用于系统登录账号
- `APP_ADMIN_PASSWORD_HASH` 保存密码哈希值，建议使用 `bcrypt`
- `APP_JWT_SECRET` 用于签发登录令牌

### 6.2 登录流程

```mermaid
sequenceDiagram
    participant U as 用户
    participant V as Vue登录页
    participant A as FastAPI接口
    participant E as 环境变量

    U->>V: 输入账号密码
    V->>A: POST /api/auth/login
    A->>E: 读取账号和密码摘要
    A->>A: 校验用户名与密码
    A-->>V: 返回 access_token
    V->>V: 保存登录态并跳转首页
```

### 6.3 登录实现建议

- 前端使用 `Pinia` 保存登录状态
- 路由守卫拦截未登录访问
- 登录成功后跳转到 `/dashboard`
- 接口返回 `access_token` 即可，不强制实现复杂刷新机制
- 退出登录采用“前端本地清理 token 并跳转 `/login`”的方式，不要求服务端维护黑名单或会话表

### 6.4 退出登录语义

由于当前方案采用“环境变量单账号 + 无服务端会话表”的轻量模型，因此本系统中的退出登录定义为：

- 清除浏览器本地保存的 `access_token`
- 清空前端用户状态
- 跳转回 `/login`

这意味着当前版本的“退出登录”本质上是客户端退出，而不是服务端强制失效令牌。对于毕设场景，这一实现已经足够，也更易于落地。

### 6.5 登录接口建议

- `POST /api/auth/login`
- `GET /api/auth/me`

## 7. 全局 UI 视觉设计

更细的 UI 设计令牌、组件规范和登录页视觉规则，可参考 [ui-tailwind-guidelines.md](/G:/开源项目/xhs_web/docs/ui-tailwind-guidelines.md)。

### 7.1 风格定位

整体风格建议定义为：

**“知性美妆数据台”**

关键词：

- 温润
- 专业
- 干净
- 有层次
- 带一点编辑感

界面不建议做成传统蓝灰后台，也不建议做成浮夸美妆商城风，而是采用“浅暖底色 + 精致强调色 + 清晰卡片层级”的方向。

### 7.2 视觉基调

- 主背景使用暖白和米杏色，避免冰冷纯白
- 强调色使用珊瑚红或赤陶色，呼应美妆主题
- 辅助色使用墨绿或灰青色，提升分析平台的专业感
- 标题和重点数字使用高对比深色
- 页面使用线性渐变、色块分层和阴影，不使用 `backdrop-filter`、`blur` 等性能较差样式

### 7.3 颜色体系

建议采用如下设计令牌：

| 语义 | 颜色值 | 用途 |
|---|---|---|
| `bg-base` | `#f6f2eb` | 全局背景 |
| `bg-soft` | `#fdfaf6` | 页面容器背景 |
| `surface` | `#fffdf9` | 卡片背景 |
| `surface-alt` | `#f4ede3` | 次级模块背景 |
| `primary` | `#d45c4a` | 主按钮、重点图标、选中态 |
| `primary-deep` | `#b94838` | 主按钮悬停态 |
| `secondary` | `#2f6b66` | 辅助色、图表对比色 |
| `accent` | `#c79a4b` | 高亮点缀色 |
| `text-main` | `#1f2937` | 主文本 |
| `text-sub` | `#5b6472` | 次文本 |
| `line` | `#e7ddd0` | 边框和分割线 |
| `success` | `#3f7d58` | 正向提示 |
| `warning` | `#d48b31` | 警示提示 |
| `danger` | `#c54b4b` | 错误提示 |

### 7.4 图表配色

图表建议使用统一的 6 色序列：

- `#d45c4a`
- `#2f6b66`
- `#c79a4b`
- `#7d8ca3`
- `#7a5c61`
- `#8f6f49`

这样能保证首页、热度页、情感页之间的图表视觉统一。

### 7.5 字体体系

建议使用“双字体组合”：

- 正文：`Noto Sans SC`, `PingFang SC`, `Microsoft YaHei`, `sans-serif`
- 标题：`Source Serif 4`, `Noto Serif SC`, `serif`

使用方式：

- 一级标题使用衬线标题字体，增强展示感
- 二级标题、表格、正文和说明使用无衬线字体，保证可读性

### 7.6 布局体系

- 侧边栏宽度：`260px`
- 顶部栏高度：`72px`
- 页面主容器最大宽度：`1440px`
- 卡片圆角：`24px`
- 二级模块圆角：`18px`
- 按钮圆角：`14px`
- 主要间距：`8 / 12 / 16 / 24 / 32`

### 7.7 阴影与层级

推荐阴影风格：

- 页面大卡片：`0 18px 40px rgba(31, 41, 55, 0.08)`
- 普通卡片：`0 10px 24px rgba(31, 41, 55, 0.06)`
- 悬停卡片：`0 20px 40px rgba(31, 41, 55, 0.10)`

不建议使用玻璃拟态、重阴影堆叠或模糊背景。

## 8. 登录页 UI 设计建议

登录页建议采用左右双栏布局：

- 左侧为品牌介绍区
- 右侧为登录表单区

### 8.1 左侧介绍区

内容建议：

- 平台中文标题
- 英文辅助标题
- 一段简短平台介绍
- 3 个能力标签，例如“热度分析”“情感洞察”“趋势发现”
- 1 张抽象风格插图或渐变图形背景

### 8.2 右侧表单区

内容建议：

- 欢迎标题
- 账号输入框
- 密码输入框
- 登录按钮
- 错误提示区域
- 底部小字说明

### 8.3 视觉要点

- 登录卡片不要做成纯白大方框
- 可使用暖白卡片 + 深色标题 + 珊瑚红按钮
- 背景可用线性渐变和几何块面增加层次
- 输入框聚焦态要统一使用主色描边

## 9. 路由设计

建议采用如下路由结构：

| 路由 | 页面 | 说明 |
|---|---|---|
| `/login` | 登录页 | 平台入口 |
| `/dashboard` | 首页 | 平台概览 |
| `/statistics` | 统计分析 | 品类、功效、肤质、标签统计 |
| `/heat` | 热度分析 | 品牌热度、互动量、时间热度 |
| `/sentiment` | 情感分析 | 品牌、品类、功效情感倾向 |
| `/trends` | 趋势洞察 | OCR、样本、趋势总结 |
| `/notes/:id` | 笔记详情 | 展示笔记及其评论样本 |

## 10. 组件设计

### 10.1 基础组件

- `BaseButton`
- `BaseInput`
- `BaseCard`
- `BaseTag`
- `BaseEmpty`
- `BaseTable`

### 10.2 布局组件

- `AppSidebar`
- `AppHeader`
- `PageContainer`
- `PageSection`
- `MetricStrip`

### 10.3 业务组件

- `LoginHeroPanel`
- `StatCard`
- `FilterToolbar`
- `BrandHeatChart`
- `SentimentDonutChart`
- `TrendLineChart`
- `RankingTable`
- `SampleNoteCard`
- `SampleCommentCard`

## 11. 前端目录结构建议

```text
src/
  api/
    modules/
      auth.ts
      dashboard.ts
      statistics.ts
      heat.ts
      sentiment.ts
      trends.ts
  assets/
  components/
    base/
    business/
    layout/
  layouts/
    AuthLayout.vue
    MainLayout.vue
  router/
  stores/
    auth.ts
    dashboard.ts
  styles/
    tokens.css
    global.css
  types/
  utils/
  views/
    auth/
      LoginView.vue
    dashboard/
    statistics/
    heat/
    sentiment/
    trends/
  App.vue
  main.ts
```

## 12. Tailwind CSS 落地建议

建议将全局设计令牌定义为 CSS 变量，再映射进 Tailwind。

示例：

```ts
// tailwind.config.ts
export default {
  theme: {
    extend: {
      colors: {
        base: "var(--bg-base)",
        surface: "var(--surface)",
        primary: "var(--primary)",
        secondary: "var(--secondary)",
        accent: "var(--accent)",
        line: "var(--line)",
        text: {
          main: "var(--text-main)",
          sub: "var(--text-sub)",
        },
      },
      borderRadius: {
        panel: "24px",
        card: "18px",
        btn: "14px",
      },
      boxShadow: {
        panel: "0 18px 40px rgba(31, 41, 55, 0.08)",
        card: "0 10px 24px rgba(31, 41, 55, 0.06)",
        hover: "0 20px 40px rgba(31, 41, 55, 0.10)",
      },
      fontFamily: {
        sans: ["Noto Sans SC", "PingFang SC", "Microsoft YaHei", "sans-serif"],
        display: ["Source Serif 4", "Noto Serif SC", "serif"],
      },
    },
  },
}
```

## 13. 接口设计建议

### 13.1 认证接口

- `POST /api/auth/login`
- `GET /api/auth/me`

### 13.2 首页接口

- `GET /api/dashboard/overview`
- `GET /api/dashboard/trend`
- `GET /api/dashboard/top-brands`
- `GET /api/dashboard/top-categories`
- `GET /api/dashboard/sentiment-summary`

### 13.3 统计分析接口

- `GET /api/statistics/categories`
- `GET /api/statistics/effects`
- `GET /api/statistics/skin-types`
- `GET /api/statistics/tags`

### 13.4 热度分析接口

- `GET /api/heat/brands`
- `GET /api/heat/products`
- `GET /api/heat/note-types`
- `GET /api/heat/timeline`

### 13.5 情感分析接口

- `GET /api/sentiment/brands`
- `GET /api/sentiment/categories`
- `GET /api/sentiment/effects`
- `GET /api/sentiment/samples`

### 13.6 趋势洞察接口

- `GET /api/trends/ocr-summary`
- `GET /api/trends/topic-timeline`
- `GET /api/trends/note-samples`
- `GET /api/trends/comment-samples`

### 13.7 笔记详情接口

- `GET /api/notes/{note_id}`
- `GET /api/notes/{note_id}/comments`
- `GET /api/notes/{note_id}/analysis`

说明：

- `GET /api/notes/{note_id}` 返回笔记基础信息、互动指标和作者信息
- `GET /api/notes/{note_id}/comments` 返回该笔记下的评论明细或最新评论列表
- `GET /api/notes/{note_id}/analysis` 返回该笔记对应的品牌、品类、功效、情感和 OCR 增强结果

### 13.8 页面数据来源约定

为避免接口实现时重复讨论数据口径，建议直接约定各页面的主要数据来源：

- 首页：`notes` + `v_note_comment_stats` + `agg_entity_daily_stats`
- 统计分析页：`note_analysis_results` + `note_tags`
- 热度分析页：`note_analysis_results` + `agg_entity_daily_stats` + `notes`
- 情感分析页：`note_analysis_results` + `comment_analysis_results`
- 趋势洞察页：`note_analysis_results` + `comment_analysis_results` + `notes`
- 笔记详情页：`notes` + `note_analysis_results` + `v_comments_latest`

## 14. 论文中可采用的技术路线表述

可直接写为：

> 本系统采用前后端分离架构实现。数据分析部分基于 Python 完成原始 Excel 数据清洗、标签拆分、OCR 信息补充、情感分析与统计汇总，并将结果存储于 SQLite 数据库中。后端采用 FastAPI 提供数据查询与基础登录认证接口，系统登录信息通过环境变量配置并由后端进行校验。前端采用 Vue 3、TypeScript 与 Tailwind CSS 构建可视化分析页面，结合 ECharts 完成统计图表展示。该方案在保证实现复杂度可控的基础上，提升了系统的模块化程度、交互能力和界面统一性。

## 15. 小结

优化后的系统方案在保留原始分析流程稳定性的基础上，新增了基础登录页，并将前端升级为 `Vue 3 + TypeScript + Tailwind CSS` 的统一设计体系。登录认证采用环境变量校验的轻量方案，避免了复杂权限系统带来的额外开发负担；整体 UI 则通过统一配色、布局、阴影、图表风格和组件规范来保证视觉质量。这一方案更适合当前毕设项目的开发节奏，也更利于论文撰写与答辩展示。
