"""Shared constants and helpers for xhs-slow-read scripts."""
import re
import sys

try:
    import openpyxl  # noqa: F401
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, '-m', 'pip', 'install', '--quiet', 'openpyxl>=3.1.0'])
    import openpyxl  # noqa: F401

NOTE_HEADERS = ['笔记id', '标题', '发布时间（页面显示）', '属地', '点赞', '收藏', '评论数',
                '正文全文', '话题', '笔记链接']
COMMENT_HEADERS = ['笔记id', '笔记标题', '层级', '用户名', '评论内容',
                   '时间（页面显示）', '属地', '点赞', '回复数']
CAVEAT_HEADERS = ['类别', '说明']
SHEETS = ['笔记', '评论', '口径与观察']
LEVELS = {'一级', '楼中楼', '折叠提示'}

NOTE_ID_RE = re.compile(r'^[0-9a-f]{24}$')
LINK_PREFIX = 'https://www.xiaohongshu.com/explore/'
ILLEGAL = re.compile(r'[\000-\010]|[\013-\014]|[\016-\037]')
SUMMARY_HINT = re.compile(r'^\s*(内容要点|要点|摘要|概括|总结)[:：]')
PROGRESS_RE = re.compile(r'已采\s*(\d+)\s*篇')


def clean(v):
    if v is None:
        return ''
    if not isinstance(v, str):
        v = str(v)
    return ILLEGAL.sub('', v)


def parse_count(v):
    """Parse 小红书 count text. '1.2万' -> 12000, '10+' -> 10, '' -> None."""
    s = clean(v).strip().replace(',', '').replace('+', '')
    if not s:
        return None
    try:
        if s.endswith('万'):
            return int(round(float(s[:-1]) * 10000))
        if s.endswith('亿'):
            return int(round(float(s[:-1]) * 100000000))
        return int(float(s))
    except ValueError:
        return None


def note_problems(row):
    """Return a list of problems for a single 笔记 row (10 columns)."""
    probs = []
    nid = clean(row[0]).strip()
    if not NOTE_ID_RE.match(nid):
        probs.append('笔记id 不是 24 位十六进制: %r' % nid)
    if not clean(row[7]).strip():
        probs.append('正文全文为空')
    elif SUMMARY_HINT.match(clean(row[7])):
        probs.append('正文全文疑似摘要（以「要点/摘要/概括」开头）')
    link = clean(row[9]).strip()
    if link != LINK_PREFIX + nid:
        probs.append('笔记链接必须是不带参数的 %s<笔记id>，实际 %r' % (LINK_PREFIX, link))
    if 'xsec_token' in ''.join(clean(c) for c in row):
        probs.append('行内出现 xsec_token')
    return probs


def comment_problems(row, note_ids):
    probs = []
    if clean(row[0]).strip() not in note_ids:
        probs.append('评论的笔记id 不在笔记表中: %r' % row[0])
    if clean(row[2]).strip() not in LEVELS:
        probs.append('层级必须是 一级/楼中楼/折叠提示，实际 %r' % row[2])
    return probs
