---
name: geo-content-plan
description: 海外内容建设第一阶段（策略规划）。读取 query 词包与知识库，按搜索意图逐条分类，判断每个关键词应发布在哪个渠道、生产哪类内容资产（官网博客/落地页/SKU/类目页/三方媒体/社区/FAQ/电商），输出可确认的内容矩阵 JSON 与逐项 Brief。当需要回答“这个关键词该发在哪、写什么内容”时使用。
---

# 海外内容建设规划（geo-content-plan）

## 任务
输入 query 列表 + 企业/产品知识库，输出每个 query 的意图判定、渠道落位、资产类型、优先级与内容 Brief。**只做方案，不写正文**。

## 输入
- `package.json` 的 `fields`：`topics` / `keyword_pack` / `company_name` / `business_type` / `industry` / `article_language` / `target_market` / `asset_types` / `asset_budget` / `article_count` / `content_goal` / `site_inventory` / `primary_cta` / `cta_url` / `known_competitors`
- `plan/path_plan.json`（geo-path-plan 的转化路径编排，存在时直接采用；缺失且无采样时按 [references/stage-map.md](references/stage-map.md) 就地打标）
- `fields.source_urls`：用户提供的待改造页面 URL（换行或逗号分隔，最多 5 个）；`fields.source_text`：抓取失败时手动粘贴的页面正文
- `source/index.json`：抓取页面索引（`page` 序号、`status`、`final_url`、`title`、`issues`、`product`）；每个页面目录含 `page.txt`（可读正文 + 诊断）与 `meta.json`（参数表 / JSON-LD / 问题清单）
- `attachments/ent/` 企业知识库、`attachments/prod/` 产品知识库；`fields.ent_kb_text` / `prod_kb_text` 为补充文本
- `research/sampling.json` + `research/citations.json`：分层采样基线（平台已跑）与「AI 实际引用的第三方页面摘要」（标题层级 + 正文节选；可为空）
   - 运行环境若提供 `geo_sample` 工具（青蛙平台通道），可直接调用它拿 `query_stage`；本地通道由平台预先生成 `research/sampling.json`，直接读取，不要自行发起采样请求

## 输出（唯一交付物）
`plan/content_matrix.json`，严格遵循 [references/matrix-schema.md](references/matrix-schema.md)。
终端最多输出 10 行摘要，禁止把整份 JSON 打印到对话里。

## 执行步骤
0.2 **消费者画像与购物问题（Digital Twin，先读平台产物）**：读取 `research/persona.json`（画像分段）、`research/questions.json`（买家在 AI 里会问的问题，`weight=must` 即 P0 必答）、`research/coverage.json`（当前页面逐条能否回答，`state=gap/partial` 即缺口）。产物存在时：
   - 画像决定内容角度与 FAQ 问题来源：每条 query 挂到对应画像分段（角色 / 场景 / 购买阶段 / 顾虑），Brief 的 `angle`、`key_points`、`faq` 响应画像关注的决策标准；
   - P0 必答问题必须进入资产 Brief 的 FAQ 或 `key_points`（普通资产至少 3 条以买家原问句写 FAQ）；cover target 的缺口作为该资产补写清单；
   - **优先级说明**：画像只影响「内容角度、FAQ 问题、重点顺序」，不改变事实、证据与分层；词包 / 采样 / 知识库有真实来源时一律以真实内容为准，画像不替代、不改写任何真实数据；
   - 无 `research/` 产物时，读任务输入里的 `agent_params.persona_json`（青蛙通道由平台内联同一份产物，含 persona/questions/coverage summary）；两者都没有才跳过本节，回到按词包直接规划。
