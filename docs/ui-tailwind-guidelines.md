# 小红书美妆分析平台 UI 设计规范（Tailwind CSS）

## 1. 设计目标

本规范用于统一平台前端视觉风格，确保登录页、首页、统计分析页、热度分析页、情感分析页和趋势洞察页在以下方面保持一致：

- 配色统一
- 字体统一
- 间距统一
- 卡片层级统一
- 图表风格统一
- 交互反馈统一

整体风格不追求炫技，而强调“精致、清晰、适合数据展示”。

## 2. 风格关键词

- 知性
- 温润
- 现代
- 数据感
- 编辑感

界面应避免以下问题：

- 过度商务化的纯蓝灰后台
- 电商化过强的廉价促销风
- 颜色过杂导致的花哨感
- 使用 `backdrop-filter`、`blur` 等性能差样式

## 3. 视觉方向

建议采用“暖白底 + 赤陶主色 + 灰青辅助色”的方案。

### 3.1 页面氛围

- 背景使用米杏色或暖白色
- 模块采用奶白色卡片
- 局部使用线性渐变制造层次
- 标题和核心数值使用深墨色
- 强调交互和按钮使用赤陶色

### 3.2 页面表现建议

- 首页更强调仪表盘感和概览感
- 登录页更强调品牌气质和引导感
- 业务页更强调模块分区和阅读节奏

## 4. 设计令牌

建议在 `src/styles/tokens.css` 中定义：

```css
:root {
  --bg-base: #f6f2eb;
  --bg-soft: #fdfaf6;
  --surface: #fffdf9;
  --surface-alt: #f4ede3;
  --primary: #d45c4a;
  --primary-deep: #b94838;
  --secondary: #2f6b66;
  --accent: #c79a4b;
  --text-main: #1f2937;
  --text-sub: #5b6472;
  --line: #e7ddd0;
  --success: #3f7d58;
  --warning: #d48b31;
  --danger: #c54b4b;
}
```

## 5. 字体规范

### 5.1 字体组合

- 正文：`Noto Sans SC`, `PingFang SC`, `Microsoft YaHei`, `sans-serif`
- 标题：`Source Serif 4`, `Noto Serif SC`, `serif`

### 5.2 字号建议

| 场景 | 字号 | 字重 |
|---|---|---|
| 页面主标题 | `text-4xl` | `font-semibold` |
| 模块标题 | `text-2xl` | `font-semibold` |
| 卡片标题 | `text-lg` | `font-medium` |
| 核心数字 | `text-3xl` | `font-semibold` |
| 正文 | `text-sm` / `text-base` | `font-normal` |
| 辅助说明 | `text-xs` / `text-sm` | `font-normal` |

## 6. 布局规范

### 6.1 基础尺寸

- 侧边栏：`w-[260px]`
- 顶部栏：`h-[72px]`
- 内容区最大宽度：`max-w-[1440px]`
- 页面左右留白：桌面端 `px-8`，移动端 `px-4`

### 6.2 间距体系

统一使用以下间距节奏：

- `8px`
- `12px`
- `16px`
- `24px`
- `32px`
- `40px`

### 6.3 圆角体系

- 页面大卡片：`rounded-[24px]`
- 普通内容卡片：`rounded-[18px]`
- 按钮和输入框：`rounded-[14px]`
- 小标签：`rounded-full`

## 7. 卡片与模块规范

### 7.1 大卡片

适用于首页概览、登录表单、趋势摘要区。

建议样式：

- 背景：`bg-[var(--surface)]`
- 阴影：`shadow-panel`
- 边框：`border border-[var(--line)]`
- 内边距：`p-6` 或 `p-8`

### 7.2 普通卡片

适用于图表容器、榜单模块、样本卡片。

建议样式：

- 背景：`bg-[var(--surface)]`
- 圆角：`rounded-[18px]`
- 阴影：`shadow-card`
- 内边距：`p-5` 或 `p-6`

## 8. 按钮规范

### 8.1 主按钮

用于登录、主要筛选确认、导出等核心行为。

建议样式：

- 背景：`bg-primary`
- 文字：白色
- 悬停：`bg-primary-deep`
- 高度：`h-11`
- 圆角：`rounded-[14px]`

### 8.2 次按钮

用于切换、重置、返回等操作。

建议样式：

