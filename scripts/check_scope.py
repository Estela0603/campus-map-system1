#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""改动范围检查（对应 AGENTS.md 规则 R1/R2）。
检查相对 HEAD 的改动文件是否都在白名单、是否触碰禁止区。
用法：
  python scripts/check_scope.py            # 检查工作区 + 未跟踪文件
  python scripts/check_scope.py --staged   # 只检查暂存区（提交前钩子用）
违规以非 0 状态退出并逐条打印原因。
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# R1 允许改动的白名单（精确路径或目录前缀）
ALLOW_FILES = {
    'index.html', 'CONTEXT.md', 'README.md', 'AGENTS.md',
}
ALLOW_DIRS = {'docs/', 'tests/', 'tools/', 'logs/'}
ALLOW_SUFFIX = ('.png',)
# R2 禁止改动（即使看起来像其它允许项也不行）
DENY_DIRS = {'scripts/', '.git/'}
DENY_FILES = {'.gitignore'}
# "纯 harness 提交"允许的文件：规则/脚本/说明。仅当本次改动全部落在此集合时，
# scripts/ 才放行（对应 R2：规则文件单独提交并写明理由）；混入功能文件则仍拦。
HARNESS_FILES = {'AGENTS.md', 'README.md'}
HARNESS_DIRS = {'scripts/'}


def git_diff_names(staged=False):
    args = ['git', '-C', ROOT, 'diff', '--name-only']
    if staged:
        args.append('--cached')
    out = subprocess.check_output(args, text=True, encoding='utf-8')
    changed = [line.strip() for line in out.splitlines() if line.strip()]
    # 未跟踪文件（仅工作区模式）
    if not staged:
        untracked = subprocess.check_output(
            ['git', '-C', ROOT, 'ls-files', '--others', '--exclude-standard'],
            text=True, encoding='utf-8')
        changed += [line.strip() for line in untracked.splitlines() if line.strip()]
    # 已跟踪文件的删除
    deleted = subprocess.check_output(
        ['git', '-C', ROOT, 'diff', '--name-only', '--diff-filter=D'],
        text=True, encoding='utf-8')
    changed += [line.strip() for line in deleted.splitlines() if line.strip()]
    return sorted(set(changed))


def is_harness_only(changed):
    """本次改动是否全部是 harness 文件（规则/脚本/说明）。"""
    for path in changed:
        p = path.replace('\\', '/').lstrip('./')
        if p in HARNESS_FILES:
            continue
        if any(p.startswith(d) for d in HARNESS_DIRS):
            continue
        return False
    return True


def judge(path, harness_only):
    p = path.replace('\\', '/').lstrip('./')
    if p in DENY_FILES:
        return '禁止文件(.gitignore)'
    if p.startswith('.git/'):
        return '禁止区(.git/)'
    if p.startswith('scripts/'):
        return None if harness_only else '禁止区(scripts/)：规则脚本须单独提交'
    if p in ALLOW_FILES:
        return None
    for d in ALLOW_DIRS:
        if p.startswith(d):
            return None
    if p.endswith(ALLOW_SUFFIX):
        return None
    return '不在 R1 白名单'


def main():
    staged = '--staged' in sys.argv
    changed = git_diff_names(staged)
    mode = '暂存区' if staged else '工作区'
    harness_only = is_harness_only(changed)
    print('SCOPE CHECK (%s) - 改动文件 %d 个%s' % (
        mode, len(changed), ' [纯 harness 基线]' if harness_only else ''))
    print('-' * 46)
    if not changed:
        print('无改动，放行。')
        return 0
    violations = []
    for path in changed:
        reason = judge(path, harness_only)
        flag = 'OK ' if reason is None else 'BAD'
        print('[%s] %s%s' % (flag, path, ('  <- ' + reason) if reason else ''))
        if reason:
            violations.append((path, reason))
    print('-' * 46)
    if violations:
        print('SCOPE RESULT: VIOLATION (%d 个文件越界)' % len(violations))
        print('原因：改动超出 AGENTS.md R1 白名单或触碰 R2 禁止区。')
        return 1
    print('SCOPE RESULT: PASS (全部在允许范围)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