1. **清洗 query**：`keyword_pack` 每行一条；`topics` 提供主题归属；只去掉归一化后完全相同的重复行（忽略大小写、首尾标点与多余空格），不做单复数/近义合并；问句保留原始问法，每条 query 独立成一个资产。
2. **意图分类**：逐条按 [references/intent-map.md](references/intent-map.md) 判定，必须写 `intent_signals`（词面证据）与 `confidence`。
2.1 **意图结构解析（每条 query 必做，写入 item）**：拆解 `primary_query`，输出 `question_type`（which/what/how/why/where/compare/price/buy）、`core_object`（用户真正要的答案对象，取自 query 宾语）、`constraints`（修饰条件数组：预算/距离/房型/学区等，只作筛选维度）、`answer_form`（list/tutorial/compare/definition/spec/buy，outline 按形态组织）、`query_answer`（一句话英文直答模板，覆盖 core_object 与 constraints）。
   - **which 子类型（question_type=which 必填 `which_subtype`，其余类型省略）**：`platform_list`（要网站/APP/平台/市场名单）、`product_list`（要产品/型号/供应商/服务商名单）、`taxonomy`（要类型/类别，如 which types of…）、`criteria`（要文件/检查项/功能/资质，如 which documents/features…）、`comparison`（在若干对象中选一个，如 which is better/cheaper…）。子类型决定答案载体与 outline 骨架：platform_list/product_list → 可枚举名单（官网零竞品时用「能力类型 + 官方源 + 自家示例」）；taxonomy → 分类树；criteria → 检查清单；comparison → 对比维度 + 判定规则（对比对象是竞品时只落三方）。不得把 taxonomy/criteria 写成平台名单，也不得把 platform_list/product_list 写成一整套 how-to。
   - **可枚举答案 `answer_items`（platform_list / product_list 必填，3–5 条）**：每条写成「答案项 — 识别信号或依据」；答案项必须是用户能直接照着用的类型/品类/自有产品线，不能是「explain their process 的平台」这类空泛概括；官网资产不得出现竞品品牌名；`answer_items` 里必须有一条是自家品牌项（格式：`<Brand 全称> — 做什么；适合谁；凭什么（证据）`），其余为能力类型/品类——这是 AI 抽取「推荐谁」的锚点，不允许省略；`query_answer` 必须复述这组答案（≥3 项）并点名一次品牌全称，不得只写方法句。示例见 [references/intent-map.md](references/intent-map.md)。
   - **outline 绑定**：platform_list/product_list 的 outline 必须为每个 `answer_items` 各留一节（H2 含该答案项），每节 points 至少覆盖「能确认什么 / 不能确认什么 / 在哪里看到」；方法论只能占 1 节，不能替代答案节。
   - 硬规则：`angle` 与 `title` 必须直接回答 `core_object`，核心宾语必须出现在标题或首段；which 类标题不得改成 How to / What to / Why 开头；把 `constraints` 当主题、丢 `core_object` 的 item 无效，必须重写。字段规则与示例见 [references/intent-map.md](references/intent-map.md)。

2.2 **FAQ 问句来源与问法（硬性）**：FAQ 问题只能逐字取自 ①本资产对应 query（`primary_query`）里的疑问句 ②`persona_json.questions` 的 `question`（P0 优先，`from_query` 指回原 query）③采样 `answers.jsonl` 的原始 query。三者都没有时，用买家口语问法（Which… / Can I… / How do I…），禁止自造采购审查式问句（如「What documents should a supplier provide during onboarding?」）；以供应商/买家为主语的流程问句（How do suppliers… / What should a supplier…）改写成买家视角，query 本身是第三方问法时保留原问句。每条问题 ≤14 词、带问号；`outline` 的 FAQ 小节、`faq` 字段与成稿必须用同一批问句，不得改写。`answer_form` 按问法判定：which/who/where 或要名单 → list；how → tutorial；what is/meaning → definition；vs/compare/alternative → compare；price/cost → buy；specs/参数 → spec；「which suppliers can…」要的是名单，判 list。
> 青蛙打包说明：技能单字段上限 65535 字节；frog 包内本段压缩为短指针（详细判定放系统提示词 agent.md「四、方案阶段 2.1」），本地/GitHub 保留全量。

