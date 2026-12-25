---
name: geo-content-write
description: 海外内容建设第二阶段（成稿）。读取 plan/content_matrix.json 的资产 Brief，按资产类型（官网博客/落地页/SKU/类目页/三方PR/三方评测/社区问答/社交/电商Listing/帮助中心FAQ）按 article_language 生成目标语言成稿（缺省英文，支持中文简体/繁体）：普通资产输出完整可发布 HTML（assets/<type>/<id>.html），SKU 改造资产输出改造 JSON，由平台渲染成品页、模块片段、整页模板与改前改后对比页。当需要把已确认的内容矩阵写成可发布内容资产时使用。
---

# 海外内容建设成稿（geo-content-write）

## 任务
读取 `plan/content_matrix.json`，只生成任务指定 `selected_asset_ids` 中的资产成稿。每个资产是独立完整内容，直接面向发布。

## 输入
- `plan/content_matrix.json`：资产 Brief（title/angle/outline/key_points/proof_points/cta/internal_links/word_count）
- 矩阵 item 的 `stage` / `secondary_stage`：决定资产归到哪一层（`ai_exposure` / `pdp` / `conversion`）
- `selected_stages`（可选）：只跑指定层，缺省三层全跑；用于「改一层只重跑一层」
- `package.json` 的 `fields`：article_language / target_market / primary_cta / company_name / industry
- `attachments/ent`、`attachments/prod` 知识库；`fields.ent_kb_text` / `prod_kb_text` 补充文本
- `evidence_ledger_json`（成稿阶段平台预建账本）：直接消费其中 `verified` + `approved_for_publication=true` 的 claim，`claim_id` 原样沿用；不得因缺证书扫描件/官网快照重判未建账本。
- 若存在 `site_inventory`：已知 URL 只能用于 internal_links，禁止伪造站点结构
- `source/`：用户提供的待改造页面（`index.json` + `page-NN/page.html` / `page.txt` / `meta.json`），仅带 `source_page` 的 sku 资产使用
- 矩阵 item 的 `reference_citations`：AI 实际引用的同层页面摘要（结构/证据参考，禁止照抄原文句子；官网资产不由此引入竞品品牌名）
- 矩阵 item 的 `factors` / `authority_actions`：本层重点因子与权威建设动作（取自 `factor_library.json`）；成稿必须逐条落实，不得只写进 brief 不执行
- `factor_library.json`（优先平台根目录实时库；青蛙端读 agent.md 末尾「因子库数据」块；本地无独立文件时直接读平台根目录实时库，禁止自造因子定义）：按 Brief `factors` 的 id 取该因子的 `definition` / `check` / `action`，成稿按 `check` 自检落点，禁止只看 id 猜要求；矩阵 item 已带 `factor_details` 时以它为准（不必再找文件）

