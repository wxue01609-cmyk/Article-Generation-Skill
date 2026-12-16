# content_matrix.json Schema

```json
{
  "version": "1.0",
  "generated_at": "2026-11-02 18:00:00",
  "summary": {
    "total_queries": 12,
    "mapped": 10,
    "gaps": 2,
    "by_intent": {"informational": 4, "commercial": 3, "transactional": 2, "support": 1},
    "by_asset_type": {"blog": 4, "sku": 2, "landing": 1, "faq": 1, "thirdparty_review": 2},
    "by_stage": {"ai_exposure": 6, "pdp": 4, "conversion": 2}
  },
  "items": [
    {
      "asset_id": "blog-01",
      "primary_query": "how to choose an outdoor led display",
      "query_text": "how to choose an outdoor led display",
      "intent": "informational",
      "intent_label": "信息型",
      "confidence": 0.92,
      "intent_signals": ["starts with 'how to'", "no purchase modifier"],
      "needs_review": false,
      "cluster": "outdoor-led-selection",
      "stage": "ai_exposure",
      "secondary_stage": "pdp",
      "funnel": "TOFU",
      "priority": "P1",
      "channel": "官网博客",
      "asset_type": "blog",
      "target_url": "/blog/how-to-choose-outdoor-led-display",
      "target_models": ["LED-P4"],
      "source_page": 1,
      "source_url": "https://example.com/products/led-p4",
      "rewrite_mode": "existing_page",
      "source_issues": ["参数不在 HTML 文字表中", "页面没有 FAQ 区块"],
      "title": "How to Choose an Outdoor LED Display: A Practical Buying Framework",
      "angle": "用亮度/像素间距/防护等级/维护方式四个维度建立判断框架",
      "outline": [
        {"h2": "Start with viewing distance and pixel pitch", "points": ["..."]},
        {"h2": "Match brightness to ambient light", "points": ["..."]}
      ],
      "faq": [
        {"question": "How do I compare pixel pitch for an outdoor LED display?"}
      ],
      "key_points": ["...", "..."],
      "proof_points": ["IP65 rating from product KB", "待核验：亮度实测数据"],
      "cta": "Download the specification checklist",
      "cta_url": "https://example.com/contact",
      "factors": ["F-G-001", "F-G-002", "F-A-003"],
      "authority_actions": ["引用 1 条独立评测结论并标来源", "补 1 段选购判断标准"],
      "internal_links": [{"anchor": "outdoor LED series", "target": "/products/outdoor"}],
      "reference_citations": [
        {"title": "Best outdoor LED displays 2026 (review roundup)", "url": "https://example.com/reviews/led", "domain": "example.com", "headings": ["h2 brightness", "h2 pixel pitch"], "excerpt": "…"}
      ],
      "word_count": 1100,
      "publish_order": 1,
      "dependencies": [],
      "risk_notes": []
    }
  ],
  "gaps": [
    {"query": "best led wall reddit", "reason": "no_asset_type", "suggestion": "启用社区问答或三方评测"}
  ],
  "clusters": [
    {"name": "outdoor-led-selection", "assets": ["blog-01", "blog-02", "faq-01"]}
  ]
}
```

