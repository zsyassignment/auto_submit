# auto_submit

一个基于 `FastMCP` + `Playwright` 的自动提交小工具，面向华为软件精英挑战赛提交页使用。它把常见动作封装成 MCP tools / resources，适合在本地调参时快速完成这几件事：

- 把单个源码文件打包成可上传的 `.zip`
- 自动上传到比赛提交页
- 轮询最新提交，直到拿到最终分数
- 作为 MCP server 被 AI 客户端或 `fastmcp` CLI 调用

当前版本把提交页写死为：

```text
https://developer.huaweicloud.com/competition/advance/1300000240/submission
```

如果你要迁移到别的比赛页面，修改 [server.py](/home/user/Desktop/code/zsy/codecraft-official/auto_submit/server.py) 里的 `SUBMISSION_URL` 即可。

## 目录结构

```text
auto_submit/
├── README.md
├── auth.py
├── server.py
└── auth.json          # 本地登录凭证，不要上传到 GitHub
```

## 环境要求

- Python 3.10+
- Chromium（由 Playwright 安装）
- 一个已经登录比赛平台的浏览器会话，最终保存成 `auth.json`

安装依赖：

```bash
pip install fastmcp playwright playwright-stealth
python -m playwright install chromium
```

说明：
- `server.py` 默认以 `stdio` 方式启动，适合 MCP 客户端直接接入。

## 准备认证文件

`server.py` 会读取 `auto_submit/auth.json`，它本质上是 Playwright 的 `storage_state` 文件。

仓库里已经提供了生成凭证的脚本 [auth.py](/home/user/Desktop/code/zsy/codecraft-official/auto_submit/auth.py)，直接运行即可：

```bash
python auto_submit/auth.py
```

脚本会：

- 打开一个可见浏览器窗口
- 进入华为云登录页
- 等你手动完成登录
- 将登录态保存到 `auto_submit/auth.json`

如果你要适配别的比赛或别的账号入口，可以修改 [auth.py](/home/user/Desktop/code/zsy/codecraft-official/auto_submit/auth.py) 里的 `login_url`。

## 快速开始

### 1. 直接作为 MCP Server 启动

```bash
python auto_submit/server.py
```

### 2. 用 `fastmcp` CLI 直接调用

查询最新提交：

```bash
fastmcp call --server-spec auto_submit/server.py get_latest_submission_row
```

先打包，再提交并等待分数：

```bash
fastmcp call --server-spec auto_submit/server.py package_and_submit_solution \
  --solution-path /abs/path/to/Solution.cpp \
  --zip-path /abs/path/to/Solution_submit.zip
```

只轮询指定文件名的最新结果：

```bash
fastmcp call --server-spec auto_submit/server.py wait_for_submission_score \
  --file-name Solution_submit.zip
```

只打包：

```bash
fastmcp call --server-spec auto_submit/server.py package_solution_zip \
  --solution-path /abs/path/to/Solution.cpp \
  --zip-path /abs/path/to/Solution_submit.zip
```

只提交并等待：

```bash
fastmcp call --server-spec auto_submit/server.py submit_and_wait_for_score \
  --zip-path /abs/path/to/Solution_submit.zip
```

## 可用工具

`server.py` 当前暴露了这些 MCP tools：

- `get_latest_submission_row`：读取提交页首行记录
- `package_solution_zip`：把单个源码文件打成 zip
- `submit_competition_code`：上传一个已有 zip
- `wait_for_submission_score`：轮询指定文件名直到评分结束
- `submit_and_wait_for_score`：上传 zip 并等待最终结果
- `package_and_submit_solution`：源码打包、上传、等待一条龙完成

同时也提供了若干 MCP resources，适合支持 resource 调用的客户端：

- `submission://latest`
- `submission://submit/{encoded_zip_path}`
- `submission://wait/{file_name}`
- `submission://submit-and-wait/{encoded_zip_path}`
- `submission://package/{encoded_solution_path}/{encoded_zip_path}`
- `submission://package-and-submit/{encoded_solution_path}/{encoded_zip_path}`

其中路径参数使用 `urlsafe-base64` 编码，编码/解码逻辑见 [server.py](/home/user/Desktop/code/zsy/codecraft-official/auto_submit/server.py)。

## 常见问题

### 一直轮询不到分数

- `wait_for_submission_score` 默认 `20` 秒轮询一次，默认超时 `600` 秒。
- 页面里如果仍然包含 `评分中 / 评测中 / Running / Pending` 之类状态，就会继续等待。

### 想适配别的比赛

- 改 [server.py](/home/user/Desktop/code/zsy/codecraft-official/auto_submit/server.py) 中的 `SUBMISSION_URL`
- 如果页面 DOM 结构不同，可能还需要同步调整文件上传控件和提交记录表格的定位器

## 安全提示

`auth.json` 等价于你的登录态，务必不要暴露。
