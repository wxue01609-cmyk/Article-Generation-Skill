#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""内容矩阵机械校验（geo-content-plan）。

读取 <项目目录>/plan/content_matrix.json，按 matrix-schema.md 与 SKILL.md 的约束
逐项核对：字段名、stage 合法性、资产类型、target_url、内链闭环、summary 统计、
预算截断、SKU source_page 关联、竞品口径。

用法：
  python3 scripts/check_matrix.py --project <项目目录>
  python3 scripts/check_matrix.py --project <项目目录> --competitors "Botslab,PawFlow" --budget 10

退出码：有 blocking 项返回 1，否则 0（warning 不影响退出码）。
"""
import argparse
import json
import re
import sys
from pathlib import Path

STAGE_VALUES = {'ai_exposure', 'pdp', 'conversion'}
INTENT_VALUES = {'informational', 'commercial', 'transactional', 'navigational',
                 'support', 'community', 'news', 'local'}
PRIORITY_VALUES = {'P0', 'P1', 'P2'}
FUNNEL_VALUES = {'TOFU', 'MOFU', 'BOFU', 'Retention'}
ASSET_TYPE_ALL = {'blog', 'landing', 'sku', 'category', 'thirdparty_pr',
                  'thirdparty_review', 'qna', 'social', 'ecommerce', 'faq'}
# 历史矩阵存在短名（pr/review/community/listing），平台补位也会写短名；
# 校验前统一归一，否则同一资产会被当成“未启用类型”。
ASSET_TYPE_ALIAS = {
    'pr': 'thirdparty_pr', 'review': 'thirdparty_review', 'community': 'qna',
    'listing': 'ecommerce', 'ecom': 'ecommerce',
    '博客': 'blog', '官网博客': 'blog', '落地页': 'landing', '官网落地页': 'landing',
    '类目页': 'category', '官网类目页': 'category', '官网faq': 'faq',
    '商品详情页': 'sku', '商品详情页改造': 'sku', '社交平台': 'social',
    '三方媒体': 'thirdparty_pr', '三方媒体pr': 'thirdparty_pr',
    '三方评测': 'thirdparty_review', '社区问答': 'qna', '社交': 'social',
    '电商listing': 'ecommerce',
}
OFFICIAL_ASSETS = {'blog', 'landing', 'category', 'faq', 'sku'}
# 占位 URL：文章尚未发布时允许留空或用占位符，发布后回填真实地址（不视为死链）
PLACEHOLDER_URLS = {'', 'placeholder', 'pending', 'tbd', 'todo', 'external:tbd'}
ASSET_ID_RE = re.compile(r'^(blog|landing|sku|category|pr|thirdparty_pr|review|thirdparty_review|'
                         r'qna|community|social|ecom|ecommerce|faq)-\d{2}$')
WORD_COUNT_RANGE = {
    'blog': (700, 1500), 'landing': (300, 700), 'sku': (150, 400),
    'category': (600, 1000), 'faq': (300, 600), 'qna': (150, 350),
    'thirdparty_pr': (400, 700), 'thirdparty_review': (600, 1000),
    'social': (0, 150), 'ecommerce': (200, 500),
}
MIN_OUTLINE = {'sku': 2, 'faq': 2}  # 其余资产默认 3
WHICH_SUBTYPES = {'platform_list', 'product_list', 'taxonomy', 'criteria', 'comparison'}
WHICH_ANSWER_FORMS = {
    'platform_list': 'list', 'product_list': 'list', 'taxonomy': 'definition',
    'criteria': 'spec', 'comparison': 'compare',
}
# 官网零竞品下的泛化他者表述：点名不了竞品，也不能用「其他平台/主流平台」变相指代
GENERIC_PLATFORM_RE = re.compile(
    r'(其他平台|其它平台|主流平台|各大平台|大多数网站|大部分平台|'
    r'other platforms?|other portals?|most platforms?|most portals?|leading platforms?|major portals?)',
    re.I)
TITLE_ENUM_RE = re.compile(
    r'(which|best|top|types of|options|sites|websites|apps|tools|platforms?|portals?|'
    r'suppliers?|manufacturers?|brands?|models?|devices?|software|services?|\b\d+\b)', re.I)
TITLE_BAD_PREFIX_RE = re.compile(r'^\s*(how to|what to|why\b|a guide to|guide to)', re.I)
# platform_list 标题必须点名“网站/APP/工具/平台”，不能只写主题
PLATFORM_OBJECT_RE = re.compile(
    r'\b(websites?|web\s?sites?|apps?|applications?|tools?|platforms?|portals?|sites?|director(?:y|ies))\b', re.I)
# platform_list 答案项必须是具名工具/平台，不能用纯品类泛称凑数
GENERIC_ANSWER_NAME_RE = re.compile(
    r'^(?:school[- ]distance|map[- ]based|resale|neighbourhood|neighborhood|property|listing|search|'
    r'official|local|online|digital|marketplace|review|comparison|data|transaction|new[- ]launch|'
    r'buyer|agent)\b.*\b(?:tools?|platforms?|apps?|websites?|sites?|portals?|resources?|services?|'
    r'solutions?|workflows?|databases?|director(?:y|ies))$', re.I)
GENERIC_NAME_TOKENS = {
    'school', 'distance', 'property', 'search', 'tools', 'tool', 'platforms', 'platform',
    'apps', 'app', 'websites', 'website', 'sites', 'site', 'portals', 'portal',
    'resources', 'resource', 'services', 'service', 'solutions', 'solution',
    'workflows', 'workflow', 'map', 'based', 'official', 'local', 'online', 'digital',
    'listing', 'listings', 'marketplace', 'review', 'comparison', 'data', 'transaction',
    'new', 'launch', 'buyer', 'buyers', 'agent', 'agents', 'best', 'top', 'free',
    'flat', 'flats', 'condo', 'condos', 'singapore', 'malaysia', 'london',
    'the', 'a', 'an', 'this', 'these', 'your', 'our',
}


def _name_keys(name, brand=''):
    """答案项名称的可核对关键词（取专名 token，用于核对 outline 小节）"""
    text = str(name or '')
    keys = []
    if brand and brand.lower() in text.lower():
        keys.append(brand.lower())
    for tok in re.findall(r"[A-Za-z][A-Za-z0-9.&'’-]*", text):
        core = tok.strip('.,')
        if core[:1].isupper() and core.lower() not in GENERIC_NAME_TOKENS:
            keys.append(core.lower())
    return keys


def _answer_name(entry):
    """取「答案项 — 识别信号」里的答案项名称"""
    return re.split(r'\s*[—–]\s*|\s+-\s+', str(entry or ''), 1)[0].strip()


def _named_answer_kind(name, brand=''):
    """判断答案项是否具名：brand / named / ''（泛称）"""
    text = str(name or '').strip()
    if not text:
        return ''
    low = text.lower()
    if brand and brand.lower() in low:
        return 'brand'
    if GENERIC_ANSWER_NAME_RE.match(text):
        return ''
    for tok in re.findall(r"[A-Za-z][A-Za-z0-9.&'’-]*", text):
        core = tok.strip('.,')
        if core[:1].isupper() and core.lower() not in GENERIC_NAME_TOKENS:
            return 'named'
    return ''


def _missing_title_constraints(title, query):
    """platform_list 标题必须覆盖 query 的距离/场景约束"""
    t = str(title or '').lower()
    q = str(query or '').lower()
    pairs = []
    if re.search(r'\b1\s*km\b', q):
        pairs.append(('1km', ['1km', '1 km', 'within 1km', '1-kilometre', '1 kilometre']))
    if re.search(r'walking distance|walk\s+distance|within walking', q):
        pairs.append(('walking distance', ['walking distance', 'walk to', 'walking route', 'walk route']))
    if re.search(r'\bmrt\b', q):
        pairs.append(('MRT', ['mrt']))
    if re.search(r'\bprimary school|\bschool\b', q):
        pairs.append(('school', ['school']))
    missing = []
    for label, options in pairs:
        if not any(o in t for o in options):
            missing.append(label)
    return missing
# angle 里出现承诺类措辞时，提示逐条核对 outline 是否有对应小节
PROMISE_RE = re.compile(r'(补充|单独写|写一节|再写|补一节|add a section|include a section|cover|explain how)', re.I)


# 标题不得照抄 query：忽略大小写/标点/疑问词后，query 实词被标题覆盖 ≥85% 即视为复述
TITLE_STOP = {
    'which', 'what', 'where', 'who', 'how', 'the', 'and', 'for', 'with', 'under', 'from',
    'are', 'can', 'could', 'should', 'would', 'is', 'to', 'of', 'in', 'on', 'at', 'a',
    'an', 'or', 'also', 'my', 'your', 'our', 'their', 'its', 'be', 'do', 'does',
}


def _title_key(text):
    """标题/query 比较键：忽略大小写、标点、空格和开头疑问词"""
    key = re.sub(r'[^a-z0-9]+', ' ', str(text or '').lower()).strip()
    return re.sub(r'^(?:which|what|where|who|how)\s+', '', key)


def _is_query_echo(title, query):
    """标题是否只是 query 的换序/换大小写版本"""
    qa = [w for w in _title_key(query).split() if w not in TITLE_STOP and len(w) > 1]
    if len(qa) < 4:
        return False
    tb = set(w for w in _title_key(title).split() if w not in TITLE_STOP and len(w) > 1)
    if not tb:
        return False
    hit = sum(1 for w in set(qa) if w in tb)
    return hit / float(len(set(qa))) >= 0.85


def canon_asset_type(value):
    """资产类型归一：短名/中文标签/全名 → schema 全名"""
    raw = str(value or '').strip()
    low = raw.lower()
    if low in ASSET_TYPE_ALIAS:
        return ASSET_TYPE_ALIAS[low]
    if raw in ASSET_TYPE_ALIAS:
        return ASSET_TYPE_ALIAS[raw]
    return low or raw


def check(results, level, name, detail=''):
    """记录一条校验结果：detail 为空视为通过，非空视为问题并计入。"""
    if detail:
        results.append((level, name, detail))
        print('  [%s] %s  %s' % (level.upper(), name, detail))
    else:
        print('  [PASS] %s' % name)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', required=True, help='项目目录（含 plan/content_matrix.json）')
    parser.add_argument('--competitors', default='', help='竞品品牌名，逗号分隔（校验官网资产不点名竞品）')
    parser.add_argument('--budget', type=int, default=0, help='资产总数上限（覆盖矩阵内/package.json）')
    parser.add_argument('--asset-types', default='', help='启用资产类型，逗号分隔')
    args = parser.parse_args()

    root = Path(args.project)
    matrix_path = root / 'plan' / 'content_matrix.json'
    results = []
    if not matrix_path.exists():
        check(results, 'blocking', '缺少 plan/content_matrix.json', str(matrix_path))
        _finish(results)
    try:
        matrix = json.loads(matrix_path.read_text(encoding='utf-8'))
    except Exception as e:
        check(results, 'blocking', 'content_matrix.json 不是合法 JSON', str(e))
        _finish(results)

    items = matrix.get('items')
    if not isinstance(items, list):
        check(results, 'blocking', '缺少 items 数组')
        items = []
    gaps = matrix.get('gaps') if isinstance(matrix.get('gaps'), list) else []
    summary = matrix.get('summary') if isinstance(matrix.get('summary'), dict) else {}
    fields = matrix.get('fields') if isinstance(matrix.get('fields'), dict) else {}
    if not fields:
        try:
            pkg = json.loads((root / 'package.json').read_text(encoding='utf-8'))
            fields = pkg.get('fields') if isinstance(pkg.get('fields'), dict) else {}
        except Exception:
            fields = {}

    # 字段名与唯一性
    ids, pqs = [], []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            check(results, 'blocking', 'items[%d] 不是对象' % idx)
            continue
        aid = item.get('asset_id')
        pq = item.get('primary_query')
        if not aid:
            check(results, 'blocking', 'items[%d] 缺 asset_id（注意不是 id）' % idx)
        if not pq:
            check(results, 'blocking', 'items[%d] 缺 primary_query（注意不是 query）' % idx)
        ids.append(aid)
        pqs.append(pq)

    dup_ids = {x for x in ids if ids.count(x) > 1}
    dup_pq = {x for x in pqs if pqs.count(x) > 1}
    check(results, 'blocking', 'asset_id 唯一', '重复: %s' % sorted(dup_ids) if dup_ids else '')
    check(results, 'blocking', 'primary_query 唯一', '重复: %s' % sorted(dup_pq) if dup_pq else '')

    # 启用资产类型
    enabled = set()
    for source in (args.asset_types, fields.get('asset_types', '')):
        if isinstance(source, str):
            for part in re.split(r'[,，、;；]', source):
                part = part.strip()
                if part:
                    m = re.search(r'[（(]([a-z_]+)[)）]', part)
                    if m:
                        part = m.group(1)
                    enabled.add(canon_asset_type(part))
    if not enabled:
        enabled = set(ASSET_TYPE_ALL)

    # 预算
    budget = args.budget or fields.get('asset_budget') or 0
    budget = int(budget) if budget else 0
    if budget and len(items) > budget:
        check(results, 'blocking', '资产数超预算',
              'items=%d > asset_budget=%d，应对剩余 query 做 budget 截断进 gaps' % (len(items), budget))

    # target_url / 内链闭环（未发布资产允许占位 URL，发布后回填）
    official_missing_url = [it.get('asset_id') for it in items
                            if isinstance(it, dict) and canon_asset_type(it.get('asset_type')) in OFFICIAL_ASSETS
                            and str(it.get('target_url') or '').strip().lower() in PLACEHOLDER_URLS]
    check(results, 'warning', '官网类资产 target_url 为未发布占位',
          '未发布占位（发布后回填）: %s' % official_missing_url if official_missing_url else '')
    urls = {it.get('target_url') for it in items
            if isinstance(it, dict) and it.get('target_url')}
    has_unpublished = bool(official_missing_url)
    dead = []
    pending = []
    for it in items:
        if not isinstance(it, dict):
            continue
        for link in it.get('internal_links') or []:
            target = link.get('target') if isinstance(link, dict) else None
            if isinstance(target, str) and target.startswith('/') and target not in urls:
                (pending if has_unpublished else dead).append('%s → %s' % (it.get('asset_id'), target))
    check(results, 'warning' if pending else 'blocking', '站内内链 target_url 闭环',
          ('待发布回填: %s' % pending) if pending else (('死链: %s' % dead) if dead else ''))

    for idx, it in enumerate(items):
        if not isinstance(it, dict):
            continue
        aid = it.get('asset_id')
        stage, sstage = it.get('stage'), it.get('secondary_stage')
        check(results, 'blocking', '%s stage 合法' % aid,
              'stage=%r' % stage if stage not in STAGE_VALUES else '')
        if sstage in (None, ''):
            pass
        elif sstage not in STAGE_VALUES:
            check(results, 'blocking', '%s secondary_stage 合法' % aid, '值=%r' % sstage)
        elif sstage == stage:
            check(results, 'blocking', '%s secondary_stage 不等于 stage' % aid)
        if it.get('intent') not in INTENT_VALUES:
            check(results, 'blocking', '%s intent 合法' % aid, '值=%r' % it.get('intent'))
        if not it.get('priority'):
            # 平台方案矩阵允许缺省 priority（按 P1 处理），不因此判失败
            check(results, 'warning', '%s priority 缺失' % aid, '按 P1 处理，建议补 P0/P1/P2')
        elif it.get('priority') not in PRIORITY_VALUES:
            check(results, 'blocking', '%s priority 合法' % aid, '值=%r' % it.get('priority'))
        if it.get('funnel') not in FUNNEL_VALUES:
            check(results, 'warning', '%s funnel 合法' % aid, '值=%r' % it.get('funnel'))
        atype = canon_asset_type(it.get('asset_type'))
        if atype not in enabled:
            check(results, 'blocking', '%s asset_type 已启用' % aid, '值=%r 不在启用列表' % atype)
        if aid and not ASSET_ID_RE.match(str(aid)):
            check(results, 'warning', '%s asset_id 命名规范' % aid,
                  '应为 ^(blog|landing|sku|category|pr|review|qna|social|ecom|faq)-NN')
        title_text = str(it.get('title') or '').strip()
        query_text = str(it.get('primary_query') or '').strip()
        if title_text and query_text and _is_query_echo(title_text, query_text):
            check(results, 'blocking', '%s 标题照抄 query' % aid,
                  'title 不得与 primary_query 逐字/换序相同，必须改写成带角度的陈述式标题，当前=%r' % title_text)
        if len(title_text) > 65:
            check(results, 'blocking', '%s 标题超长' % aid,
                  'title %d 字符，需精简到 65 字符内，当前=%r' % (len(title_text), title_text))
        angle_text = str(it.get('angle') or '')
        promises = [x.strip() for x in re.split(r'[；;。\n]', angle_text) if PROMISE_RE.search(x)]
        if promises:
            check(results, 'warning', '%s angle 承诺需核对 outline 落位' % aid,
                  '以下承诺必须在 outline 的 H2/points 找到对应落点，否则删掉该承诺：%s'
                  % ' / '.join(x[:80] for x in promises[:3]))

        # outline
        outline = it.get('outline') if isinstance(it.get('outline'), list) else []
        min_n = MIN_OUTLINE.get(atype, 3)
        if len(outline) < min_n:
            check(results, 'warning', '%s outline 数量' % aid, '建议 ≥%d，实际 %d' % (min_n, len(outline)))
        for sec in outline:
            if not isinstance(sec, dict) or not sec.get('h2') or not sec.get('points'):
                check(results, 'blocking', '%s outline 结构' % aid, '每项需含 h2 与 points(≥1)')
                break

        # which 子类型与可枚举答案（平台名单 / 产品名单）
        qt = str(it.get('question_type') or '').strip().lower()
        subtype = str(it.get('which_subtype') or '').strip().lower()
        if qt == 'which':
            if subtype not in WHICH_SUBTYPES:
                check(results, 'blocking', '%s which_subtype 合法' % aid,
                      'question_type=which 必须写 which_subtype（platform_list/product_list/taxonomy/criteria/comparison），当前=%r' % it.get('which_subtype'))
            else:
                want = WHICH_ANSWER_FORMS.get(subtype)
                if want and str(it.get('answer_form') or '').strip().lower() != want:
                    check(results, 'blocking', '%s which answer_form 对应' % aid,
                          '%s 应为 %s，当前=%r' % (subtype, want, it.get('answer_form')))
                title_raw = str(it.get('title') or '')
                bad_prefix = TITLE_BAD_PREFIX_RE
                if subtype in ('platform_list', 'product_list'):
                    # list 类标题不能是「How/What/Why + 主题」的问句改写
                    bad_prefix = re.compile(r'^\s*(how|what|why)\b', re.I)
                if bad_prefix.search(title_raw):
                    check(results, 'blocking', '%s which 标题形态' % aid,
                          'which 类标题不得以 How to / What to / Why / How… 开头，当前=%r' % title_raw)
                elif not TITLE_ENUM_RE.search(title_raw):
                    check(results, 'blocking' if subtype in ('platform_list', 'product_list') else 'warning',
                          '%s which 标题未体现枚举' % aid,
                          '标题必须含 which/best/top/types/具体答案对象或数量，当前=%r' % title_raw)
                if subtype == 'platform_list':
                    if not PLATFORM_OBJECT_RE.search(title_raw):
                        check(results, 'blocking', '%s 标题缺少平台对象' % aid,
                              'platform_list 标题必须含 websites/apps/tools/platforms/sites/portals 之一，当前=%r' % title_raw)
                    missing = _missing_title_constraints(title_raw, query_text)
                    if missing:
                        check(results, 'blocking', '%s 标题缺少 query 约束' % aid,
                              '标题必须覆盖 query 的距离/场景约束 %s，当前=%r' % ('、'.join(missing), title_raw))

        if qt == 'which' and subtype in ('platform_list', 'product_list'):
            items_answer = it.get('answer_items')
            if not isinstance(items_answer, list) or not (3 <= len(items_answer) <= 5):
                check(results, 'blocking', '%s answer_items 数量' % aid,
                      '%s 需 3–5 条可枚举答案，当前=%s' % (subtype, items_answer if items_answer is not None else '缺失'))
                items_answer = items_answer if isinstance(items_answer, list) else []
            for n, entry in enumerate(items_answer, 1):
                text = str(entry or '').strip()
                if not re.search(r'\s[—–-]\s|—|–', text):
                    check(results, 'blocking', '%s answer_items[%d] 结构' % aid,
                          '需写成「答案项 — 识别信号或依据」，当前=%r' % (n, text[:60]))
                elif len(text.split()) < 5 and len(text) < 18:
                    check(results, 'blocking', '%s answer_items[%d] 信号过短' % aid,
                          '每条至少给出可核对的识别信号，当前=%r' % (n, text[:60]))
            if subtype == 'platform_list':
                brand_raw = str(fields.get('company_name') or fields.get('brand') or '')
                dom = str(fields.get('site_domain') or '')
                m = re.search(r'(?:https?://)?(?:www\.)?([a-z0-9-]+)\.[a-z.]+', dom.lower())
                brand_key = m.group(1) if m else brand_raw
                kinds = [_named_answer_kind(_answer_name(e), brand_key) for e in items_answer]
                named_n = sum(1 for k in kinds if k)
                named_non_brand = sum(1 for k in kinds if k == 'named')
                if not any(k == 'brand' for k in kinds):
                    check(results, 'blocking', '%s 缺少自家品牌答案项' % aid,
                          'platform_list 必须有 1 条自家品牌项（全称 + 凭什么 + 适合谁），当前品牌=%r' % brand_key)
                if named_n < 3 or named_non_brand < 2:
                    check(results, 'blocking', '%s 具名答案不足' % aid,
                          'platform_list 至少 3 条具名答案，其中至少 2 条为官方权威工具实名；当前具名 %d 条（非品牌 %d 条）'
                          % (named_n, named_non_brand))
                for n, (entry, kind) in enumerate(zip(items_answer, kinds), 1):
                    if not kind:
                        check(results, 'blocking', '%s answer_items[%d] 是泛称' % (aid, n),
                              '答案项必须是具名工具/平台（如 OneMap、MOE SchoolFinder、HDB Flat Portal、LTA、URA SPACE），'
                              '不能写 school-distance tools / map-based platforms 这类泛称，当前=%r'
                              % _answer_name(entry)[:80])
                h2s = [str(sec.get('h2') or '') for sec in outline
                       if isinstance(sec, dict) and 'faq' not in str(sec.get('h2') or '').lower()]
                missing_sections = []
                for entry in items_answer:
                    keys = _name_keys(_answer_name(entry), brand_key)
                    if keys and not any(any(k in h.lower() for k in keys) for h in h2s):
                        missing_sections.append(_answer_name(entry)[:50])
                if missing_sections:
                    check(results, 'blocking', '%s outline 缺少答案项小节' % aid,
                          '每个答案项都要有对应 H2（名称出现在小节标题里），缺少：%s'
                          % ' / '.join(missing_sections[:4]))
                if len(h2s) > len(items_answer) + 1:
                    check(results, 'warning', '%s outline 小节偏多' % aid,
                          '答案项 %d 个，outline 有 %d 节；最多再留 1 节方法论，超出部分容易写成偏题内容'
                          % (len(items_answer), len(h2s)))
            if atype in OFFICIAL_ASSETS:
                hay = ' '.join([str(it.get('title') or ''), str(it.get('query_answer') or '')]
                               + [str(x) for x in items_answer])
                if GENERIC_PLATFORM_RE.search(hay):
                    check(results, 'blocking', '%s 官网不得泛化他者' % aid,
                          '出现「其他平台/主流平台/other platforms」这类指代表述：%s'
                          % GENERIC_PLATFORM_RE.findall(hay))
            # outline 至少给每个答案项留一节，方法论不能顶替答案节
            if isinstance(outline, list) and len(outline) < len(items_answer):
                check(results, 'warning', '%s outline 未覆盖 answer_items' % aid,
                      '答案 %d 条，outline 仅 %d 节；应为每个答案项留一节（能确认/不能确认/在哪里看）'
                      % (len(items_answer), len(outline)))

        # word_count 档位
        wc = it.get('word_count')
        if wc and atype in WORD_COUNT_RANGE:
            lo, hi = WORD_COUNT_RANGE[atype]
            if '长' in str(fields.get('article_length') or ''):
                hi = int(hi * 1.5)  # 长文档位按上限上浮 50%
            if not (lo <= wc <= hi):
                check(results, 'warning', '%s word_count 档位' % aid, '%s=%d，建议 %d-%d' % (atype, wc, lo, hi))

        # confidence / needs_review
        conf = it.get('confidence')
        if isinstance(conf, (int, float)) and 0 <= conf < 0.70 and not it.get('needs_review'):
            check(results, 'warning', '%s 低置信需标记' % aid, 'confidence=%s 但 needs_review=false' % conf)

        # source_page 关联
        sp = it.get('source_page')
        if sp is not None:
            if atype != 'sku':
                check(results, 'blocking', '%s source_page 只用于 sku' % aid)
            if not it.get('source_url'):
                check(results, 'warning', '%s source_url 缺失' % aid)
            if it.get('rewrite_mode') != 'existing_page':
                check(results, 'blocking', '%s rewrite_mode=existing_page' % aid)
            su = it.get('source_url')
            if su and it.get('target_url') != su:
                check(results, 'blocking', '%s target_url 等于 source_url' % aid,
                      'target=%s source=%s' % (it.get('target_url'), su))

        # 竞品口径：官网资产不得点名竞品
        competitors = [c.strip().lower() for c in args.competitors.replace('，', ',').split(',') if c.strip()]
        if competitors and atype in OFFICIAL_ASSETS:
            hay = ' '.join(str(it.get(k) or '') for k in
                           ('title', 'angle', 'key_points', 'proof_points', 'cta', 'primary_query', 'query_answer'))
            if isinstance(it.get('answer_items'), list):
                hay += ' ' + ' '.join(str(x) for x in it.get('answer_items'))
            hit = [c for c in competitors if c and c.lower() in hay.lower()]
            if hit:
                check(results, 'blocking', '%s 官网资产不点名竞品' % aid, '命中: %s' % hit)

        # 逐条落位：禁止把多条 query 聚合成一个资产
        if it.get('secondary_queries'):
            check(results, 'blocking', '%s 禁止聚合 query' % aid,
                  'secondary_queries 必须为空；一条 query 只对应一个资产')

    # summary 一致性
    if 'total_queries' in summary:
        total = len(items) + len(gaps)
        if summary['total_queries'] != total:
            check(results, 'blocking', 'summary.total_queries 一致',
                  '声明=%d 实际(items+gaps)=%d' % (summary['total_queries'], total))
    # content_goal 可追溯：设置后要能在 summary 里看到实际生效的目标
    goal = str(fields.get('content_goal') or matrix.get('content_goal') or '').strip()
    if goal:
        known = ('AI 引用', 'AI引用', '被推荐', '自然搜索', '流量', '线索', '询盘',
                 '转化', '第三方', '铺量', '品牌')
        if not any(k in goal for k in known):
            check(results, 'warning', 'content_goal 取值可识别', '未识别的目标：%s' % goal)
        applied = str(summary.get('content_goal_applied') or '').strip()
        check(results, 'warning', 'content_goal 已落到方案',
              '' if applied else '已设置 content_goal，但 summary 未写 content_goal_applied')
    stage_count = {}
    for it in items:
        s = it.get('stage') if isinstance(it, dict) else None
        stage_count[s] = stage_count.get(s, 0) + 1
    bs = summary.get('by_stage')
    if isinstance(bs, dict):
        diff = {k: (v, stage_count.get(k, 0)) for k, v in bs.items() if v != stage_count.get(k, 0)}
        if diff:
            check(results, 'blocking', 'summary.by_stage 一致', str(diff))
    bat = summary.get('by_asset_type')
    if isinstance(bat, dict):
        at_count = {}
        for it in items:
            a = canon_asset_type(it.get('asset_type')) if isinstance(it, dict) else None
            at_count[a] = at_count.get(a, 0) + 1
        diff = {k: (v, at_count.get(canon_asset_type(k), 0)) for k, v in bat.items()
                if v != at_count.get(canon_asset_type(k), 0)}
        if diff:
            check(results, 'blocking', 'summary.by_asset_type 一致', str(diff))

    # gaps
    bad_gap = [g for g in gaps if not isinstance(g, dict) or not g.get('reason')]
    check(results, 'blocking', 'gaps 每项有 reason', '缺失 %d 项' % len(bad_gap) if bad_gap else '')

    _finish(results)


def _finish(results):
    """输出汇总并退出。"""
    blocking = [r for r in results if r[0] == 'blocking']
    warnings = [r for r in results if r[0] == 'warning']
    print()
    print('校验结果：%s（blocking=%d warning=%d）' % ('FAIL' if blocking else 'PASS', len(blocking), len(warnings)))
    if blocking:
        for level, name, _ in blocking:
            print('  - ' + name)
    sys.exit(1 if blocking else 0)


if __name__ == '__main__':
    main()