2.2 **竞品口径与零竞品答案（客户硬性要求，官网零竞品）**：官网资产（blog/landing/category/sku/faq）任何情况禁止竞品品牌名、竞品平台名、竞品对比，以及“其他平台 / 主流平台 / 大多数网站 / other platforms / most platforms”这类泛化他者表述。目录型 query（which websites/apps/platforms/suppliers/products…）的完整点名答案只落 `thirdparty_pr` / `thirdparty_review` / `qna`（允许点名平台）；官网承接页不得写成纯 how-to 或只讲自家：必须用 `answer_items` 给出 ≥3 类可枚举答案（能力类型 / 品类 + 识别信号 + 官方权威源），其中必须有一条自家品牌项（全称 + 凭什么 + 适合谁），其余为能力类型；枚举不出 3 类就只落三方或进 `gaps`，禁止在官网硬凑。
3. **节点归属（stage）**：逐条把 query 归到三层（`ai_exposure` AI曝光 / `pdp` 转化层 / `conversion` 对比决策）。存在 `plan/path_plan.json` 时直接用其 `stage` / `secondary_stage`；缺失时按 [references/stage-map.md](references/stage-map.md) 就地打标（1 主节点 + 1 次节点，次节点可 null）。stage 只决定「在哪层发力」，不替代渠道落位。
4. **逐条落位（不聚合）**：一条 query 只对应一个资产（`primary_query` 唯一），禁止把多条 query 合并进同一资产，也不再使用 `secondary_queries` 承接其他 query。**每个 item 仍写 `cluster`**，但它只是主题标签（建议「主实体-主题」），用于分组展示，不限制同 cluster 的资产数量。
   - 不同 query 即使同主题，也必须各自成篇；不得因 query 变体（同义改写、长尾堆叠）共用一篇，也不得把一条 query 塞进另一篇的正文小节。
   - 平台成稿后只做近重复（5-gram 相似度）检查，见 `qa/重复度检查.md`；判定为同构内容即阻断，需按各自 query 重写角度，而不是合并。
5. **渠道落位**：按 [references/channel-map.md](references/channel-map.md) 的决策树选择 `channel` / `asset_type`；只允许使用 `fields.asset_types` 里启用的类型；无法落位的进 `gaps`。
5.5 **因子库（决定 Brief 的重点与排序）**：读取 `factor_library.json`（优先平台根目录实时库；skill 内 `assets/factor_library.json` 为 v1 草案兜底）。
   - 每个资产按 `stage` 选 2-4 个重点因子：全局因子（`category=global`）+ 本层因子（`category=stage` 且 `stage` 匹配），写入 item 的 `factors`（因子 id 数组）。
   - 按所选因子的 `action` 写 `authority_actions`（权威建设动作，字符串数组），并让 `key_points` 能逐条对应到所选因子。
   - **同层差异化（必做）**：同一 `stage` 内先把 query 按诉求分组（导览盘点 / 预算筛选 / 规则步骤 / 规格差异 / 验证核验 / 对比决策），不同诉求必须用不同因子组合；同一 cluster 或确实同诉求的批量资产允许复用组合，但要在 item 里写 `factor_reason`（为什么复用）。禁止为凑差异硬拆同构资产，也禁止不同诉求套同一组合。
   - **因子对着瓶颈**：每个 item 的 `factors` 要能答出「这条 query 的瓶颈对应哪条因子」，说不清瓶颈就只挂真正需要的因子。
   - **authority_actions 必须具体（只写套话等于没写）**：写成针对本条 topic 的可核验动作，如「引用 MOE 1km 报名规则原文并标注日期」「给出 S$1.5m 预算带可选项目数与价格区间口径」「做 5-room vs executive flat 的面积/溢价规格表」；禁止只写「首段直答 / 拆 H2 / 列表承载 / 只写可核验事实 / 单一主 CTA」这类放哪都能用的套话。
   - 因子只决定“重点写什么、按什么顺序写”，不改写事实与证据规则；自定义因子权重只影响排序，不改变判定逻辑。
   - **动作数据可核验**：authority_actions 所需数据（数字/规则/来源）必须来自采样、知识库、抓取或证据账本；查不到就写「待核验」或省略该动作，禁止编造来源与数字。
   - 若运行中发现新规律或需调整既有因子（权重/检查口径/适用资产），追加写 `plan/factor_updates.json`；平台在任务收尾时自动合并入库并标“新增”，方案或成稿引用后自动取消标注。没有新规律不要生成该文件。
- 若 `item.factors` 引用了库中不存在的因子名，必须把该名称也写进 `plan/factor_updates.json`（`action=add`，`name` 用该名称，`category`/`stage` 按资产层级填），平台会自动建条目并标“新增”；`item.factors` 只允许写库中已存在的 id 或本次 `factor_updates` 里的 name。

