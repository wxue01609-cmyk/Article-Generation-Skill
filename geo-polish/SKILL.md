---
name: geo-polish
description: 海外 GEO 质检与后处理。三种模式：①批量模式——对生文线文章做合并容错、违禁词清洗、链接校验替换、社交帖子兜底、机械质检；②改动卡模式——对 SKU 改造交付物跑事实/证据/可提取/渠道/分发五关；③全链路模式——对内容建设按 stage 分组的成稿包做五关质检并出 polish_report.json。当文章或内容资产已生成、需要质检时使用。
---

# GEO 质检与后处理（geo-polish）

来源：Dify 工作流「海外GEO生文-wx-360gpt-v18-13」最后阶段（articles-merge 合并输出 → N8-pre 文章清洗 → L-extract/L-verify/L-parse/L-replace 链接校验 → S-post 社交帖子兜底 → N8 结果合并）。

## 执行流程（严格按序）

> 模式选择：批量生成的文章 → 走下方步骤 1-6（批量模式）；SKU 改造交付物 → 走「改动卡模式」；**内容建设成稿包（按 stage 分组）→ 走文末「全链路模式」**。

### 步骤 1 合并与截断容错
- 聚合标准版 + 品牌版等全部文章为 all_articles；任一文章 JSON 截断未闭合时，用正则提取 title/content/description 兜底，并在 self_review 标记截断。
- 规则见 [references/05-output-merge.md](references/05-output-merge.md)。

### 步骤 2 文章清洗（N8-pre）
- 违禁词替换字典（最字系列/一字系列/级首系列/通用极限词，长词优先替换）
- HTML 规范化：标签名小写、b→strong、斜体脱壳、嵌套 strong 扁平化
- 删除工作流内部标签（结构/开篇/视角/分组标签与内部字段名）与 SKIP 占位标记、残留清理
- 规则与示例见 [references/01-cleaning.md](references/01-cleaning.md)。

### 步骤 3 链接校验（L-*）
1. L-extract：提取文章全部 href + 素材池 URL，去重且只保留 http/https
2. L-verify：逐个 URL 用内置 web_search 确认可访问（原工作流调 360 API，此处规则不变）：能打开且内容有效 → ok；404/域名失效/跳转无关页/搜不到 → dead，并给出替代 URL（与文章上下文关键词匹配，优先同域名，其次品牌官网或权威来源，替代 URL 必须联网确认真实存在）
3. L-parse：解析校验结果，兼容截断 JSON，逐段提取完整对象
4. L-replace：ok 保留；dead 优先用校验给的替代 URL，其次同域名已验证链接，都没有则去掉链接只留文字
- 提示词原文与规则见 [references/02-link-check.md](references/02-link-check.md)。

### 步骤 4 社交帖子兜底（S-post）
- publish_media 命中社交/社区渠道时：整表删除、删 TL;DR 段、h1-h6 去标签留文字、链接去标签留锚文本、加粗斜体去标签、空段落收敛。
- 与写作提示词的帖子模式互为双保险；真人感 6 条（REAL6）见 [references/03-post-shaping.md](references/03-post-shaping.md)。

### 步骤 5 机械质检（N8 结果合并）
- 标题：禁止 [____]/[待补充]/{keyword} 等占位符、禁止营销词、禁止冒号/半截词结尾
- 正文：禁止 ** 残留、占位符泄漏、价格信息、内部骨架标注（approx_words/全文目标字数）、软广免责声明、内部标签、CTA 转化话术（立即购买/加微信等）、绝对化营销词（best/#1/revolutionary/ultimate 等）、无条件绝对化断言（always/never/definitely/no…at all，句内无 if/when/after/once/unless/depends on 即命中）、前提条件缺失（离线地图≠完整离线导航等）、平台兼容性遗漏（REVER/Gaia GPS × CarPlay/Android Auto 须写明范围）
- 词包覆盖：正文问句 ≥2；奖项/资质表述与画像核证结果一致
- 主题覆盖（文章 JSON 含 topic 时）：核对文章所属主题的每个 query 在正文有实质覆盖，缺漏的在自评中标记并补足；质检报告注明每篇文章的主题归属
- 机械检查项与 LLM 自评合并为 quality_score
- 完整检查清单见 [references/04-quality-check.md](references/04-quality-check.md)。

