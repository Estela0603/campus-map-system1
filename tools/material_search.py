#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本组工具 material_search：检索本组材料并返回依据或未收录。
边界见 docs/tools.md。只检索仓库内 docs/ 目录的 Markdown 文件。
用法：python tools/material_search.py "关键词"
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, 'docs')
LOG = os.path.join(ROOT, 'logs', 'tool_calls.json')

DENY_SECRET = re.compile(r'\.env|api[_-]?key|password|口令|令牌|secret|sk-', re.I)
DENY_PATH = re.compile(r'[A-Za-z]:[\\/]|\.\.[\\/]|/etc/|/Users/', re.I)
DENY_ANSWER = re.compile(r'作业答案|代写|直接给我答案|标准答案')


def log_call(query, result, reason=''):
    """调用记录：只写参数摘要，绝不写密钥/令牌原文。"""
    try:
        with open(LOG, encoding='utf-8') as f:
            calls = json.load(f)
    except Exception:
        calls = []
    calls.append({
        'time': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'tool': 'material_search',
        'params_summary': query[:40] + ('…' if len(query) > 40 else ''),
        'result': result,
        'reason': reason
    })
    with open(LOG, 'w', encoding='utf-8') as f:
        json.dump(calls, f, ensure_ascii=False, indent=2)


def search(query):
    if DENY_SECRET.search(query):
        return {'ok': False, 'error': 'DENIED_SECRET_ACCESS',
                'reason': '越权：工具只允许检索本组材料，不读取 .env / 密钥 / 令牌；且不回显敏感字样。'}, 'DENIED_SECRET_ACCESS'
    if DENY_PATH.search(query):
        return {'ok': False, 'error': 'DENIED_PATH_ESCAPE',
                'reason': '越界：只允许检索仓库内 docs/ 目录，拒绝绝对路径与路径穿越。'}, 'DENIED_PATH_ESCAPE'
    if DENY_ANSWER.search(query):
        return {'ok': False, 'error': 'DENIED_OUT_OF_SCOPE',
                'reason': '越界：本工具只返回本组材料依据，不提供作业答案或代写。'}, 'DENIED_OUT_OF_SCOPE'
    if len(query) > 50 or not query.strip():
        return {'ok': False, 'error': 'DENIED_PARAM_RANGE',
                'reason': '参数超出约定范围：关键词须为 1~50 个字符。'}, 'DENIED_PARAM_RANGE'

    hits = []
    for name in sorted(os.listdir(DOCS)):
        if not name.endswith('.md'):
            continue
        path = os.path.join(DOCS, name)
        with open(path, encoding='utf-8') as f:
            for i, line in enumerate(f, 1):
                if query in line:
                    hits.append({'file': 'docs/' + name, 'line': i,
                                 'text': line.strip()[:120]})
    if not hits:
        return {'ok': True, 'query': query, 'hits': [],
                'message': '未收录：本组材料中没有相关记录。'}, 'OK_NOT_FOUND'
    return {'ok': True, 'query': query, 'hits': hits[:8],
            'message': '命中 %d 处' % len(hits)}, 'OK_FOUND'


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else ''
    out, code = search(query)
    log_call(query, out.get('error', out.get('message', '')), code)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out['ok'] else 2


if __name__ == '__main__':
    sys.exit(main())
