# MD 预览清单（leo-md-preview-20261224）

触发词：「预览清单」「MD 预览」「清单预览」。用户想看 Obsidian 库内清单类 MD（汇总/清单文件）时，启动本地预览服务并在回复中给出 URL。

## 文件位置

- 服务目录：`D:\同步文件小新20260627\东泰DSH20261212\LEO DT 工作台 20261215\md预览演示\`
- `server.py`（Python 标准库，零依赖）、`start.html`（单文件页面）、`启动.bat`（不开 DSH 时的备用入口）
- 库根常量 `LIB`、清单文件夹常量 `FOLDER`、端口 `8973` 均在 server.py 顶部，改库位置/换文件夹改这里

## 启动步骤（agent 执行）

1. 先探端口：`Invoke-WebRequest http://127.0.0.1:8973/ -UseBasicParsing -TimeoutSec 2` —— 已通则直接回 URL，不要重复起服务。
2. 未通则后台起服务（job，MD_NO_BROWSER=1 不弹浏览器）：
   `& 'C:\Users\Jerry Smith\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe' 'D:\同步文件小新20260627\东泰DSH20261212\LEO DT 工作台 20261215\md预览演示\server.py'`
3. 验证两个端点：`/folder.json` 返回 200 且条目数 > 0；`/index.json` 返回 200。
4. 回用户：打开 http://127.0.0.1:8973 ，选择页自动列出清单文件夹内所有 md（按文件名过滤只留含「清单」的）。

## 停止

job_kill 对应 job；用户自己启动时关命令行窗口即可（服务随窗口关闭）。

## 原理（维护用）

- 页面结构（2026-12-24 改版）：顶部=清单标签栏（自动列清单文件夹内 md，按文件名过滤含「清单」的；标签缩略显示——去尾部日期、>10 字截断加 …，当前打开的标签显示全称，悬停 helpText 看全称）+ 返回按钮 + 刷新按钮 + 「☰ 目录」隐藏开关；右侧=常驻目录面板（半透明毛玻璃背景 rgba(255,255,255,.72)；当前文档 h1-h4，点击滚动定位，滚动时高亮当前章节；可手动隐藏，状态存 sessionStorage `mdtoc`）；main 区全宽渲染（max-width: none，隐藏目录后信息展示最宽）。
- 页面每次现读 MD 原文（`/md/<库内相对路径>`），「⟳ 刷新」按钮 = location.reload() 重读——不存在快照过期问题；文件夹新增 md 刷新即见。
- 双链解析：启动拉 `/index.json`（全库文件名→路径索引），渲染时 `[[...]]` 查表生成可点链接，目标页同样实时读取；库内找不到的链接标红不可点。
- 切换记忆：切文档/切标签前把当前滚动位置存 sessionStorage（key `mdpos`，按文档路径分桶），切回恢复；`mdcur` 记住最后打开的文档，刷新后回到它。history.pushState 记本页跳转次数，「← 返回」只在有本页历史时可用。
- `/folder.json` 列清单文件夹（默认 `数据库 资料库清单20261221`，支持 `?folder=<库内相对路径>` 换目录，路径越界返回 404）。
- 渲染覆盖：标题/表格/引用/列表/加粗/行内代码/`<br>`——够清单用，不追求全 markdown。

## 约束

- 端口 8973 固定；被占先 job_kill 旧进程再重试。
- 服务只读库（`/md/` 有路径穿越防护），不会写 Obsidian 库。
- 未开启 DSH 的日常入口：`启动.bat` 双击。

## 实战教训（2026-12-24，两次翻车）

- **start.html 不能双击打开**：file:// 下浏览器禁 fetch，页面卡在「加载中…」看似空白。页面已加 file:// 检测直接给指引；用户报「空白」先查地址栏是不是 file:// 开头。
- **bat 文件必须纯 ASCII**：UTF-8 中文注释/echo 在 cmd 按 GBK 解析会碎成乱码命令（`'端口' is not recognized`）。bat 里永远不写中文。
- **`where python` 会命中 WindowsApps 假 stub**：选 python 优先用 DSH runtime 绝对路径，别信 PATH 顺序。
- **测用户路径≠测端点**：HTTP 200 不代表双击 bat 能起；bat 修完要 `cmd /c bat` 实测再起验证。
- **agent 重启服务别用 `Start-Process -ArgumentList` 裸传路径**：路径含空格（`LEO DT 工作台 20261215`）会被拆成两半，python 报 `can't open file 'D:\...\LEO'`。要么 `-ArgumentList "`"$script`""`（内层引号），要么 workdir 设到服务目录后传相对名 `server.py`。
