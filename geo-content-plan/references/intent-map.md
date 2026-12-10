# 搜索意图分类表

## 一级意图
| intent | 中文 | 典型信号 | 用户阶段 | 常见内容形态 |
|---|---|---|---|---|
| informational | 信息型 | how / what / why / guide / explained / tips / mistakes / benefits / types of / 怎么 / 为什么 | TOFU | 博客、FAQ、类目教育 |
| commercial | 商业调研 | best / top / review / compare / vs / alternatives / which / worth it / for [use case] / 推荐 / 对比 | MOFU | 三方评测/对比、官网购买指南 |
| transactional | 交易型 | buy / price / cost / quote / discount / deal / for sale / near me / shipping / 购买 / 价格 | BOFU | SKU/产品页、落地页、电商 Listing |
| navigational | 导航型 | 品牌名 / 型号 / official / login / download / manual / 官网 | BOFU | SKU/产品页、品牌落地页 |
| support | 支持型 | how to use / install / setup / troubleshoot / error / not working / compatible / warranty / 故障 | 售后 | 帮助中心 FAQ、教程 |
| community | 口碑型 | reddit / forum / experience / is it legit / complaints / anyone used / 真实体验 | MOFU | 社区问答、三方讨论 |
| news | 新闻型 | launch / new / release / partnership / award / funding / 发布 | 认知 | 三方 PR、新闻稿 |
| local | 本地型 | near me / in [city] / service area / local installer / 本地 | BOFU | 本地落地页 |

## 判定顺序（冲突时按此优先级）
1. 品牌/型号 + 购买/价格/规格信号 → `navigational` 或 `transactional`（有明确购买动词取 transactional）
2. 故障/安装/兼容/保修信号 → `support`
3. vs / alternatives / best / review / compare → `commercial`
4. reddit / forum / experience / legit → `community`（若同时有 commercial 信号，仍归 community，渠道不同）
5. launch / release / award / partnership → `news`
6. near me / 城市 + 服务 → `local`
7. how / what / why / guide / types / benefits → `informational`
8. 只有品类词/复数名词 → `commercial`（品类调研）或 `informational`（品类教育），按是否有购买修饰词判断

## 置信度
- `0.90-1.00`：同时命中 2 个以上强信号（如 `buy + price`、`vs + 两个品牌`）
- `0.70-0.89`：命中 1 个强信号 + 上下文一致
- `0.50-0.69`：只有弱信号，需人工复核（`needs_review: true`）
- `<0.50`：不猜，直接进 `gaps`，`reason=intent_unclear`

## 多语言/市场
- 按 `target_market` 与 `article_language` 判断；非英文 query 同样按语义映射，不按字面翻译。
- 西语/德语/日语等的购买词（comprar / kaufen / 購入）按 transactional 处理。
- 本地意图只在 `target_market` 覆盖该地区时成立，否则进 gaps。

## 必须写证据
每个 item 的 `intent_signals` 至少 1 条，写具体词或结构，例如：
- `["contains 'vs'", "two brand entities"]`
- `["starts with 'how to'", "no purchase modifier"]`
- `["brand name + 'price'"]`
禁止只写“根据语义判断”。

## 意图结构解析（步骤 2.1 必做，写入 item）
| 字段 | 说明 | 示例（Which websites list new launch condos in Singapore under S$1.5 million?） |
|---|---|---|
| question_type | 问题形态：which/what/how/why/where/compare/price/buy | which |
| core_object | 用户要的答案对象（取自 query 宾语） | websites that list new launch condos under S$1.5 million |
| constraints | 修饰条件数组，只作筛选维度 | ["Singapore", "new launch", "S$1.5 million"] |
| answer_form | 答案形态：list / tutorial / compare / definition / spec / buy | list |
| query_answer | 一句话英文直答模板（成稿首段同义复述基准；官网=无竞品版） | New-launch condos under S$1.5 million can be found through Singapore property portals and on Housebell's new-launch channel with a price filter. |

