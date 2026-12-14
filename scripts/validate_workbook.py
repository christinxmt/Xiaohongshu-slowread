#!/usr/bin/env python3
"""Validate a slow-read workbook before delivery.

Usage: python3 validate_workbook.py --file 账号_慢读_40篇.xlsx [--expect-notes 40]

Checks: sheet names & headers, 笔记id 格式与去重, 正文非空且非摘要, 链接不带 token,
评论层级合法且都挂在已有笔记上, 每篇至少 1 行评论, 「进度」行里的「已采 N 篇」与实际篇数一致.
"""
import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import (CAVEAT_HEADERS, COMMENT_HEADERS, NOTE_HEADERS, PROGRESS_RE,  # noqa: E402
                     SHEETS, clean, comment_problems, note_problems, openpyxl, parse_count)


def main():
    ap = argparse.ArgumentParser(description='Validate a slow-read workbook')
    ap.add_argument('--file', required=True)
    ap.add_argument('--expect-notes', type=int, default=None)
    args = ap.parse_args()

    wb = openpyxl.load_workbook(args.file, read_only=True, data_only=True)
    errors, warns = [], []

    if wb.sheetnames != SHEETS:
        errors.append('工作表 = %s，应为 %s' % (wb.sheetnames, SHEETS))

    def rows(sheet):
        if sheet not in wb.sheetnames:
            return None, []
        it = wb[sheet].iter_rows(values_only=True)
        head = [clean(c) for c in next(it, [])]
        return head, [[clean(c) for c in r] for r in it if any(c not in (None, '') for c in r)]

    for sheet, expected in zip(SHEETS, (NOTE_HEADERS, COMMENT_HEADERS, CAVEAT_HEADERS)):
        head, _ = rows(sheet)
        if head is not None and head != expected:
            errors.append('%s 列头不符: %s' % (sheet, head))
    _, notes = rows('笔记')
    _, comments = rows('评论')
    _, caveats = rows('口径与观察')
    wb.close()

    ids = [r[0].strip() for r in notes]
    dup = [k for k, v in collections.Counter(ids).items() if v > 1]
    if dup:
        errors.append('笔记id 重复: %s' % dup[:5])
    for r in notes:
        for p in note_problems(r):
            errors.append('笔记 %s: %s' % (r[0], p))
    id_set = set(ids)
    for i, c in enumerate(comments):
        for p in comment_problems(c, id_set):
            errors.append('评论第 %d 行: %s' % (i + 2, p))
    if args.expect_notes is not None and len(notes) != args.expect_notes:
        errors.append('笔记 %d 篇 != 预期 %d' % (len(notes), args.expect_notes))

    covered = {c[0].strip() for c in comments}
    uncovered = [i for i in ids if i not in covered]
    if uncovered:
        errors.append('没有任何评论行的笔记: %s' % uncovered[:5])

    for cat, text in caveats:
        if cat.strip() == '进度':
            m = PROGRESS_RE.search(text)
            if m and int(m.group(1)) != len(notes):
                errors.append('「进度」行写已采 %s 篇，实际 %d 篇（口径行未更新）' % (m.group(1), len(notes)))
    for key in ('{note_count}', '{official_total}', '{table_rows}', '{real_comments}', '{total_count}', '{remaining}'):
        if any(key in t for _, t in caveats):
            errors.append('口径表残留未渲染占位符 %s' % key)

    counts = [parse_count(r[6]) for r in notes]
    unparsed = [r[0] for r, n in zip(notes, counts) if n is None and r[6].strip()]
    if unparsed:
        warns.append('评论数无法解析: %s' % unparsed[:5])
    levels = collections.Counter(c[2] for c in comments)

    print('工作表: %s' % ', '.join(SHEETS))
    print('笔记 %d 行 | 去重 %d | 正文非空 %d' % (len(notes), len(id_set), sum(1 for r in notes if r[7].strip())))
    print('评论 %d 行 | 层级 %s | 覆盖笔记 %d' % (len(comments), dict(levels), len(covered & id_set)))
    print('口径 %d 行 | 官方评论数合计 %d' % (len(caveats), sum(n for n in counts if n is not None)))
    for w in warns:
        print('WARN: %s' % w)
    if errors:
        for e in errors[:30]:
            print('FAIL: %s' % e, file=sys.stderr)
        if len(errors) > 30:
            print('FAIL: ……另有 %d 条' % (len(errors) - 30), file=sys.stderr)
        sys.exit(1)
    print('OK: 全部校验通过')


if __name__ == '__main__':
    main()
