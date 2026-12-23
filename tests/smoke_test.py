#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""冒烟测试：主路径 + 失败路径。
只读 index.html，通过提取真实数据与检查关键结构来判定，不修改任何文件。
用法：python tests/smoke_test.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HTML = os.path.join(ROOT, 'index.html')

results = []


def check(name, cond, detail=''):
    ok = bool(cond)
    results.append(ok)
    print(('[PASS] ' if ok else '[FAIL] ') + name + ((' | ' + detail) if detail else ''))
    return ok


def read_html():
    with open(HTML, encoding='utf-8') as f:
        return f.read()


def norm(key):
    return re.sub(r'[\s\-—_·./\\()（）【】\[\]]', '', str(key or '').lower())


def fake_find_building(key, buildings, aliases=None):
    """复刻 index.html 中 findBuilding() 的匹配规则，用于校验失败/成功路径。"""
    k = norm(key)
    if not k:
        return None
    aliases = aliases or {}
    # 0. 别名先解析（羽毛球馆 / 操场 → D2 等）
    if k in aliases:
        wanted = norm(aliases[k])
        for b in buildings:
            if norm(b.get('id', '')) == wanted:
                return b
    for b in buildings:
        pool = [b.get('id', ''), b.get('short', ''), b.get('name', ''), b.get('sub', '')]
        if any(norm(x) == k for x in pool if x):
            return b
    for b in buildings:
        id_, short = norm(b.get('id', '')), norm(b.get('short', ''))
        name, sub = norm(b.get('name', '')), norm(b.get('sub', ''))
        # 类别包含输入时要求关键词至少 2 字，避免输入单字「教」命中所有教学楼
        if ((id_ and id_ in k) or (short and short in k) or
                (name and name in k) or (sub and sub in k) or
                (name and len(k) >= 2 and k in name) or
                (sub and len(k) >= 2 and k in sub)):
            return b
    return None


def extract_aliases(text):
    """从 index.html 的 BUILDING_ALIASES 提取别名表，避免测试与产品约定脱节。"""
    chunk = text.split('var BUILDING_ALIASES = {', 1)[-1].split('};', 1)[0]
    return dict(re.findall(r"'([^']+)':'([^']+)'", chunk))


def extract_buildings(text):
    """从 DEFAULT_BUILDINGS 里提取 id/short/name/sub。"""
    chunk = text.split('var DEFAULT_BUILDINGS = [', 1)[-1].split('];', 1)[0]
    ids = re.findall(r"id:'([^']+)'", chunk)
    shorts = re.findall(r"short:'([^']+)'", chunk)
    names = re.findall(r"name:'([^']+)'", chunk)
    subs = re.findall(r"sub:'([^']+)'", chunk)
    n = min(len(ids), len(shorts), len(names), len(subs))
    return [dict(id=ids[i], short=shorts[i], name=names[i], sub=subs[i]) for i in range(n)]


def main():
    text = read_html()
    aliases = extract_aliases(text)
    print('SMOKE TEST - 校园课程地图导览系统')
    print('-' * 46)

    # ---- 主路径 ----
    check('T1 角色入口存在', 'data-role="student"' in text and 'data-role="teacher"' in text)
    check('T2 地图建筑层与渲染函数', 'id="buildings-layer"' in text and 'function renderBuildings()' in text)
    check('T3 悬浮课程卡渲染函数', 'function renderFloatCards()' in text and "className = 'fstack'" in text)
    buildings = extract_buildings(text)
    check('T4 建筑数据齐全（>=20 栋）', len(buildings) >= 20, '提取到 %d 栋' % len(buildings))
    check('T5 C5 公共教学楼可匹配', fake_find_building('C5', buildings, aliases) is not None)

    m = re.search(r"name:'体育俱乐部1'[^\n]*building:'([^']+)'", text)
    pe_building = m.group(1) if m else None
    check('T6 体育课教学楼=D2（主路径悬浮）', pe_building == 'D2', '实际=%s' % pe_building)
    check('T7 请假提交入口与提示', 'id="leave-form"' in text and '请选择关联课程' in text)
    check('T8 教师审批入口', 'function renderApproval()' in text and 'data-act="approve"' in text)
    # 全表扫描：示例课表每门课的 building 都能在别名表或建筑表解析到（第6次报告下一步）
    sample_chunk = text.split('function sampleCourses()', 1)[-1].split('/* 课程名更正', 1)[0]
    sample_blds = re.findall(r"building:'([^']+)'", sample_chunk)
    unresolved = [b for b in sample_blds if fake_find_building(b, buildings, aliases) is None]
    check('T9 示例课表全部 building 可解析',
          len(sample_blds) > 0 and not unresolved,
          '共 %d 门课, 未解析=%s' % (len(sample_blds), ','.join(unresolved) if unresolved else '无'))

    # ---- 失败路径 ----
    check('F1 找不到教学楼的提示存在', '未在地图中找到' in text)
    check('F2 空节次被拦截', '请选择请假节次' in text and 'function selectedPeriods()' in text)
    check('F3 不存在的大楼匹配不到建筑', fake_find_building('不存在的大楼', buildings, aliases) is None)
    check('F4 假实现降级文字存在', '已用本地规则润色' in text)

    passed = sum(results)
    total = len(results)
    print('-' * 46)
    print('SMOKE RESULT: %s (%d/%d passed)' % ('PASS' if all(results) else 'FAIL', passed, total))
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