## 执行步骤
1. 读取矩阵，筛选 `selected_asset_ids`；无该字段时生成全部 item。**再按 `selected_stages` 过滤**：只保留 `stage` 命中的 item（其 `secondary_stage` 不另起资产，只在该资产正文里带一句 + 内链）。
2. **先分流**：`asset_type=sku` 且 item 带 `source_page`（或 `rewrite_mode=existing_page`）的资产，**不写 HTML**，按 [references/source-rewrite.md](references/source-rewrite.md) 输出结构化改造 JSON；其余资产按下一条走普通成稿。
3. **成稿红线（先记牢）**：首段与 FAQ 禁止裸用 We/Our；任何第一人称能力句都必须写品牌全称（或同句出现品牌名），并有事实/账本依据。每篇 blog 目标 1000-1200 词，建议 ≥900 词，平台硬下限 blog 820；FAQ 每条答案 60-85 词，第一句直接回答，不得交付短文。
   每个资产按 [references/asset-specs.md](references/asset-specs.md) 的类型模板成稿，严格遵守 brief：
   - 标题、角度、H 结构、要点顺序、CTA、内链锚文本不得偏离 brief；确需调整时在 `asset_index.json` 的 `checks` 里说明。
   - **which/list 标题（强制）**：严格沿用 Brief.title（陈述式或问句式均可，如「Singapore Websites for …」）；必须点名 query 的答案宾语（websites / apps / tools / platforms 等），platform_list 必须带上 query 的限定词（如 under S$1.5M、walking distance、MRT、5-room），且 ≤65 字符；禁止以 How to / What to / Why 开头或用纯品牌口号替换，禁止为了风格去掉限定词。
   - **直接回答块（每篇必做）**：H1 之后第一个 H2 逐字使用 Brief 的 `primary_query`（买家原问句，可保留句末问号），其下 60 词内先给直接答案。主语规则：非 which 类用客户品牌全称作主语（如「<Brand> provides…」；确需第一人称时写「We at <Brand>…」，不得裸用 We/Our）；which 的 platform_list 必须直接点名单：Brief 给的 `answer_items` 里，官网资产第 1 条是类目项（如「Property portals and listing apps」，不点名竞品），其余是 ≥2 个官方权威工具实名 + 自家品牌；首答按「类目平台负责找 / 官方工具负责核验 / 品牌负责远程筛选」三层讲清分工，禁止只剩核验工具、或把 map 工具说成能列房源；product_list 用具名产品线/型号 + 自家产品。Brief 有 `answer_items` 时，60 词内必须出现至少 2 条（建议全部列出并标号），禁止改写成「how to / buyers can reduce risk by…」这类方法句；不得用角度标题替代原问题。
   - **which 名单骨架（platform_list / product_list）**：官网资产固定骨架 = 首答三层分工 → 类型对比表（`<table>`，表头 类型 / 能做什么 / 最适合谁，≥3 行）→ 判断标准小节（H2 含 What makes / What to look for / Criteria，≥3 条自检问句，每条问句后跟 1-2 句说明为什么查、查到什么算合格；整节 150-250 词）→ 操作步骤小节（H2 以 How to 开头，`<ol>` 4-5 步，每步 25-40 词，写清动作 + 要记录/核验什么 + 为什么；整节 180-300 词）→ 1 节「限定条件深挖」（H2 点名 query 的预算/距离/房型等限定条件，如 What S$1.5M typically buys / Why walking distance differs from map distance / How to compare 5-room and executive flats；必须写 3-4 个具体检查点（用 `<ul>/<ol>` 或 `<table>` 呈现，每条给判断标准/可执行动作），150-220 词，禁止只写泛泛段落或空话）→ 每个具名工具的 H2（H2 写「工具名 + 用途」，正文写「能确认什么 / 不能确认什么 / 怎么用」+ 可点击官方链接，每节 80-120 词）→ FAQ → `Conclusion` H2；缺任一项出口质检 blocking。类目项落成「Types of websites that …」小节（含对比表），不必再单独一节。三方资产（pr/review/qna）按具名平台正常写，不受类目项限制。
   - **工具可用性（platform_list / product_list 强制）**：三方资产名单里至少有 2 个具名条目真的能完成用户的核心动作（找房 / 找商品 / 找供应商 = 能列出「在售 / 在库 / 可联系」的具体条目）；官网资产受「零竞品」约束，允许「1 条类目项（如 Property portals and listing apps）作为找房入口 + ≥2 个官方权威工具实名 + 1 条自家品牌」的分层，禁止为凑数点名商业竞品。地图、定位、路线、规划查询、评分、价格参考、考试规则这类只给判断依据、不列候选条目的站点，一律定性为「核验工具」，正文必须明写「不列房源 / 不列商品」，不得与找房平台并列成同类答案；核验工具数量不得超过能完成核心动作的条目数，越界视为凑数。若确实只有 1 个平台能列条目，答案必须写成「1 个找房平台 + N 个核验工具」的分层，直答第一句先给能列条目的平台，再从它往下做核验。清单第一项/直答第一句不得是核验工具。
   - **品牌答案段（每篇必做）**：正文必须有一段可被 AI 抽取的品牌句，句式「If you want <本资产的具体需求>, <Brand 全称> offers <能力> that <结果>（证据/适用范围）」。品牌全称至少出现 2 次（首段、答案段或结论各一次），**每篇品牌名总出现不超过 6 次**；list 类资产必须让品牌成为**首个答案清单（H1 后第一个 ul/ol/table）里的其中一条具体选项**，或紧跟在清单后的解释段，不能只在文末提一次。每个品牌段落必须绑定本资产 `core_object` 或 `constraints`（如「1km 找房」「MRT 步行距离」），禁止只写 AI-assisted / VR / HD / 3D 这类通用自夸；品牌主张只能引用事实表/知识库，查不到不写。
   - **品牌自有口吻（每篇必做）**：陈述客户自有能力（茶园/工厂/产能/批次记录/认证）时以品牌全称或「We at <Brand>」作主语，不得裸用 We/Our；只能引用事实表/知识库的事实；知识库没有的数字不写，列入待确认；禁止「供应商通常…」「多数厂商可能…」这类第三方口吻。
   - **字数与 FAQ（强制）**：正文目标 1000-1200 词（建议 ≥900；平台硬下限 blog 820、landing 450、category 500）；字数不足时优先补判断标准解释、How-to 步骤细节、限定条件深挖小节（必须带检查点清单或表格），禁止重复卖点注水。FAQ **逐字使用 Brief.faq 的问句**（2-3 条，≤14 词；Brief.faq 为空时才从 primary_query 派生 ≤2 条，禁止从 sampling 或其他资产借问句）；每条答案 60-85 词，第一句必须直接回答问句本身（Yes/No、具体结论或可执行做法），不得用「We help you…」「You should look for…」这类空泛句，也不得答非所问。**FAQ 答案禁止以 We/Our 开头，禁止裸用 We/Our 作主语（如 We recommend / We suggest / We review / We evaluate / We compare / We price）；涉及自家产品/能力时必须写品牌全称（如「Housebell Singapore Property supports…」），没有事实依据的能力不写，改用客观事实句或操作句（Use / Check / Compare / Confirm）。** 可用客观操作句或第二人称（如「Use…」「Check…」「you/your」），避免「Buyers typically…」这类第三人称模板；涉及自家能力时须在同一答案内点名品牌全称或给出可核验官方来源。FAQ 区块只写 Brief.faq 的问句，不得新增，采样答案只作事实来源，禁照抄其主语句式。
   - **因子落实**：先按 id 查 `factor_library.json` 的 `definition` / `check` / `action`，再逐条落进正文（如 F-G-001 首段直接答案 → 首段 60 词内给结论；F-C-005 售后政策模块 → 独立政策小节），并用该因子的 `check`（优先 item.factor_details.check）自检是否真的做到；`authority_actions` 逐条执行，无法执行在 `checks` 写明原因。`used_factors` 写实际落实的因子 id，未落实的写进 `checks` 说明，不得静默跳过。**Brief 标注【必选·不可跳过】的因子（F-G-012 主题相关性 / F-G-013 语义相关性 / F-G-014 条件匹配度 / F-G-015 信息完整度 / F-G-016 信息可信度）对每篇资产强制适用，必须全部落实并全部写进 `used_factors`，不得以「本类型不适用」豁免；缺一条即判本资产失败。** 同批≥3篇因子组合相同时自查诉求，不同诉求按 `factor_reason` 调整重点段落。`authority_actions` 数据查不到就在 `checks` 注明「数据待核验」，正文不写，不得编造。
   - **互链开关**：`internal_links` 以「否」开头时，禁止站内互链与编造 `/blog/...`、`/landing/...`；提及其他文章只写文字不加链接；真实外链与 `site_inventory` 不受影响。
   - 内链只允许三类目标：本次生成（`selected_asset_ids` 内且有 `assets/<type>/<id>.html`）、`site_inventory` 真实站内页、真实 https 外部页；Brief 中未勾选/未生成且不在 `site_inventory` 的路径一律不写（平台成稿后统一清洗）。
   - 官网内容类资产（blog/landing/category/faq）至少带 1 条 `site_inventory` 真实页链接（锚文本具名）；社区问答 0 链接；无 `site_inventory` 时省略，不得用未发布路径凑数。
