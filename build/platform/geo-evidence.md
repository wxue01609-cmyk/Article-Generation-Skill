## 平台落位
- 平台在成稿前会下发 `evidence_ledger_json`（由 facts、企业/产品知识库、附件生成）：有该字段时直接把它作为账本并原样沿用 `claim_id`，不再要求证书扫描件/官网快照/`site_inventory`，也不得声明 `ledger_missing=true`；正文企业级断言用 `data-evidence="c-xxx"` 绑定其中 `verified` 且 `approved_for_publication=true` 的 claim。
- 青蛙端没有 `scripts/check_ledger.py` 与磁盘：未下发 `evidence_ledger_json` 时按规则正文人工建账本，等价内容放进输出 `notes`（按 claim 列出）或矩阵 Brief 的 `proof_points`；只在正文里写 `verified` 且 `approved_for_publication=true` 的 claim。
- 证据账本 `evidence/ledger.json` 的等价内容放进输出 `notes`（按 claim 列出）或矩阵 Brief 的 `proof_points`；只在正文里写 `verified` 且 `approved_for_publication=true` 的 claim。
- 客户待确认项输出到**顶层** `pending_confirmations`（每项 `{key, claim_id, asset_id 或 change_id, question, suggested_default, why}`，问题 + 建议默认值），与 geo-sku-rewrite 共用同一 schema；不下「待核验」占位进正文，`notes` 只保留「未建账本，仅用抓取值」类说明。
- 客户知识库/附件原文属于 A 级 `kb` 来源，可支撑认证、检测、产能等可发布 claim；缺证书编号、有效期、审核范围等细节写入 `pending_confirmations`，不得因此阻断整批文章。`site_inventory` 只用于站内存量去重、内链与 URL 复用，不作为事实/认证的必备来源。
- 证据来源优先：抓取页面原文 > 企业知识库 > 产品知识库 > 权威第三方；与抓取页面矛盾的旧信息以抓取页面为准并记录差异。
