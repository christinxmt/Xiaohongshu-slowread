#!/usr/bin/env python3
"""Assemble a batch JSON from per-note pending_seqNN.json files.

Usage:
  python3 make_batch.py --dir <交付目录> --start 61 --end 65 --out batch_65.json \
      [--first --account 四季合合 --scope "主页前 100 条" --date 2026-12-08] \
      [--observation "本批评论区基调……（附原话）"]

pending_seqNN.json 结构：{"seq": 61, "note": [10 列], "comments": [[9 列], ...]}
  未采全时额外写 "status": "partial", "missing": ["话题行", "评论区"]，本脚本会拒绝打包。
--first   仅首版使用：把 assets/first-caveats.json 的完整口径行放进 caveats_append。
--observation  写入 caveats_set["观察"]，覆盖唯一的「观察」行。
「进度」行是带占位符的模板，由 build_workbook.py 每版自动重算，无需每批手写。
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = os.path.join(HERE, '..', 'assets', 'first-caveats.json')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dir', default='.', help='pending_seqNN.json 所在目录')
    ap.add_argument('--start', type=int, required=True)
    ap.add_argument('--end', type=int, required=True)
    ap.add_argument('--out', required=True)
    ap.add_argument('--first', action='store_true')
    ap.add_argument('--account', default='')
    ap.add_argument('--scope', default='')
    ap.add_argument('--date', default='')
    ap.add_argument('--observation', default='')
    a = ap.parse_args()

    notes, comments, problems = [], [], []
    for seq in range(a.start, a.end + 1):
        p = os.path.join(a.dir, 'pending_seq%02d.json' % seq)
        if not os.path.exists(p):
            problems.append('缺少 %s' % os.path.basename(p))
            continue
        with open(p, encoding='utf-8') as f:
            d = json.load(f)
        if d.get('status') == 'partial':
            problems.append('seq%d 为 partial（缺 %s），先补采' % (seq, '、'.join(d.get('missing', [])) or '未注明'))
            continue
        if not d.get('comments'):
            problems.append('seq%d 没有任何评论行（至少录 1 条可见评论）' % seq)
        notes.append(d['note'])
        comments.extend(d.get('comments', []))
    if problems:
        raise SystemExit('无法打包：\n  ' + '\n  '.join(problems))

    batch = {'notes': notes, 'comments': comments}
    if a.first:
        with open(FIRST, encoding='utf-8') as f:
            rows = json.load(f)['rows']
        subst = {'{account}': a.account or '未注明账号', '{scope}': a.scope or '主页笔记',
                 '{date}': a.date or '未注明日期'}
        out = []
        for cat, text in rows:
            if cat == '观察' and a.observation:
                text = a.observation
            for k, v in subst.items():
                text = text.replace(k, v)
            out.append([cat, text])
        batch['caveats_append'] = out
    if a.observation and not a.first:
        batch['caveats_set'] = {'观察': a.observation}
    with open(a.out, 'w', encoding='utf-8') as f:
        json.dump(batch, f, ensure_ascii=False, indent=2)
    print('BATCH %s: %d 篇, %d 行评论' % (a.out, len(notes), len(comments)))


if __name__ == '__main__':
    main()