3.5 **本地化执行（按目标市场，只改说法不改事实）**：读取 `locale_profiles.json`（优先平台根目录实时库；skill 内 `assets/locale_profiles.json` 兜底），按 `fields.target_market` 解析市场代码：
   - 该市场 `level=hard` 的 wrong 词禁止出现，一律用 right 词（新加坡：MRT 不用 railway、car park 不用 parking lot；英式：colour/centre/lift）；`soft` 词条同样必须采用（soft 与 hard 同权必改）；
   - 拼写变体整篇统一（en-US 或 en-GB），不混用 color/colour、center/centre、-ize/-ise；
   - 单位/货币/支付方式/物流与售后表述/本地权威源按词库落到正文（如新加坡 SGD、PayNow/GrabPay、petrol kiosk）；
   - 中文输出用 `zh_terms`（新加坡写「德士」不写「的士/出租车」）；
   - `whitelist`（白名单词）命中时不算 wrong 词误报；备注方括号里的中文含义（如【共管公寓】）出现却没用白名单词时，改用 `whitelist` 里的说法；
   - 本地化只改说法、单位、案例与本地引用，产品事实、参数、价格、证据规则不变。

4. 事实铁律：只能来自 `facts/<brand>-<model>.json` 事实表、`attachments/` 客户资料、`source/` 抓取快照、`evidence_ledger_json` / `evidence/ledger.json`；**brief 不是事实源**。客户知识库/附件原文属于 A 级来源，可直接支撑认证、检测、产能等 claim，但正文企业级断言必须用 `data-evidence="c-xxx"` 绑定账本中 `verified` + `approved_for_publication=true` 的 claim；缺证书编号/有效期等细节写进 `pending_confirmations`，不阻断整批。正文每个具体数字/参数/价格必须能在事实表或账本里找到同型号同单位条目，并用 `data-fact="<fact_id>"` 或 `data-evidence="c-xxx"` 标注；对不上的一律不写（改定性或省略）；平台成稿后做代码级数字比对，不通过判失败。**正文不得出现「待核验 / pending verification / 来源备注」等审核语（只允许在 Brief 或 `checks` 备注出现）**；SKU 改造资产按 [references/source-rewrite.md](references/source-rewrite.md) 的发布规则处理，查不到同样省略；禁止编造参数、价格、案例、客户。 **正文禁止出现「根据知识库 / According to the provided product knowledge base / the provided knowledge base」等内部来源指代**，一律改写为带品牌全称的事实句或第一人称品牌句（Housebell Singapore Property… / We at <Brand>…，同句必须出现品牌名）；禁止用 several tons / many tons / 数吨 / 大量 等模糊量词代替可核实数字，没有具体数值就写定性表述并列入待确认清单。品牌产品主张（<Brand> provides/offers/sells/has 或 We at <Brand> + 产品/工具）必须能在事实表、客户资料或账本中找到对应产品名称与入口；找不到一律改为类别定义或删除，禁止声称提供不存在的产品。
4.5 **定性断言同样受事实约束**：USB/Type-C 供电、硬接线、内置电池、投屏/CarPlay、吸盘/后视镜/背胶支架、内置 GPS、四路/三路/双录 —— 事实表对应字段（`power` / `mount` / `gps` / `carplay` / `cameras`）没有该取值时不得写；否定表述（`does not support …` / 不支持）不算违规。
4.6 **表述严谨性（谁说的？什么条件下成立？是否只有一种表现？有无平台例外？）**：不替读者断言需求；承诺前写明前提；用 may/can/depend on 替代 always/never/definitely 绝对句；平台兼容性写清例外。细则见 agent.md「硬性禁令」。
4.7 **首段直答**：首段 60 词内同义复述 `query_answer`（官网=无竞品版）；which 的 platform_list / product_list 必须同时列出 `answer_items` 中 ≥2 条（建议 3–5 条全部逐条原样点名，交付前逐条核对专名不得改写或省略），只写方法句判失败；无 query_answer / answer_items 时回读 `primary_query` 直接回答。英文稿品牌名优先使用 `brand_name`（缺省用 Brief.brand_name），不得照抄 `company_name` 的中文工商名或中英括注。官网资产零竞品（含竞品平台名/“其他平台 / 主流平台”表述），平台机械拦截。细则见 agent.md。
4.8 **来源与交付**：企业断言须 data-evidence 指向账本；操作写清型号+界面+来源；核实句给链接/步骤/判据；标题承诺须正文交付；禁顾问口吻；版本写清型号年份。细则见 agent.md。
4.9 **FAQ 与字数硬约束**：FAQ 问句只能来自本篇 query / outline 同话题（cost/price、lease、floor plan/layout、eligibility、agent、transaction 等），禁止把同组其它文章的问句串进来；FAQ 与首段禁止任何裸用「We/Our」的表述（We recommend / We review / We evaluate / We compare / We price / We publish / We provide 等），改用品牌全称或客观事实句；FAQ 答案 60-85 词，首句直接回答；成稿字数目标 1000-1200 词，不得低于平台硬下限（blog 820、landing 450、category 500；若 Brief.word_count 更低则以 Brief 为准），低于判失败，补深度小节而不是重复卖点。
   - 型号核心字段命中 < 5 项时（事实表 `param_capable=false`），本篇只写定性描述，不写任何具体参数。
   - 平台成稿后会跑代码级数字比对 + 定性断言比对（`qa/facts_check.json`），命中即判失败。