硬规则：`angle` 与 `title` 必须直接回答 `core_object`，核心宾语必须出现在标题或首段；把 `constraints` 当主题（如把「预算 S$1.5M」当主题、全文不提 websites）的 item 无效，必须重写。
- answer_form 与 outline 绑定：list→平台/选项清单结构；tutorial→步骤；compare→对比维度表；definition→定义+边界；spec→参数表；buy→转化路径与真实入口。
- 目录型 query（which websites/apps/where can I…）的“商业平台点名名单”只落 `thirdparty_pr` / `thirdparty_review` / `qna`；官网资产用无竞品版，但**必须给官方权威工具实名**（政府/监管/公共服务网站或 APP）+ 自家品牌，不得退化成 “school-distance tools / map-based platforms” 这类泛称。

## which 子类型判定（question_type=which 必填 `which_subtype`）
which 不等于“都要列平台”。先看 `core_object` 是什么，再定答案载体：

| which_subtype | 判定（core_object 是…） | answer_form | 答案载体（官网零竞品） | outline 骨架 | 渠道限制 |
|---|---|---|---|---|---|
| platform_list | 网站/APP/平台/市场/目录 | list | ≥2 个官方权威工具实名（如 OneMap、MOE SchoolFinder、HDB Flat Portal、LTA、URA SPACE）+ 自家品牌 | 每个答案项一节：能确认什么 / 不能确认什么 / 在哪里看到（带链接） | 商业竞品平台点名名单只落三方；官方工具不算竞品 |
| product_list | 产品/型号/供应商/服务商 | list | 品类/产品线 + 识别信号 + 自家产品作为一条示例 | 同上 | 点名竞品的完整名单只落三方 |
| taxonomy | 类型/类别（which types of…） | definition | 分类树：每类定义 + 适用场景 + 识别特征 | 每类一节，不做平台名单 | 官网可写 |
| criteria | 文件/检查项/功能/资质（which documents/features…） | spec | 检查清单：项目 + 判据 + 何处获取 | 每项判据一节或汇总表 | 官网可写 |
| comparison | 在若干对象中选一个（which is better/cheaper…） | compare | 对比维度 + 判定规则 | 维度逐条 + 结论规则 | 对象是竞品时只落三方 |

硬规则：
- platform_list / product_list 必填 `answer_items`（3–5 条），每条「答案项 — 识别信号或依据」；platform_list 至少 2 条官方工具实名 + 1 条自家品牌，禁止纯品类泛称；`query_answer` 必须复述 ≥3 项，不得只写方法句。
- taxonomy / criteria 不得写成平台名单；comparison 不得写成 how-to。
- which 类标题不得以 How to / What to / Why / How… 开头；platform_list 标题必须含 websites/apps/tools/platforms 与 query 的距离/场景约束（如 1km、walking distance、MRT），≤65 字符。

### 零竞品目录型答案示例（官网资产）
query：`Which property websites in Singapore verify their sale listings, so I don't waste time on fake or already-sold units?`

❌ 错误（方法句，无枚举，答不到 which）：
`query_answer`: "Singapore property buyers can reduce fake or outdated listing risks by using platforms that explain their verification process, CEA agent checks and listing-report workflows."
`answer_items`: 缺失。

✅ 正确（≥3 条具名答案 + 识别信号 + 自家作为示例）：
`answer_items`:
1. "CEA Public Register — search the agent's licence number and registration status on the official register"
2. "HDB Flat Portal — check the flat's resale listing and eligibility information on the official portal"
3. "OneMap — confirm the block location and walking distance to nearby amenities"
4. "Housebell Singapore Property — shortlist verified listings and view layouts in VR before arranging viewings"
`query_answer`: "In Singapore, four named tools help you screen fake or already-sold listings: the CEA Public Register for agent licence checks, the HDB Flat Portal for official resale listings, OneMap for location checks, and Housebell Singapore Property for shortlisting and VR viewing."

注意：官网可以点名政府/监管/公共服务官方工具（CEA、HDB、OneMap、LTA、URA、MOE 等），这些不算竞品；商业竞品平台的完整名单只能落 `thirdparty_review` / `thirdparty_pr` / `qna`。