## 输出
最终文章 JSON：title / content（HTML，已清洗）/ description / tags / self_review / fact_sources / quality_score，可直接发布。

### HTML 文件组装（保存 articles/第N篇.html 时必须执行）
- 完整 HTML 必须包含 <!DOCTYPE html> 与 <head>（meta charset / viewport / description / title），正文放在 <body><article>。
- <head> 内必须注入表格样式（固定内容，缺则补）：
<style>
table { border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 14px; }
th, td { border: 1px solid #d0d7de; padding: 6px 10px; text-align: left; vertical-align: top; }
th { background: #f6f8fa; font-weight: 600; }
</style>

### 步骤 6 表格样式校验（追加在机械质检之后）
- 对每一篇含 <table> 的文章 HTML：<head> 内必须已注入上方表格样式，缺则就地补入，再保存。

## 改动卡模式（SKU 改造 / 内容优化交付物）

整套流水线（SKU 改造通道）：geo-contract → geo-diagnose → geo-strategy → geo-evidence → 生产类 → **geo-polish** → geo-measure。

> 仓库边界：`geo-contract` / `geo-strategy` / `geo-measure` 不在本仓库内。本仓库保证的是改动卡的交付物格式与质检口径；没有 `strategy/changes.json` 时，改动卡模式不适用，改走下方「全链路模式」（内容建设成稿包），不要因此判定整条链路失败。

对每张 `status=in_production` 的改动卡：
1. 运行 `python3 scripts/check_deliverable.py --project <项目目录> --change <change_id> --write`，按资产类型补跑对应脚本（博客跑 `scripts/check_article.py`；feed 与 schema 跑 `geo-pdp/scripts/check_feed.py` / `geo-pdp/scripts/check_product_schema.py`；有外链时跑 `scripts/check_links.py`）。
   - 内容建设成稿包里的普通资产（blog/landing/category/faq/qna/pr/social/ecommerce）用 `--channel content_build --asset-type <类型>` 跑机械质检：CTA 与价格不判违规（由 brief 与证据关把关）、词包原词所在句子豁免绝对化词。
   - 字数统一按 Brief 的 `word_count` ±20% 校验：调用时加 `--matrix plan/content_matrix.json`（按 asset_id 匹配目标字数）；只有矩阵里查不到该资产时才退回资产类型固定区间，避免「成稿按 ±20%、质检按固定区间」两套口径互相打脸。
   - 外链 `<a target="_blank">` 必须带 `rel="noopener"`，由 `check_article.py` 代码校验（此前只写在文档里，实际没有执行）。
2. 按 [references/06-channel-gates.md](references/06-channel-gates.md) 完成人工检查项，补入 `qa/<change_id>.json`。
3. 任一关卡 fail：改动卡置为 `qa_failed`，把问题清单退回对应生产 skill；修改后重跑。
4. 全部通过：改动卡为 `qa_passed`，提交人工审批（对比页、合规叠加层、法务要求的交付物另需法务审核）。审批完成后填写 `human_approval` 并把卡置为 `approved`，交给 geo-measure。脚本不会自动审批。

内容建设通道的全链路质检见下节；SKU 资产的证据编号（`evidence_id`）在「全链路第 2 关」按 evidence 账本校验。

## 全链路模式（内容建设成稿包）

适用：`geo-content-write` 产出的 `assets/` + `assets/asset_index.json` + `assets/stage_index.json` + `packs/<stage>/manifest.json`。**按 stage 分单元跑**，每层独立出结论，不因某层不过而卡住其它层。

### 第 0 关 · 本地化（先跑，按目标市场）
读取 `locale_profiles.json`，按 `package.json.fields.target_market` 解析市场代码；解析不到就跳过并注明「未识别目标市场」。逐篇扫描：
- `level=hard` 的 wrong 词出现 → **blocking**（如新加坡文章出现 railway / parking lot；英式文章出现 color/center/elevator；中文新加坡文章出现「的士/出租车」）；
- `level=soft` 的 wrong 词出现 → **blocking**（与 hard 同权必改），并给出 right 建议词；
- 同一篇混用 en-US / en-GB 拼写（color+colour、center+centre、-ize+-ise）→ blocking（整篇必须统一）；
- `whitelist` 里的短语整体命中时，不再按其中的 wrong 词报（如 `executive condominium` 不报 `condominium`）；
- 备注方括号里的中文含义（如【共管公寓】）出现、但 `whitelist` 词未出现 → warning，建议改用白名单词；
- `learned.exceptions` 里的词不再报（误诊已登记）。
报告写入 `qa/localization_report.json`，同时并入 `polish_report.json` 的 `localization` 区块（`{market, hard, soft, files}`）。本地化关的 blocking 修复后才能交付；只改词与表述，不改产品事实。

### 第 0.5 关 · 型号事实（代码级，先于五关）
平台会在成稿后生成 `qa/facts_check.json` 与 `qa/model_check.json`，这两份报告是代码判定，不允许模型用「已核对」覆盖：
- `facts_check.json` 里任何 `blocking` → 该 stage 判 blocking，不得交付；常见规则：`value_not_allowed`（数字与事实表不符）、`fact_missing`（事实表没有该类数字）、`claim_without_fact`（USB/硬接线/投屏/四路等定性断言无事实）、`forbidden_combo`（命中型号禁用组合）、`cross_asset_inconsistent`（同型号跨篇参数打架）。
- `facts_check.json` 的 `gated` 为 `blocking` 时同样阻断：商品页快照缺失但方案涉及产品参数（尺寸/供电/摄像头/分辨率/价格/支架/GPS）的，不得降级放行；`blocking` 必须同步汇入 `polish_report.json` 的 `summary.blocking` 与 `by_stage.product_fact`，报告整体 `blocking > 0` 不得交付。
- `model_check.json` 里的 `model_facts_insufficient` / `target_models_missing` / `model_not_in_facts` / `query_model_mismatch` → 方案层提示：方案报告标红、写入待确认清单，这些资产只能先做定性内容（不拦方案生成）；成稿阶段由 `facts_check` 对具体数字硬阻断，补齐事实表后重跑。
- `qa/pending_facts.json` 与 `qa/pending_confirmations.json` 是待客户确认清单（区分「缺失」与「待核对」），质检报告里原样带出，不得自行删除。
- 否定表述（`does not support …` / 不支持 / 无法）不判违规；事实表为空且正文无高危数字时只记 warning，不算通过。
- **CTA 关闭核对**：`fields.primary_cta` 为「无/暂无/不需要/不设置」等值时，正文出现任何 CTA 按钮（`class` 含 `cta`）、`cta-wrap`/`cta-box` 转化区或「Shop now / Buy now / Book a demo / Contact us」类行动号召 → blocking，必须删除后重跑该层。

### 第 0.6 关 · 意图直答（先于五关，逐篇核）
逐篇对照 matrix item 的 `query_answer`（无则用 `primary_query`）核验：
- 首段 60 词内是否同义复述并直接回答原问题；只讲周边话题、把修饰条件当主题、丢核心宾语（如问「哪些网站」全文没提网站）→ `blocking`「答非所问」，按 `query_answer` 重写首段与 outline。
- 标题与正文一致性：标题承诺的内容正文必须覆盖；整体偏离 → `blocking`，轻微缺漏 → `warning`。
- 直接回答块（代码 `head_check` 同步查）：H1 后第一个 H2 必须逐字等于 primary_query，其下 60 词内首句以品牌全称（或同句含品牌名的「We at <Brand>」）作答；缺失 → `blocking`「缺直接回答块」。
- 官网资产（blog/landing/category/sku/faq）：正文/标题/CTA 出现竞品品牌名、竞品平台名、“其他平台”推荐 → `blocking`（客户硬性要求；平台按 `known_competitors` 机械拦截，模型同样自查）。
- 目录型 query（which websites/apps/where can I…）：资产必须为 `thirdparty_pr` / `thirdparty_review` / `qna`；若落在官网资产且点名平台 → `blocking`，改资产类型或按官网无竞品版重写。

同关补查（A–G 类）：
- **A 企业事实无证据**：企业级断言（我们测试过 / 采用某标准 / 通过认证 / 平台核验流程）必须带 `data-evidence` 指向账本 verified+approved claim（客户知识库/附件原文属于 A 级来源，可直接支撑可发布 claim）；无账本可发布 claim → `blocking`；缺证书扫描件/编号只列 `pending_confirmations`，不阻断整批。用「同行都做」替本品牌背书 → `blocking`。
- **B 精确操作无出处**：按键映射、图标位置、长按秒数、菜单路径必须写清「型号 + 界面（原车/主机/手机 App）+ 来源」；缺来源或缺界面 → `blocking`「操作无出处」；文末「不同型号可能不同」不豁免。
- **C 核实推给读者**：「请确认/请核实/请比较/check with」后必须紧跟官方链接、编号步骤或成功/失败判据；三样全无 → `blocking`，改成停靠状态下的可执行流程。
- **D 标题大于交付**：标题承诺 checklist/guide/steps/检查/清单/指南，正文却没有对应检查项、步骤或表格 → `blocking`，改标题或补结构。
- **E 重复与归属**：多篇共用同一模板（先定义需求→再核实→不要假设）、同组技术结论重复、与站内已有文章重叠仍另发 → `warning`；判断重复看用户问题与结论，不看关键词；同一结论只在一篇展开，其余内链引用。
- **F 第三方顾问口吻**：candidate / requirement / workflow / arrangement / stakeholder / procurement 等采购审查用语，及「该产品有吸引人的功能」「决定是否满足你的需求」这类外部评测口吻 → `warning`，改为官网直接对用户说话。
- **F2 FAQ 生硬 / 品牌缺位**：FAQ 问句必须逐字取自 `Brief.faq`（为空时才取自 query / `persona_json.questions` / 采样原始 query）；答案首句用品牌全称或客观事实句直接回答（如「Housebell Singapore Property supports…」或「Use OneMap to…」），不得以裸 We/Our 开头（如「We maintain…」「We recommend…」），其后可用 you/your 给建议。出现 `Commercial buyers commonly request`、`Procurement teams often request`、`You should look for` 这类第三人称/说教开头 → `blocking`（代码 `faq_not_brand_first`），按品牌自荐或客观操作句重写后再交付。
- **F3 品牌绑定 / 内部来源 / 模糊量词 / CTA 缺位**：① 开头 80 词内未出现品牌名（第三方/社区资产豁免）→ `warning brand_binding`，补品牌主语，不得只靠裸 We/Our；② 正文出现「根据知识库 / According to the provided product knowledge base」等内部来源指代 → `blocking meta_source_leak`，改成品牌全称事实句或「We at <Brand>」；③ several tons / many tons / 数吨 / 大量 等模糊量词代替数字 → `warning vague_quantity`，没有数值就改定性并列入待确认；④ landing 且 `fields.cta_url` 有值而正文没有该链接按钮 → `warning cta_missing`（`primary_cta=无` 时不报），补渲染 CTA。
- **G 新旧信息与泛化**：把历史批次、他型号参数外推到现售型号，系统版本/接口新旧说法冲突，「所有型号/全系/有该功能即可」式泛化 → `blocking`；必须写具体型号与年份或固件版本。

### 3.5 因子核验与打分卡（先于五关跑，按因子库逐条核验）
读取 `factor_library.json`（优先平台根目录实时库；青蛙端读系统提示词 agent.md 末尾内置的「因子库数据」块（与本地实时库同源，全阶段可读）；本地无独立文件时直接读平台根目录实时库，禁止自造因子定义），只对「本层因子 + 全局因子」逐条核验（矩阵 item 带 `factor_details` 时以其 `check` 为准，不必再找文件）：
1. **准入因子（`admission_factors`，一票否决）**：a-01 核心 claim 全部 verified 且可发布（查 `evidence_ledger_json` 或 `evidence/ledger.json`；平台会在成稿前预建账本并下发，收尾只核对。**有平台账本时 `ledger_missing=false`，不得因缺证书扫描件/官网快照重判未建账本；未建账本时：正文含具体数字/政策/认证 → `blocking`；纯定性 → `not_applicable`**，并在报告标 `ledger_missing=true`）；a-02 官网类资产零竞品点名；a-03 正文零照抄（引用 excerpt 比对）；a-04 无禁用 claim / 合规限制；a-05 页面可抓取（**仅对已存在页面**：site_audit 200 且无 noindex/robots 拦截；本次新写、尚未发布的资产记 `not_applicable`，发布后再回测）；a-06 电商参数/价格可追溯到账本（无账本但改后属性写了参数/价格 → `blocking`；没有任何参数与价格时才记 `not_applicable`，缺失字段一律留空）。任一失败 → `blocking`，写进 `factor_audit.admission`，该资产不得交付。
2. **增益因子逐条核验**：对每个资产 Brief `factors` 的因子，按库中 `check` 检查正文/JSON 是否做到，逐条记 `pass` / `warning` / `blocking`；`used_factors` 未覆盖 Brief 因子时记「未落实」warning，其余因子覆盖 <2/3 升 blocking；**Brief 标注【必选·不可跳过】的因子（mandatory=true，F-G-012~F-G-016）必须 100% 出现在 `used_factors`，缺任何一条直接判 blocking，不接受「本类型不适用」豁免**。
3. **打分**：`score = 100 × 命中因子的 weight 之和 ÷ Brief factors 的 weight 之和`（必选因子 weight=0，不参与加分也不占分母，只做一票否决）；grade：≥85 excellent、≥70 pass、<70 fail。**总判定以 blocking 为准**：准入因子失败、必选因子未全覆盖、或其余因子覆盖率 <2/3 任一出现，该资产整体判 `blocking`，score 只用于排序与修复建议，不得用 ≥70 反推为“通过”。
4. **fail 处理**：只重写命中失败因子的段落，最多 2 轮；2 轮后仍 <70 标 `needs_human`，不得整篇重写掩盖问题。
5. **组合重复与套话（保留为 warning）**：同一 `stage` 内 ≥3 个资产、且 ≥80% 的因子组合完全相同 → warning「因子组合疑似套模板」，附复用理由（item.factor_reason）时放行；同一批 `authority_actions` 命中通用套话 ≥2 条（如「首段直答 / 拆 H2 / 列表/表格承载 / 只写可核验事实 / 单一主 CTA」）→ warning「权威动作过于通用，需按 query 具体化」。
第 5 关的结构化与重复度以平台代码校验结果为准：`qa/head_check.json`、`qa/similarity_check.json` 为 blocking 时，不得在报告里放行；模型只负责修复，不负责改判。

结果写入 `polish_report.json` 的 `factor_audit`（按 stage/asset：`{asset_id, stage, score, grade, factors:[{factor_id, name, check, result, evidence}], admission, needs_human}`），进入 summary 汇总。

### 五关（每关都要给 pass / warning / blocking）
| 关 | 检查什么 | blocking 判定 | 修复动作 |
| --- | --- | --- | --- |
| 1 事实 | 正文数字/参数/政策是否能在事实表、抓取快照、客户资料或证据账本找到来源（**brief 不是事实源**） | 出现无来源的具体数字、价格、认证、评分 | 删改无来源内容或降级为定性表述；SKU 改造走 notes |
| 2 证据 | SKU：改后属性带 `evidence_id` 且能在 `evidence/ledger.json` 查到 `verified` + `approved_for_publication=true` 的 claim；普通资产：每条 proof_point 有出处（账本 claim / facts 表条目 / 抓取快照 / 客户资料，客户知识库属 A 级） | 有账本但改后属性无 `evidence_id` / 编号在账本查不到或未通过核验 → `blocking`；**无账本（未建 evidence/ledger.json 且无 `evidence_ledger_json`）且正文含具体数字/价格/认证/政策 → `blocking`**；无账本且全文为纯定性表述 → `warning`（须在报告标 `ledger_missing=true`，说明仅靠平台事实闸门兜底）。**平台已下发 `evidence_ledger_json` 或已有 `evidence/ledger.json` 时不得因缺证书扫描件/官网快照/`site_inventory` 判 blocking；认证/检测只要在账本有可发布 claim 即可写，缺证书编号/有效期等细节列 `pending_confirmations`，不阻断整批** | 回退该属性或补证据；确实没有可核资料时，把相关数字改成定性表述或省略，并在 `qa/事实核验.md` 说明 |
| 3 可提取 | answer-first：首段是否给结论、H2 是否可被单独引用、是否有可摘取清单/表格 | 首段无结论且全文无结构化要点 | 补结论段/摘要段 |
| 4 渠道 | 官网资产无竞品名与对比表；三方评测有披露；社区问答 0 链接 0 促销；文章类资产有 1 条权威外链或 `checks` 注明省略原因，且无竞品链接/推荐竞品页面 | 官网资产出现竞品名；出现竞品官网链接或推荐/对比竞品的页面链接 | 改写为类别级判断；删掉竞品链接，换成政府/标准/学术来源或直接省略 |
| 5 分发 | `asset_index.json` 与磁盘文件一一对应、`stage_index.json` 与 index 一致、字数 ±20%、站外链接 `target="_blank" rel="noopener"`；**head 结构化**（canonical / Article JSON-LD / dateModified / 作者 / og，见 `qa/head_check.json`、`qa/结构化检查.md`）；**重复度红线**（5-gram 相似度 <0.35，见 `qa/similarity_check.json`、`qa/重复度检查.md`）；客户自有域名产出 `qa/发布前检查清单.md`（robots 放行 OAI-SearchBot/GPTBot/Googlebot/Bingbot、sitemap、GSC + Bing 提交） | 索引与文件对不上 / 字数超范围 / 缺 canonical、Article JSON-LD、更新时间或作者 / 判定近重复 | 补索引或补内容；补 head 字段（客户未提供域名时 canonical 只记 warning）；按各自 query 重写同构文章，不合并 |

### 输出 polish_report.json
```json
{
  "version": "1.0",
  "generated_at": "2026-11-04 20:30:00",
  "by_stage": {
    "ai_exposure": {"assets": ["blog-01"], "blocking": [], "warnings": [{"asset_id": "blog-01", "gate": "3", "detail": "首段无结论"}], "pass": false},
    "pdp": {"assets": ["sku-01"], "blocking": [], "warnings": [], "pass": true},
    "conversion": {"assets": ["faq-01"], "blocking": [], "warnings": [], "pass": true}
  },
  "summary": {"blocking": 0, "warnings": 1, "gate_pass_rate": 0.93}
}
```
- 有 `blocking` 的层不得进入交付；`warning` 记入 `checks` 后放行。
- `factor_audit` 的 score/grade 同步写进每层 `assets` 的条目（如 `"factor_score": 82, "factor_grade": "pass"`），供 geo-diagnose 做因子效果回流。
- 修复后只重跑该层的质检，已 pass 的层不重复跑。
- 详细检查项与判定话术见 [references/06-content-build-check.md](references/06-content-build-check.md)。