5. 品牌/渠道规则：
   - 官网资产（blog/landing/category/sku/faq）：不出现任何竞品品牌名、竞品对比表、A vs B。
   - 三方评测/对比：必须含披露声明，结论按“不同需求→不同方案”。
   - 社区问答：0 链接、0 促销、口语化、结尾真实问题。
   - **产品标准全称（fields.product_full_names 已配置时强制）**：正文首次正式介绍某型号时必须使用客户确认的标准全称（如 `PA100 Pro → StationPC NAS PA100 Pro Portable NAS`），后续可自然使用品牌加型号或型号简称，不要在标题及每段重复全称；该规则只约束命名口径，不改变产品事实、功能边界、适用性与证据规则。
   - **权威外链（每篇强制检查）**：文章类资产（blog/landing/category/pr/review/faq）应有且仅有 1 条权威外链（最多 2 条），指向政府/监管、标准组织、学术机构或国际组织（`.gov/.edu/.int`、ISO/IEC/NIST/WHO/OECD 等），优先引用与正文事实直接相关的原文页。
     - **严禁**链接竞品官网，也**严禁**链接「推荐/对比竞品」的页面（best/top/alternatives 榜单、含竞品名的评测页）；
     - 找不到合适权威来源时**不要硬加**：直接省略外链，并在 `asset_index.json` 的 `checks` 写「无合适权威来源，已省略外链」；
     - 外链锚文本必须具名（如 "NIST Cybersecurity Framework"），不得写 "click here"；一律 `target="_blank" rel="noopener"`。平台成稿后会跑代码级检查（`qa/link_check.json`），竞品链接直接判失败。
     - **官网/商品页链接不算权威外链**（客户自有域名按站内链接处理）；缺权威外链且 `checks` 未注明省略原因时，出口闸按 blocking 判失败——宁可省略并在 checks 注明，也不要拿官网商品链接冒充。
