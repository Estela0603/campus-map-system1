#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""契约测试：依据 docs/contract.md 的机器可读约定生成校验，
检查字段齐全、类型正确、失败种类在约定之内；不依据 index.html 实现编写。
用法：python tests/contract_test.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTRACT = os.path.join(ROOT, 'docs', 'contract.md')

results = []


def check(name, cond, detail=''):
    ok = bool(cond)
    results.append(ok)
    print(('[PASS] ' if ok else '[FAIL] ') + name + ((' | ' + detail) if detail else ''))
    return ok


def load_contract():
    with open(CONTRACT, encoding='utf-8') as f:
        text = f.read()
    m = re.search(r'```json\s*(.*?)\s*```', text, re.S)
    if not m:
        raise RuntimeError('docs/contract.md 中找不到 json 约定块')
    return json.loads(m.group(1))


def validate(payload, contract):
    """仅依据契约文件校验请求体，返回错误码或 None。"""
    fields = contract['fields']
    for name, rule in fields.items():
        if rule.get('required') and (name not in payload or payload[name] in ('', None, [])):
            return 'ERR_MISSING_FIELD'
    for name, value in payload.items():
        if name not in fields:
            continue
        typ = fields[name]['type']
        if typ == 'string' and not isinstance(value, str):
            return 'ERR_MISSING_FIELD'
        if typ == 'array<int>':
            if not isinstance(value, list) or not all(isinstance(x, int) for x in value):
                return 'ERR_PERIOD_INVALID'
            lo, hi = fields[name].get('min'), fields[name].get('max')
            if any((lo is not None and x < lo) or (hi is not None and x > hi) for x in value):
                return 'ERR_PERIOD_INVALID'
        if fields[name].get('pattern') == 'YYYY-MM-DD':
            if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(value)):
                return 'ERR_MISSING_FIELD'
    if 'periods' in fields:
        lo, hi = fields['periods'].get('min'), fields['periods'].get('max')
        ps = payload.get('periods')
        if isinstance(ps, list) and ps and any(x < lo or x > hi for x in ps):
            return 'ERR_PERIOD_INVALID'
    return None


def main():
    contract = load_contract()
    fields = contract['fields']
    allowed = set(contract['errors'])
    print('CONTRACT TEST - submitLeave (依据 docs/contract.md)')
    print('-' * 52)
    print('约定字段: %s' % ', '.join(fields.keys()))
    print('约定错误码: %s' % ', '.join(sorted(allowed)))

    valid = {'teacher': '张老师', 'courseId': 'xabc123', 'date': '2026-12-10',
             'periods': [3, 4], 'reason': '身体不适需就诊'}

    # 字段齐全：合法请求必须全部字段齐备
    check('C1 合法请求字段齐全', set(valid.keys()) == set(fields.keys()),
          '请求=%d 字段, 约定=%d 字段' % (len(valid), len(fields)))

    # 类型正确：合法请求应通过校验
    check('C2 合法请求类型正确并通过', validate(valid, contract) is None)

    # 失败种类在约定之内
    missing = dict(valid)
    missing.pop('courseId', None)
    e1 = validate(missing, contract)
    check('C3 缺字段 -> ERR_MISSING_FIELD', e1 == 'ERR_MISSING_FIELD' and e1 in allowed, '实际=%s' % e1)

    bad_period = dict(valid)
    bad_period['periods'] = [13]
    e2 = validate(bad_period, contract)
    check('C4 节次超范围 -> ERR_PERIOD_INVALID', e2 == 'ERR_PERIOD_INVALID' and e2 in allowed, '实际=%s' % e2)

    bad_date = dict(valid)
    bad_date['date'] = '12/10/2026'
    e3 = validate(bad_date, contract)
    check('C5 日期格式错误 -> ERR_MISSING_FIELD', e3 == 'ERR_MISSING_FIELD' and e3 in allowed, '实际=%s' % e3)

    unknown = 'ERR_SOMETHING_NEW'
    check('C6 约定外错误码不被接受', unknown not in allowed)

    passed = sum(results)
    total = len(results)
    print('-' * 52)
    print('CONTRACT RESULT: %s (%d/%d passed)' % ('PASS' if all(results) else 'FAIL', passed, total))
    return 0 if all(results) else 1


if __name__ == '__main__':
    sys.exit(main())