## 字段约束
- `intent` 只能取：informational / commercial / transactional / navigational / support / community / news / local
- `question_type` / `core_object` / `constraints` / `answer_form` / `query_answer`：意图结构解析（步骤 2.1）必填；`core_object` 必须直接来自 `primary_query` 的宾语；`constraints` 只作筛选维度不得作主题；`query_answer` 是成稿首段直答与质检意图关的基准（官网资产=无竞品版）
- `which_subtype`：question_type=which 时必填，取 platform_list / product_list / taxonomy / criteria / comparison；其余 question_type 省略。判定与骨架见 [intent-map.md](intent-map.md)
- `answer_items`：which 的 platform_list/product_list 必填 3–5 条「答案项 — 识别信号」；官网=1 条类目项（Property portals and listing apps）+ ≥2 条官方实名 + 自有品牌，禁竞品；`query_answer` 复述 ≥3 项
- `answer_form` 与 `which_subtype` 对应：platform_list/product_list→list；taxonomy→definition；criteria→spec；comparison→compare；which 类标题不得以 How to / What to / Why 开头
- 竞品口径：官网资产（blog/landing/category/sku/faq）禁止任何竞品信息（品牌名/平台名/竞品对比/“其他平台”推荐）；目录型 query（which websites/apps/where can I…）的完整答案只落 `thirdparty_pr` / `thirdparty_review` / `qna`
- `stage` 只能取：ai_exposure / pdp / conversion（转化路径三层：AI曝光 / 对比决策 / 转化层）；`secondary_stage` 同三值之一或省略（null 时省略），不得等于 `stage`
- `funnel` 只能取：TOFU / MOFU / BOFU / Retention
- `priority` 只能取：P0 / P1 / P2
- `cta_url`：CTA 按钮的真实落地地址。**不得等于本资产的 `target_url`**（自链必 404），也不得指向矩阵内尚未发布的规划路径；无真实地址时写 `待填真实链接`
- `asset_type` 只能取启用的类型：blog / landing / sku / category / thirdparty_pr / thirdparty_review / qna / social / ecommerce / faq
- `asset_id` 正则：`^(blog|landing|sku|category|pr|review|qna|social|ecom|faq)-\d{2}$`
- `outline` 至少 3 项（sku/faq 可 2 项）；每项必须有 `h2` 与 `points`（≥1）
- `word_count`：blog 700-1500；landing 300-700；sku 150-400；category 600-1000；faq 300-600；qna 150-350；pr 400-700；social ≤150；ecommerce 200-500
- `faq`：blog/landing/category 必填，2-3 条 `{"question":"..."}`（≤14 词、带问号），必须围绕本篇 `primary_query`/constraints，禁止复制其他资产 query 或放公司收费问句；成稿逐字沿用。
- 官网 `platform_list` 的 `outline` 骨架：直答 → Types 对比表 → What makes 判断标准 → How to 步骤 → 1 节限定条件深挖（预算/距离/房型）→ 每个具名工具一节 → FAQ → Conclusion。
- `confidence` 0-1；`<0.70` 时 `needs_review` 必须为 true
- `secondary_queries`：禁止输出。一条 query 只对应一个资产，平台不再把多条 query 合并进同一篇；`cluster` 仅作主题标签，不限制同组资产数量
- `summary` 必须与 items/gaps 实际统计一致
- `summary.by_stage` 必须与 items 的 `stage` 统计一致；`secondary_stage` 不进 by_stage
- `factors`：因子 id 数组（2-4 个），取自 `factor_library.json`；全局因子 + 本层因子各至少 1 个；只影响 Brief 的重点与排序，不改判事实；若引用了库中不存在的因子名，必须同步把该名称写进 `plan/factor_updates.json`（`action=add`，`name` 用该名称，`category`/`stage` 按资产层级填），平台会自动建条目并标“新增”，并把矩阵里的引用改写为正式 id
  - `authority_actions`：字符串数组，按所选因子的 `action` 写权威建设动作（如“引用独立评测结论并标来源”“补对比表”），供成稿执行
  - `plan/factor_updates.json`：可选回流文件；发现新因子或需调整既有因子时写入 `{"factors":[{"action":"add|update","name":"…","category":"global|stage","stage":"…","weight":0.05,"definition":"…","check":"…","action":"…","reason":"…"}]}`；平台收尾自动入库并标“新增”，被引用后自动取消标注
- `reference_citations`：可选数组，只在 `research/citations.json` 有同层 `status=ok` 条目时写入；每项含 `title`/`url`/`domain`/`headings`/`excerpt`（≤200 字）；只作结构与证据参考，正文禁止照抄

## stage 与资产类型的对应（软约束，供渠道落位参考）
- `ai_exposure`：blog / thirdparty_review / thirdparty_pr / qna / social
- `pdp`：sku（改/新建）/ landing / category
- `conversion`：faq / sku（政策与信赖模块）/ ecommerce / landing
- 允许跨层落位（如 `ai_exposure` 的 `how to choose` 也可以落 FAQ），但 `stage` 仍是"主发力层"，不随渠道改

## 待改造页面字段（可选，仅 sku）
- `target_models`：字符串数组，本条资产实际讲的型号；query 点名的型号必须写进来，`sku` 资产只能写 1 个；纯品类内容可为空数组。
  - `sku` / `pdp` 资产，以及 query 含参数信号（英寸/channel/USB/GPS/价格）的 landing / category：**不得为空**。
  - 型号核心字段（screen_size / power / cameras / mount / gps / price / availability）命中 < 5 项时，该型号只能做定性资产，不得规划参数类内容。
- `source_page`：整数，对应 `source/index.json` 的 `page`；只能取 `status` 为 `ok` / `manual` 的页面，抓取失败的页面禁止分配
- `source_url`：该页面的 `final_url`（重定向后的真实地址）；手动粘贴的 `manual` 页面没有 URL 时留空
- `rewrite_mode`：固定 `existing_page`；仅在挂载了 `source_page` 时出现
- `source_issues`：`meta.json` 中 `issues` 的摘要数组；用于在 Brief 里列出「修正页面对 AI 不可读的问题」
- 硬约束：
  - 挂了 `source_page` 的 item，`asset_type` 必须是 `sku`
  - `target_url` 必须等于 `source_url`（保留原路径，不另造新 URL）；`manual` 页面沿用原 `target_url`
  - 多条 query 可复用同一 `source_page`；不同型号不得共用
  - 没有匹配页面时按新建 SKU 页规划，禁止虚构 `source_page`
  - 页面里的价格/评分/库存抓不到时不写进 Brief 的 `proof_points`，正文阶段写「Confirm current price at checkout」