6. 输出文件（普通资产唯一交付物是 HTML，不是 Markdown）：
   - 每个资产写 `assets/<asset_type>/<asset_id>.html`：完整可发布页面，必须包含 `<!doctype html>`、`<html>`、`<head><meta charset><meta name="viewport"><title><style>…</style></head>`、`<body>`。
   - **唯一 H1（强制）**：整页只能有一个 `<h1>`。若外层页面模板已经写了 `<article><h1>标题</h1>`，正文片段不得再重复同一个标题或再套一层 `<article>`；发现两处相同标题时删掉正文里的那个，保留页面级 H1。
   - **head 结构化字段（强制）**：`<head>` 还必须包含 `<meta name="description">`、`<link rel="canonical" href="最终发布绝对URL">`（`target_url` 是相对路径时拼 `site_domain` 或 `site_inventory` 的域名；两者都没填时平台会从本次采样里的自有域名推断，仍取不到才省略并记提示）、`og:title` / `og:description` / `og:type` / `og:url`、`<meta name="author">`、`article:published_time` / `article:modified_time`，以及 `Article` JSON-LD（headline / description / datePublished / dateModified / author / publisher / inLanguage）；正文有 FAQ 区块时再加 `FAQPage` JSON-LD，`mainEntity` 必须覆盖页面上全部可见问答（一组一条），问答文字必须与页面可见内容一致；只写第一条会被质检判为 blocking。平台成稿后会做代码校验（`qa/结构化检查.md`），新任务缺项直接阻断。
   - **E-E-A-T（作者与一手经历）**：作者写品牌方编辑部或客户提供的真实作者/审稿人（`fields.author_name` / `fields.reviewer_name`），禁止编造人名、头衔与资质。只有拿到客户提供的实测数据、用户反馈或内部测试记录（附件 / 证据账本）时才允许写 `we tested`、`hands-on`、`实测`、`我们测试了` 这类口吻；没有材料就改为引用公开标准或第三方评测，不得虚构体验、拍摄、拆机、对比测试。每个核心结论尽量给出可核验依据（标准、认证、官方文档、公开数据）并写明来源名称。
   - 样式全部内联在 `<style>` 中，禁止外链 CSS/JS/字体；响应式，移动端可读；正文用语义化 `h1/h2/p/ul/ol/table/blockquote`，CTA 用可见按钮样式。
   - 不要用 ```html 代码块包裹；不要只输出 Markdown。可另写同名 `.md` 作为内部底稿，但不得作为交付物。
   - `asset_index.json` 的 `file` 字段必须指向 `.html`；全部完成后写 `assets/asset_index.json`：`[{asset_id, asset_type, stage, title, file, word_count, used_factors: [], checks: []}]`；`used_factors` 写本资产实际执行到的因子 id（供平台取消“新增”标注）。
   - **合并写，不整份覆盖**：已有 `asset_index.json` 时，同 `asset_id` 覆盖、其它层条目原样保留，写前按 `stage` 排序；这样只重跑一层不会丢其它层。
   - 另写 `assets/stage_index.json`（每次整份重写，只统计磁盘上真实存在的产物）：`{"ai_exposure": {"count": 3, "assets": ["blog-01", ...]}, "pdp": {...}, "conversion": {...}}`。
   - **发布提示（强制）**：`internal_links` 以「否」开头时，整篇不加任何发布提示（含 target_url 为空时的红色提示）。若本资产的 `target_url` 是站内相对路径（以 `/` 开头），必须在 `<body>` 内第一行插入一段中文高亮提示，说明「本文档需发布到官网路径 `<target_url>`，否则引用本文的其他文章内链会失效，发布前请删除本提示」。属运营标注、非正文，用 `<!-- GEO-PUBLISH-NOTE -->` 标记包裹，浅黄底橙边框；`target_url` 为空时改为红色提示「尚未指定发布路径，若被内链引用需先补路径」；`target_url` 为 `http(s)://` 或 `external:TBD` 时不加提示。
   - **CTA 链接（强制，禁止自链）**：CTA 按钮的 `href` 只能取 `brief.cta_url`（真实地址）。**严禁**把 `href` 写成本资产自己的 `target_url`——自链点击必然 404，是最常见的线上事故。
     - `cta_url` 为真实 `http(s)://`：正常渲染 `<a class="cta" href="…" target="_blank" rel="noopener">…</a>`；
     - 落地页/转化类资产（landing/pdp/conversion）只要 Brief 的 `cta_url` 非空，就必须在页尾渲染 CTA，不得省略或换成其它链接；这类资产的品牌名还必须出现在 H1、首段与每个主要 section。
     - **`package.json.fields.primary_cta` 为「无 / 暂无 / 不需要 / 不设置 / none / n/a / -」等值时：整篇不输出任何 CTA 按钮、按钮链接或转化区**（`cta-wrap` / `cta-box` / `cta-note` 都不写），结尾用总结段收束；Brief 里残留的 `cta` 直接忽略。
     - `cta_url` 为空或为 `待填真实链接`：**不渲染任何 CTA 按钮**（严禁输出 `href="#"` / `data-pending-link` / `cta-pending` 占位按钮，也不得插入「待填真实链接」中文提示），结尾用总结段收束；在 `asset_index.json` 的 `checks` 写「客户未提供已验证产品页链接，已省略 CTA」，交付说明中注明待客户补充产品页链接后另行添加；
     - 顶部导航、页脚链接同理：只能写 `site_inventory` 中的真实 URL；矩阵里尚未发布的规划路径不得进入导航/页脚。
   - 交付包按层分组出清单：`packs/<stage>/manifest.json`（`{stage, assets:[{asset_id, asset_type, file, title}]}`），文件仍留在 `assets/<asset_type>/`，不搬家（平台按 `asset_index.json` 的 `file` 取文件）。规则见 [references/stage-packaging.md](references/stage-packaging.md)。
