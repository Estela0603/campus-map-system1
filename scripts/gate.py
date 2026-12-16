#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""质量门禁：一条命令跑完全部检查（对应 AGENTS.md 规则 R4）。
用法：python scripts/gate.py
串联：G1 改动范围 -> G2 冒烟测试 -> G3 契约测试 -> G4 密钥扫描。
任一失败即以非 0 状态退出。不得通过改本脚本或删检查项使其通过。
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable


def run(name, cmd):
    print('\n===== %s =====' % name)
    r = subprocess.run(cmd, cwd=ROOT, text=True, encoding='utf-8',
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    print(r.stdout.rstrip())
    ok = (r.returncode == 0)
    print('%s: %s (exit=%d)' % (name, 'PASS' if ok else 'FAIL', r.returncode))
    return ok


def g4_secret_scan():
    """扫描所有纳入 git 的文本文件，查密钥/口令迹象。"""
    print('\n===== G4 密钥扫描 =====')
    files = subprocess.check_output(['git', '-C', ROOT, 'ls-files'],
                                    text=True, encoding='utf-8').splitlines()
    patterns = [
        (r'sk-[A-Za-z0-9]{16,}', 'sk- 令牌'),
        (r'(?i)(api[_-]?key|password|口令)\s*[:=]\s*["\'][^"\'\n]{6,}', '密钥/口令赋值'),
    ]
    text_ext = ('.md', '.py', '.html', '.json', '.js', '.txt', '.gitignore', '')
    hits = []
    for f in files:
        if not f.endswith(text_ext):
            continue
        path = os.path.join(ROOT, f)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding='utf-8') as fh:
                for i, line in enumerate(fh, 1):
                    for pat, label in patterns:
                        if re.search(pat, line):
                            hits.append('%s:%d (%s)' % (f, i, label))
        except UnicodeDecodeError:
            continue
    if hits:
        for h in hits:
            print('[HIT] %s' % h)
        print('G4: FAIL (发现 %d 处疑似密钥/口令)' % len(hits))
        return False
    print('扫描 %d 个纳入文件，无密钥/口令命中。' % len(files))
    print('G4: PASS')
    return True


def main():
    print('QUALITY GATE - 校园课程地图导览系统')
    print('命令: python scripts/gate.py')
    results = []
    results.append(('G1 改动范围', run('G1 改动范围', [PY, 'scripts/check_scope.py'])))
    results.append(('G2 冒烟测试', run('G2 冒烟测试 - 12 项', [PY, 'tests/smoke_test.py'])))
    results.append(('G3 契约测试', run('G3 契约测试 - 6 项', [PY, 'tests/contract_test.py'])))
    results.append(('G4 密钥扫描', g4_secret_scan()))
    print('\n' + '=' * 46)
    failed = [n for n, ok in results if not ok]
    for n, ok in results:
        print('%-12s %s' % (n, 'PASS' if ok else 'FAIL'))
    print('=' * 46)
    if failed:
        print('GATE RESULT: FAIL -> %s' % ', '.join(failed))
        print('请按失败信息修改后重跑；不得修改门禁脚本或删除检查项。')
        return 1
    print('GATE RESULT: PASS (G1+G2+G3+G4 全部通过)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