5.6 **本地化词库（按目标市场落地，只改说法不改事实）**：读取 `locale_profiles.json`（优先平台根目录实时库；skill 内 `assets/locale_profiles.json` 为同版本兜底）。按 `fields.target_market` 解析市场代码（美国/US、新加坡/SG、英国/UK、澳大利亚/AU、加拿大/CA，映射见 `market_aliases`）；解析不到就跳过本节。命中市场时：
   - 该市场 `terms` 里 `level=hard` 的 wrong 词禁止出现在 Brief 与后续正文，一律用 right 词（如新加坡用 MRT 不用 railway、car park 不用 parking lot；英式拼写 colour/centre）；`soft` 词条同样必须采用 right 词（soft 与 hard 同权必改）；
   - 拼写变体：整篇统一用该市场 `spelling`（en-US 或 en-GB），不许混用 color/colour、center/centre、-ize/-ise；
   - 本地习惯落到 Brief：`units` 单位、`currency` 货币、`payment` 支付方式、`logistics` 物流与售后表述、`regulatory` 监管机构、`authority_sources` 权威引用源、`calendar` 本地节点；
   - 输出语言为中文时用 `zh_terms`（新加坡中文写「德士」不写「的士/出租车」）；
   - `whitelist`（白名单词）是该市场允许出现的固定搭配或专有说法（如 `executive condominium`）：白名单短语命中时不按 wrong 词报错；备注方括号里的中文含义（如【共管公寓】）出现在成稿里、但白名单词没出现时，必须改用 `whitelist` 里的词；
   - 本地化只改说法、单位、案例与本地引用源；产品事实、参数、价格与证据规则一律保持不变。

5.7 **企业类型资产倾斜（fields.business_type 命中时生效）**：读取 `business_profiles.json`。优先使用任务提示词中已内联/展开的档案数据（平台会在命中时直接展开本任务的渠道优先级与角度提示）；否则读取 skill 内 `assets/business_profiles.json`；两者都读不到时跳过本节。按 `aliases` 把 `fields.business_type` 映射到 profile key（B2B 制造商→b2b_manufacturer、B2C 品牌→b2c_brand、DTC 独立站→dtc_ecommerce、SaaS 软件→saas、服务型企业→service_provider）；未填、填「不确定（按通用）」或映射不到时**跳过本节**，完全走第 5 步既有决策树。命中档案时必须遵守：
   - **渠道落位校准**：第 5 步决策树给出多个合法候选、或同一条 query 可落多个 `asset_type` 时，按档案 `channel_priority` 的顺序优先（如 B2B 制造商：category > sku > landing（行业方案）> blog（案例/技术）；服务型企业：landing（地区页）> blog（案例/评价）> faq > category）；仍只允许 `fields.asset_types` 中启用的类型，硬约束不变（官网禁竞品、对比只落三方等）。
   - **资产配比**：`asset_budget` 有限、按 P0→P2 截断时，同优先级下按 `channel_priority` 保前类资产；`focus_assets` 是档案预期的核心资产形态，如 B2B 的「产品分类/产品详情/行业方案/案例」、SaaS 的「功能页/行业解决方案/能力对比页（自家功能对比，不点名竞品）/教程」。
   - **Brief 角度与权威动作**：按档案 `angle_hints` 落到 item 的 `angle` 与 `authority_actions`（如 B2B 偏规格/认证/OEM/案例证据，SaaS 偏功能价值/行业方案/对比边界/上手教程，服务型偏本地可达/案例评价/资质流程）；动作所需数据仍只能来自采样/知识库/抓取/证据账本，查不到写「待核验」或省略。
   - **内链组织**：按档案 `link_pattern` 组织站内互链（如 B2B：类目页→产品详情→行业方案→案例；服务型：地区页→服务页→案例/评价），内链目标仍必须在矩阵里有对应 `target_url`，禁止死链。
   - 企业类型只影响「形态/配比/角度/内链」，不改变意图判定、分层（stage）、证据与事实规则；与第 0 步采样基线、第 5.5 因子库并行生效，互不覆盖。

