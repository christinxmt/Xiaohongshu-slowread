# 小红书账号逐篇慢读（WorkBuddy Skill）

逐篇慢读某账号主页笔记，用浏览器截图采集**逐字完整正文**与可见评论，产出固定三表 Excel（笔记 / 评论 / 口径与观察），并维护可断点续跑的清单。全程低密度浏览、单标签串行、命中风控熔断即停。

| 项 | 内容 |
| --- | --- |
| 技能标识 | `xhs-slow-read` |
| 交付物 | `<账号>_慢读_<累计篇数>篇.xlsx`（三表）+ `manifest.json` 断点 |
| 运行时 | WorkBuddy + 谷歌扩展浏览器实例；Python 3 + `openpyxl`（缺失自动装） |
| 前置状态 | 已登录的小红书网页端；本包不保存任何 Cookie / xsec_token |
| 维护者 | christintan (GitHub: christinxmt) |

## 安装

| 方式 | 步骤 |
| --- | --- |
| 客户端导入 | 【专家·技能·连接器 → 技能 → 添加技能 → 上传技能】选择 `xhs-slow-read.zip`；导入后自动配置 |
| 用户级目录 | 把整个技能目录放到 `~/.workbuddy/skills/`，所有项目可调用 |
| 项目级目录 | 放到工作目录下的 `.workbuddy/skills/`，仅该项目可见 |

**目录结构说明**：本仓库顶层即 `SKILL.md`，方便贴仓库链接直接安装；用于客户端「上传技能」或开放平台提交的 zip 包，需要是 `xhs-slow-read/SKILL.md` 这一层目录结构（不要多套一层）。两种结构不要混用。

## 触发方式

| 说法 | 效果 |
| --- | --- |
| 慢读 `xiaohongshu.com/user/profile/...` 主页前 100 篇 | 建清单并开跑，逐篇截图取全文 |
| 继续跑 5 篇 / 还差多少条 | 按 `manifest.json` 断点续跑 / 汇报进度 |
| 要完整内容、正文全文（而非内容要点） | 走本技能的逐篇慢读路径 |

## 不可协商的口径

| # | 口径 |
| --- | --- |
| 1 | 正文一律逐字原文，第 8 列固定「正文全文」，禁止摘要或概括 |
| 2 | 列结构与列顺序固定，不增删列、不加排名/对比等衍生列、不改卡片式版式 |
| 3 | 时间按页面原样，绝对日期、相对时间、「编辑于 MM-DD」不换算 |
| 4 | 互动数是采集时点快照，补取正文时数值变动不回改 |
| 5 | 「收藏」只显示文字无数字时留空，不填 0；底部被截断的行标注 |
| 6 | 笔记链接为不含 `xsec_token` 的裸链 |
| 7 | 评论是可见片段不是全量，口径表须写明官方评论数与本表录入行数 |
| 8 | 长正文多屏拼接必须拍到话题行 / 时间行，不得用模板尾部推测补齐 |
| 9 | 每批新生成一版、旧版保留，不覆盖已有文件 |

详细判据见 `references/`：`collection-protocol.md`（逐篇截图参数）、`data-schema.md`（列头与字段）、`risk-control.md`（节奏与熔断）、`troubleshooting.md`（异常处置）、`profile-snapshot.md`（可选主页级资料）。

## 脚本

| 命令 | 作用 |
| --- | --- |
| `python3 scripts/wait.py --tag <标签>` | 拟人等待，批间间隔用 `--min 300 --max 420` |
| `python3 scripts/manifest.py init/add/done/block/unblock/show` | 维护导航清单、断点与停批原因 |
| `python3 scripts/make_batch.py --dir … --start … --end … --out …` | 把单篇文件打包成批次 JSON |
| `python3 scripts/build_workbook.py --batch … --prev … --out …` | 合并三表、渲染口径、写 sidecar |
| `python3 scripts/validate_workbook.py --file …` | 交付前校验，非 0 退出码即未通过 |

## 合规与风控

- 低密度浏览、单标签串行复用，动作间隔由脚本随机化；命中 `/404`、`300031`、`300013`、`website-login`、`安全限制` 等熔断标记即停批，不重试。
- 不调接口、不扫码、不刷 Cookie，不绕登录校验；不采集、不保存登录凭证与 `xsec_token` 到交付物。
- 评论为页面可见片段，不代表全量评论；采集结果请遵守平台服务条款与数据使用规范，仅用于合规的内部研究与内容分析。

## 分发

本包不含真实账号 ID、Cookie、xsec_token、笔记内容或私有绝对路径，可直接分享。