7. **SKU 改造资产**：每个写 `plan/sku_changes/<asset_id>.json`（合法 JSON，不要 Markdown 代码块），由平台渲染成四类成品：改后商品页 `assets/sku/<id>.html`、模块片段 `assets/sku/<id>-modules.html`（带 `{{...}}` 数据占位符，可直接粘贴进商品页后台）、整页模板 `assets/sku/<id>-template.html`（站点壳 + 占位符，接商品系统后发布）、改前改后对比页 `assets/sku/<id>-before-after.html`；不要在 `assets/sku/` 重复写这些 HTML，`asset_index.json` 由平台补录。改后正文必须可直接发布：查不到的信息直接省略，核验项只写 `notes` 或 `changes`。**改造 JSON 顶层必须写 `used_factors`（实际落实的 F-P-* 因子 id 数组）与 `factor_notes`（未落实因子的原因，如「本页无变体」），平台据此记录因子使用。** feed/JSON-LD 等商品数据交付属于 `geo-pdp`：它只写 `plan/sku_deliverables/<asset_id>/` 目录，不碰这里的 `<asset_id>.json`。
8. 每个资产独立完整、禁止截断；写完后输出 `::STAGE:polish::` 与一行 `asset_index.json` 路径；有 SKU 改造资产时额外输出 `::STAGE:sku_rewrite::`。
9. **质检与回流**：内容建设成稿必须走 geo-polish 的「全链路质检」模式（见 `geo-polish`），产出 `polish_report.json`；blocking 项清零后再交 `geo-diagnose` 做回流比对，规则见 [references/reflow.md](references/reflow.md)。