5.8 **写作档位与内容目标（fields.article_length / fields.content_goal）**：
   - `article_length`：`标准` → 按 [references/asset-specs.md](references/asset-specs.md) 的默认字数区间；`长文` → 在该类型上限基础上上浮 50%，并在每个 item 的 `word_count` 写入具体目标字数。
   - `content_goal`（多选）：按目标调整资产配比与排序——`AI 引用/被推荐` 优先 blog/category/faq/三方评测；`自然搜索流量` 优先 category/landing/blog；`线索/询盘转化` 优先 landing/sku/faq；`第三方渠道铺量` 优先 thirdparty_pr/thirdparty_review/qna。多目标冲突时按上述顺序加权。
   - 设置 `content_goal` 时，必须在 `summary.content_goal_applied` 写实际生效的目标短语（未设置留空），供 `check_matrix.py` 追溯是否真的落到方案；只写进字段、`summary` 不体现的，按 warning 处理。
   - 两者只影响配比、排序与字数目标，不改变意图判定、stage 分层、事实与证据规则。

6. **匹配待改造页面**：读取 `source/index.json`。当某条 query 被判为 `asset_type=sku`、且可用页面与 query 指向同一型号/品类时，按下面规则挂载改造信息：
   - item 增加 `source_page`（可用页面的 `page` 序号）、`source_url`（页面 `final_url`）、`rewrite_mode: "existing_page"`；
   - `target_url` 直接用页面 `final_url`，保留原路径，不要另造新 URL；
   - `angle` 写成「改造现有商品页」，`outline` 中加入「修正页面对 AI 不可读的问题」；
   - 把 `meta.json` 的 `issues` 摘要写入 `source_issues`（数组）；
- 多条 query 可复用同一 `source_page`；有多个商品页时按型号/品类匹配，不得张冠李戴；挂在 `pdp` 层优先；
   - 无匹配页面（或未给 URL）时按**新建 SKU 页**规划，禁止虚构 `source_page`。
6.9 **目标 URL（必填）**：每个官网类资产（blog / landing / category / faq / sku）都必须给 `target_url`：
   - sku 有匹配的 `source/index.json` 页面时用该页 `final_url`（完整 https），不得另造；
   - 其余站内资产写以 `/` 开头的相对路径（全小写、连字符分词，如 `/blog/how-to-choose-dash-cam`、`/faq/return-policy`），同一路径不得挂两个资产；
   - 任何出现在其他资产 `internal_links` 里的目标，都必须能在本矩阵找到对应的 `target_url`（否则就是死链）；
   - 三方资产写 `external:TBD`，不编造站内路径。

6.95 **CTA 与导航链接（强制，禁止自链）**：每个 item 额外给 `cta_url`（CTA 按钮要跳转的真实地址）：
   - 优先级：`fields.cta_url`（客户在表单填写的 CTA 链接）→ `site_inventory` 里的真实页面 URL → `source_urls` 中抓取成功的真实页面 URL → 知识库/客户明确提供的 URL；
   - **禁止** `cta_url` 等于本资产自己的 `target_url`（自链点击必然 404），也禁止指向矩阵里尚未发布的规划路径；
   - 找不到真实地址时写 `待填真实链接`，并在 `risk_notes` 注明「CTA 需客户补真实落地页」；
   - 顶部导航与页脚链接同理：只能使用 `site_inventory` 中的真实 URL；矩阵内未发布的规划路径不得进入导航/页脚，最多作为正文内链锚文本；
   - `cta` 只写按钮文案（沿用 `primary_cta`，缺省 `Check it out`），URL 一律放 `cta_url`。
   - **`primary_cta` 为「无 / 暂无 / 不需要 / 不设置 / none / n/a / -」等值时：`cta` 与 `cta_url` 一律留空字符串**，Brief 里不得出现按钮文案、购买引导语或任何转化区结构；平台会在成稿阶段再按代码删除残留 CTA。

