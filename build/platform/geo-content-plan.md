## 平台落位（字段名铁律）
- 矩阵 item 字段名严格用 `asset_id` / `primary_query`（不是 id/query），否则勾选成稿失败；写完逐项核对。
- 三方资产 `target_url` 写 `external:TBD`；每个 item 带 `stage` / `secondary_stage`（`secondary_stage` 只做内链位）。
- 因子库在系统提示词 `agent.md` 末尾「因子库数据」块；每个 item 必须带 `factors`（2-4 个 id）与 `authority_actions`。发现新规律时在顶层输出 `factor_updates`（`action=add`，`name` 用因子名），平台自动建条目并改写引用；没有就省略。