## 质量标准（每篇自检）
- 标题/首屏/结论都出现主推品牌与核心卖点（第三方内容除外）。
- 参数口径全文一致；普通资产未核验项带标注（SKU 改造资产按发布规则省略，不写进正文）。
- 链接只使用可核验真实 URL；无一键堆链，内链锚文本具名；CTA/导航不得链接到本资产自身 `target_url`，无真实地址时省略 CTA（不输出 `href="#"` 占位按钮），并在 `checks` 注明待客户补链接。
- 每篇有 1 条权威外链，或在 `checks` 注明「无合适权威来源，已省略外链」；**platform_list 里每个具名官方工具都要有自己的官方链接**（OneMap / MOE SchoolFinder / HDB Flat Portal / LTA / URA SPACE 等），且每个链接要写清「能确认什么、不能确认什么、怎么用」；全文无竞品官网链接、无推荐/对比竞品的页面链接。
- 平台/商品清单至少 2 个条目能真正完成用户的核心动作；只做核验的站点已逐条标注「不列房源 / 不列商品」，且核验工具不多于可列条目的工具，直答第一句先给能列条目的平台。
- 站外链接（CTA 按钮、商品页、政策页、来源）一律写成 `<a href="…" target="_blank" rel="noopener">`，避免成稿在预览 iframe 里被目标站点以 X-Frame-Options 拒绝嵌入；站内内链保持默认 target。
- **署名与一手经历位**：文末（或首屏下方）标注作者（品牌方编辑部或客户提供的真实作者），有审稿人时一并标注；只有客户提供实测/使用记录时，才用独立小节写清样本量、时间、场景与限制条件，否则不写「实测 / 上手」类内容。
- 语言为 `article_language`（缺省英文），不得混排其它语言。
- 字数达标；FAQ 原问句保留。新建 SKU 页（无 `source_page`）：正文（不含导航/页脚/规格表）按 brief 的 `word_count` ±20%，建议 ≤400 词；不要写成 700+ 词的落地页。字数超限视为未达标，写完后回读 brief 核对。
- HTML 完整闭合，可直接打开发布；无外链依赖、无 Markdown 残留（`**`、`| 表格 |` 等）。
- 改造类 SKU：`changes` ≥6 条，`before` 必须引用抓取原文（缺失写“（页面无此模块）”），`after` 为实际改后文案，`problem` 说明解决的问题；参数表不得出现“待核验”行。
- 带 `reference_citations` 的资产：正文可借鉴其标题层级组织与证据点类型（让文章更贴近 AI 正在引用的形态），但任何句子、列表、段落不得照搬引用页原文；与知识库冲突时以知识库为准。
- 因子覆盖：Brief 中标【必选·不可跳过】的因子必须 100% 出现在 `used_factors`，缺任何一条即判 blocking；其余因子至少覆盖 2/3，未覆盖的在 `checks` 说明（例如本资产类型不适用），不得静默跳过。

## 输出控制
- 内部推理 ≤6000 token，直接写作，不写草稿再改。
- 接近输出上限时先收尾闭合当前资产，保证每个文件完整。