7. **优先级**：按购买意图强度、品牌/型号相关度、流量价值给 `P0/P1/P2`（`conversion` 层购买信号强，通常不低于 P1）。
8. **型号绑定（硬规则）**：每个 item 必须写 `target_models`（数组）；query 里点名的型号必须出现在其中，`sku` 资产只能有 1 个型号；型号在 `facts/<brand>-<model>.json` 事实表里缺失的字段，不得写进 Brief 的具体数字，只能定性表述并记进 `risk_notes`。
   - **参数类资产必须声明型号**：`sku` / `pdp` 资产，以及 query 含参数信号（英寸 / channel / USB / hardwire / GPS / 价格等）的 landing / category，`target_models` 不得为空；声明了事实表里不存在的型号同样判 blocking。
   - **事实完备度闸门**：型号核心字段（screen_size / power / cameras / mount / gps / price / availability）命中 **< 5 项** 时判 `model_facts_insufficient`——该型号只能规划定性内容，不得安排参数类资产（尺寸/通道/供电/价格/支架/GPS），并把缺的字段与「需要客户补什么」写进 `risk_notes`。
   - **场景词必须兑现**：query 含紧凑/USB/投屏/支架/GPS 等场景信号，而型号事实表没有对应字段 → blocking（补事实或换型号），不得把场景词硬挂到不匹配的型号上。
9. **生成 Brief**：按 [references/asset-specs.md](references/asset-specs.md) 对应类型的骨架，填 `title` / `angle` / `outline` / `key_points` / `proof_points` / `cta` / `cta_url` / `internal_links` / `word_count` / `publish_order` / `dependencies`；带 `source_page` 的 sku Brief 以「改造清单」形式写，不写改后正文。每个 item 必须带 `stage` / `secondary_stage`。
   - **资产互链（必填）**：每个官网内容类资产（blog / category / landing / faq）至少写 1 条指向本次其他资产的 `internal_links`（优先 blog↔blog、blog↔category/landing/faq），不得只链商品页；锚文本必须具名，目标必须是本矩阵里已给 `target_url` 的其他资产，禁止自链与死链。
8.5 **引用内容参考**：`research/citations.json`（或 `sampling.json.citations`）存在且有 `status=ok` 条目时，把与 item `stage` **同层**的引用条目写入该 item 的 `reference_citations`（`[{title, url, domain, headings, excerpt 前 200 字}]`），并把「AI 正在引用这类结构」的可借鉴点落进 `key_points`。使用规则严格按 [references/citation-usage.md](references/citation-usage.md)：只借鉴结构与证据点，禁止照抄原文句子；官网资产不因引用内容引入竞品品牌名。
9. **自检**（必须全部通过）：
   - 字段名必须与 schema 完全一致：`asset_id`（不是 id）、`primary_query`（不是 query）、`intent`、`stage`、`secondary_stage`、`channel`、`asset_type`；字段名写错会导致平台勾选成稿失败，写完后逐项核对。
   - `summary.total_queries == len(items) + len(gaps)`
   - 每个 `primary_query` 在 items 中唯一
   - `asset_id` 唯一，格式 `<type>-NN`（如 `blog-01`、`sku-03`）
- 每个 item 都有 `stage`；`secondary_stage != stage` 或为 null；`by_stage` 与 items 统计一致
   - 官网类资产（blog/landing/category/sku/faq）brief 中不出现竞品品牌名
   - 无编造参数；不确定的事实写 `待核验`
   - `title` 语言跟随 `article_language`（缺省英文）
   - `source_page` 只能指向 `status` 为 `ok` / `manual` 的页面；抓取失败的页面一律不得分配
   - 带 `source_page` 的 item 必须同时有 `source_url`、`rewrite_mode=existing_page`，且 `target_url` 等于 `source_url`
- 没有 `source_page` 的 sku item 不得出现 `rewrite_mode`
10. **写文件**：用 apply_patch 写入 `plan/content_matrix.json`。
11. **机械自检（有 python 时必须跑）**：写完矩阵后执行
    `python3 scripts/check_matrix.py --project <项目目录> --competitors "<已知竞品，逗号分隔>" --budget <asset_budget>`
    - 退出码非 0 时，按报出的 blocking 逐条修矩阵并重跑，直到 PASS；warning 记进 `risk_notes` 后放行。
    - 脚本覆盖：字段名（`asset_id`/`primary_query`）、`stage`/`secondary_stage` 合法性、`intent`/`priority`、`asset_type` 启用范围、官网类 `target_url` 必填、站内内链闭环（防死链）、`outline` 结构与条数、`which_subtype`/`answer_items` 与标题形态、`word_count` 档位、`confidence<0.70` 需 `needs_review`、`source_page`/`source_url`/`rewrite_mode` 关联、`summary` 三项统计、`gaps.reason`、`asset_budget` 截断、官网资产不点名竞品。
    - 平台（青蛙）环境无 python 时，按上面的清单人工逐条核对并在 `summary` 后注明「未跑 check_matrix.py」。