- 背景：`bg-[var(--surface-alt)]`
- 文字：`text-[var(--text-main)]`
- 边框：`border border-[var(--line)]`

## 9. 表单规范

适用于登录页和页面筛选栏。

输入框建议：

- 高度：`h-11`
- 背景：`bg-[#fffaf4]`
- 边框：`border border-[var(--line)]`
- 聚焦边框：`border-[var(--primary)]`
- 禁止使用模糊阴影高亮

错误提示建议：

- 文本：`text-[var(--danger)] text-sm`
- 位置：输入框下方

## 10. 图表容器规范

所有图表模块建议包含以下结构：

1. 标题区
2. 副标题或说明区
3. 图表主体区
4. 图例或补充说明区

建议高度：

- 常规图表：`h-[320px]`
- 首页趋势图：`h-[360px]`
- 排行类图表：`h-[300px]`

## 11. 表格规范

样本表、排行榜表、明细表建议采用以下规则：

- 表头浅底色，强调区分
- 行高不宜过低，建议 `h-12` 左右
- 支持 hover 高亮
- 不使用过多边框线，更多依赖留白和浅色分隔
- 关键信息列可使用主色或深色加粗

## 12. 登录页专项规范

### 12.1 结构建议

登录页采用双栏布局：

- 左栏：品牌展示区
- 右栏：登录表单区

### 12.2 左栏设计

建议包含：

- 平台标题
- 副标题
- 简短说明
- 3 个能力标签
- 渐变背景块或抽象插画

### 12.3 右栏设计

建议包含：

- “欢迎登录”标题
- 输入框区域
- 登录按钮
- 错误提示
- 页脚说明

### 12.4 登录页示例类名思路

```html
<div class="min-h-screen bg-base px-6 py-8">
  <div class="mx-auto grid max-w-[1280px] grid-cols-1 overflow-hidden rounded-[32px] border border-[var(--line)] bg-[var(--surface)] shadow-panel lg:grid-cols-[1.1fr_0.9fr]">
    <section class="relative bg-[linear-gradient(135deg,#f6e5da_0%,#f3efe7_45%,#e2ece8_100%)] p-10">
      ...
    </section>
    <section class="flex items-center justify-center p-10">
      ...
    </section>
  </div>
</div>
```

## 13. 动效规范

动效应尽量轻量，只使用以下类型：

- `opacity`
- `transform`
- `translateY`
- `scale`

建议场景：

- 卡片首次出现轻微上浮
- 按钮 hover 轻微位移
- 图表区块渐进显示

不建议：

- 大面积浮层模糊
- 长时间复杂动画
- 高频阴影变化

## 14. 响应式规范

### 14.1 桌面端

- 使用侧边栏 + 顶栏布局
- 两列或三列卡片网格

### 14.2 平板端

- 侧边栏可折叠
- 首页卡片改为两列布局

### 14.3 手机端

- 顶部导航替代侧边栏
- 图表模块改为单列
- 表格尽量切换为卡片式列表

## 15. Tailwind 配置建议

建议在 `tailwind.config.ts` 中扩展以下内容：

```ts
export default {
  theme: {
    extend: {
      colors: {
        base: "var(--bg-base)",
        soft: "var(--bg-soft)",
        surface: "var(--surface)",
        "surface-alt": "var(--surface-alt)",
        primary: "var(--primary)",
        "primary-deep": "var(--primary-deep)",
        secondary: "var(--secondary)",
        accent: "var(--accent)",
        line: "var(--line)",
      },
      boxShadow: {
        panel: "0 18px 40px rgba(31, 41, 55, 0.08)",
        card: "0 10px 24px rgba(31, 41, 55, 0.06)",
        hover: "0 20px 40px rgba(31, 41, 55, 0.10)",
      },
      borderRadius: {
        panel: "24px",
        card: "18px",
        btn: "14px",
      },
      fontFamily: {
        sans: ["Noto Sans SC", "PingFang SC", "Microsoft YaHei", "sans-serif"],
        display: ["Source Serif 4", "Noto Serif SC", "serif"],
      },
    },
  },
}
```

## 16. 小结

这套 UI 规范的核心目标，是让平台呈现出“轻美妆、重分析、够专业”的视觉观感。通过统一的颜色、字体、阴影、卡片、图表和登录页规范，后续即使逐页开发，也能保持整体界面一致性，并且能够直接映射到 Tailwind CSS 中实现。