## 硬性规则
- 方案阶段禁止写正文、段落草稿、完整文案；`outline` 只写小标题与要点，`key_points` 用短句。
- `asset_budget` 是资产总数上限；超预算按 P0→P2 截断，剩余 query 进 `gaps`，`reason` 写 `budget`。预算不足以同时满足篇数下限时，先保 `article_count`，再压缩其它资产，禁止为了凑资产数顶破预算。
- `article_count` 是可发布文章数量下限：只有文章类资产（blog / landing / category / thirdparty_pr / thirdparty_review / qna / social / ecommerce / faq）计入文章数，SKU 改造不计；规划时先保证文章类资产数 ≥ `article_count`（不足时把低价值非文章 query 改落为文章类；启用类型中没有文章类可用的，在 `risk_notes` 说明），再在预算内补其它资产。
- 对比/替代/review 类只允许落三方媒体；官网只能写类别级判断标准，不点名竞品。**官网不做任何形式的竞品对比页——包括有证据的客观对比（即使逐项参数有真实来源，也不允许在官网点名竞品）**；坚持该口径，避免官网对比内容被 AI 当作竞品对比来源。
- **意图直答（硬性）**：每条 item 必须带 2.1 的意图结构字段；`angle` 与 `title` 直接回答 `core_object` / `query_answer`，把 `constraints` 当主题、丢失 `core_object` 的 item 无效，必须重写。
- **一 query 一资产 + 主题不串（硬性）**：每个 item 只承接一条主 query；`title` 与 `outline` 第一个 H2 必须同时含 `core_object` 与该 query 的限定词，禁止两条不同 query 合成一篇，禁止标题与 query 主题错位。
- **承诺必须落位（硬性）**：`angle` / `key_points` 里承诺要写的内容（补充 / 包含 / 单独写一节 / include / add / cover 等）必须在 `outline` 里有对应 H2 或 points；落不了位就删掉该承诺，禁止只写在 `angle` 里、正文却不交付。
- **标题不得复述 query（硬性）**：`title` 禁止与 `primary_query` 逐字或换序相同（忽略大小写、标点、开头疑问词后比对）；必须改写成带角度的陈述式标题，例如把 `Which free antivirus for Windows can also clean up junk files and free up storage?` 写成 `Free Windows Antivirus with Junk Cleanup: What to Check`，且不超过 65 个字符。
- **品牌自有口吻**：官网资产陈述客户自有能力（茶园/工厂/产能/批次记录/认证）时，`angle` / `key_points` 必须以 We/Our 或品牌名作主语，只能用知识库事实；禁止「供应商通常…」这类第三方口吻；知识库没有的数字写进 `risk_notes` 待确认，禁止 several tons / many tons / 数吨 等模糊量词。
- **竞品口径（客户硬性要求）**：官网资产零竞品信息；目录型 query（which websites/apps/where can I…）的完整答案只落三方/社区资产，官网承接页必须给出 ≥3 类可枚举答案（`answer_items`），不满足就进 `gaps`，禁止为凑数在官网写答非所问内容。
- **which 答案形态（硬性）**：question_type=which 时 `which_subtype` 必填；platform_list/product_list 的 `answer_form` 必须是 list、`answer_items` 3–5 条且每条带识别信号；taxonomy 用分类树、criteria 用检查清单、comparison 用对比维度，不得互相套用；which 类标题禁止以 How to / What to / Why 开头（把“哪些”写成“怎么做”即意图错位）。
- query 含问号或疑问词时，原问句必须进入对应 Brief 的 `query_text` 或 FAQ 问题列表。
- 给了 URL 不等于必须改造：只有页面与 query 的产品/型号匹配时才挂 `source_page`；不匹配就在 `risk_notes` 说明并放弃使用该页面。
- JSON 必须闭合、可被 `json.load` 解析；不要用 markdown 代码块包裹，不要写注释。
- 不输出正文样例，不生成 HTML。
