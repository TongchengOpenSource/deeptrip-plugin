<div align="center">
  <img src="assets/icon.png" width="84" height="84" alt="同程旅行飞艇">

# 同程旅行 DeepTrip 插件

在常用的 AI 助手里查机票、酒店、火车票和景点门票，获取同程官方预订链接。

**9 个查询工具 · 无需 API Key · 支持中文出行需求**

[接入官网](https://arsenalgw.ly.com/deeptrip_mcp/) · [选择平台](#选择平台) · [工具清单](#9-个工具) · [参数示例](skills/tongcheng-travel-mcp/references/queries.md) · [安全说明](SECURITY.md)

</div>

## 选择平台

点击平台名称查看命令或连接步骤。安装插件和直接连接 MCP 任选一种即可。

| 平台 | 接入方式 | 使用条件 |
| --- | --- | --- |
| <img src="assets/platforms/codex.svg" width="23" alt=""> [Codex](#codex) | 插件市场 | Codex CLI |
| <img src="assets/platforms/claude-code.svg" width="23" alt=""> [Claude Code](#claude-code) | 插件市场 | Claude Code、Python 3.9+ |
| <img src="assets/platforms/openclaw.svg" width="23" alt=""> [OpenClaw](#openclaw) | GitHub marketplace | OpenClaw、Python 3.9+ |
| <img src="assets/platforms/hermes.svg" width="23" alt=""> [Hermes Agent](#hermes-agent) | GitHub 仓库 | Hermes Agent、Python 3.9+ |
| <img src="assets/platforms/gemini.svg" width="23" alt=""> [Gemini CLI](#gemini-cli) | 扩展 | Gemini CLI |
| <img src="assets/platforms/antigravity.svg" width="23" alt=""> [Antigravity](#antigravity) | 插件 | Antigravity CLI、Python 3.9+ |
| <img src="assets/platforms/claude.svg" width="23" alt=""> [Claude](#claude) | 自定义连接器 | 网页版或桌面版已开放连接器 |
| <img src="assets/platforms/grok.svg" width="23" alt=""> [Grok](#grok) | 自定义连接器 | 账号可添加自定义连接器 |
| <img src="assets/platforms/muse.svg" width="23" alt=""> [Muse](#muse) | 对话口令 | 账号可创建自定义连接器 |
| <img src="assets/platforms/other.svg" width="23" alt=""> [其他 MCP 客户端](#其他-mcp-客户端) | 远程地址或本地命令 | 支持 Streamable HTTP 或 stdio |

安装插件后，试着问一句。

> 用同程旅行查苏州拙政园的门票，给我预订链接。

插件只提供查询。查询条件会发送至同程旅行，请勿提供身份证号、联系方式、密码或支付信息。预订和支付需在同程页面完成。

## 安装插件

以下命令在终端中执行。使用本地脚本的平台需要能运行 `python3 --version`，脚本只依赖 Python 标准库。安装后请新建会话加载插件。

### Codex

```bash
codex plugin marketplace add TongchengOpenSource/deeptrip-plugin
codex plugin add deeptrip-plugin@tongcheng-travel
```

在技能选择器中选择 `tongcheng-travel-mcp`。如仅需连接远程 MCP，可单独运行以下命令。

```bash
codex mcp add tongcheng-travel --url https://arsenalgw.ly.com/deeptrip_mcp/mcp
```

### Claude Code

```bash
claude plugin marketplace add TongchengOpenSource/deeptrip-plugin
claude plugin install deeptrip-plugin@tongcheng-travel
```

使用 `/deeptrip-plugin:tongcheng-travel-mcp` 调用技能。如仅需连接远程 MCP，可单独运行以下命令。

```bash
claude mcp add --transport http --scope user tongcheng-travel https://arsenalgw.ly.com/deeptrip_mcp/mcp
```

### OpenClaw

首次安装请先确认信任同程官方仓库。下方命令中的 `--force` 会确认来自 GitHub 的安装来源，也可能覆盖已有安装。已有同名插件时请先检查来源和本地改动。

```bash
openclaw plugins install deeptrip-plugin --marketplace TongchengOpenSource/deeptrip-plugin --accept-capabilities --force
openclaw plugins enable deeptrip-plugin
```

重启 Gateway，执行 `openclaw plugins inspect deeptrip-plugin --runtime --json` 检查加载状态。请保留 `--marketplace` 参数，直接使用 `git:` 安装会提示缺少 `package.json`。

### Hermes Agent

```bash
hermes plugins install TongchengOpenSource/deeptrip-plugin --enable
```

此命令直接从官方 GitHub 仓库安装。运行 `hermes plugins info deeptrip-plugin`，确认状态为 `enabled`。

### Gemini CLI

```bash
gemini extensions install https://github.com/TongchengOpenSource/deeptrip-plugin
```

核对来源和权限并确认。运行 `gemini mcp list`，确认 `tongcheng-travel` 显示为已连接。

### Antigravity

```bash
agy plugin install https://github.com/TongchengOpenSource/deeptrip-plugin
```

运行 `agy plugin list`，确认插件已启用，包含 1 个技能和 1 个 MCP 服务。

## 连接远程 MCP

支持 Streamable HTTP 的客户端可直接使用以下地址。无需安装插件、运行本地脚本或填写令牌。直连会发现服务端公开的完整工具列表，不受插件的 9 个工具限制。以下连接器的可用性取决于地区、账号和管理员权限。

```text
https://arsenalgw.ly.com/deeptrip_mcp/mcp
```

### Claude

1. 在 Claude 网页版或桌面版打开「设置 → 连接器 → 添加自定义连接器」。
2. 名称填「同程旅行」，粘贴上方地址，OAuth 字段留空并保存。
3. 在对话工具菜单里启用同程旅行。团队账号可能需要管理员先添加连接器。

### Grok

1. 在 [Grok 连接器](https://grok.com/connectors) 打开「New Connector → Custom」。在 Grok Bot 中可从「Connect apps」选择添加自定义连接器。
2. 名称填「同程旅行」，粘贴上方地址，选择无需认证并保存。
3. 确认已连接后，在新对话中查询。

### Muse

将下面的口令粘贴到 Muse 对话中，按提示确认连接。

```text
请创建一个名为「同程旅行」的自定义连接器，使用 Streamable HTTP 连接 https://arsenalgw.ly.com/deeptrip_mcp/mcp ，无需认证。连接后请帮我查苏州拙政园的门票。
```

### 其他 MCP 客户端

选择「添加 MCP 服务器」，名称填 `tongcheng-travel`，传输方式选 `Streamable HTTP`，使用上方地址，无需认证。

如果客户端支持本地 stdio 且只需插件的 9 个工具，先按下节克隆仓库，然后将示例中的路径改为脚本的绝对路径。

```json
{
  "mcpServers": {
    "tongcheng-travel": {
      "command": "python3",
      "args": ["/path/to/deeptrip-plugin/skills/tongcheng-travel-mcp/scripts/query.py", "--stdio"]
    }
  }
}
```

## 独立使用 Skill

```bash
git clone https://github.com/TongchengOpenSource/deeptrip-plugin.git
cd deeptrip-plugin
python3 skills/tongcheng-travel-mcp/scripts/query.py --list
python3 skills/tongcheng-travel-mcp/scripts/query.py --tool site_search --args '{"keyword":"拙政园","cityInfo":{"cityName":"苏州"}}'
```

将完整的 [tongcheng-travel-mcp 目录](skills/tongcheng-travel-mcp/) 放入助手的技能目录，例如 `~/.agents/skills/` 或 `~/.claude/skills/`。保留其中的脚本、配置和参考文档。已安装本插件时无需重复安装 Skill。

## 9 个工具

| 类别 | 工具名称 | 适用场景 |
| --- | --- | --- |
| 机票 | `flight_search` | 查国内或国际单程航班，支持时间范围和多项偏好 |
| 机票 | `flight_search_v2` | 按明确的起终点和单日日期快速查航班 |
| 机票 | `flight_detail` | 查看指定航班的舱位、价格、退改签及行李额 |
| 酒店 | `hotel_search` | 根据地标、预算和入住偏好推荐国内外酒店 |
| 酒店 | `hotel_search_v2` | 按城市、日期和筛选条件查询国内酒店列表及参考起价 |
| 酒店 | `hotel_detail` | 查看选定酒店的具体房型及实时报价 |
| 火车票 | `train_search` | 按自然语言需求推荐国内车次和中转方案 |
| 火车票 | `train_search_v2` | 按出发日快速查询直达、中转或两类车次 |
| 门票 | `site_search` | 按关键词查询景点、票种和参考价格 |

## 连接与验证

[工具清单](skills/tongcheng-travel-mcp/assets/mcp.json) 规定插件允许的 9 个工具。通用入口会过滤服务端返回的列表，并在发送调用前校验工具名称。Codex 原生 HTTP 配置和 Gemini CLI 配置分别使用 `enabled_tools` 和 `includeTools`。直接在客户端另行添加远程 MCP 地址会得到服务端的完整工具列表，超出本插件的范围。

`--list` 只展示当前服务已注册且插件支持的工具。若出现限流，请按响应中的时间等待。若查询失败，检查网络、出发日期及工具参数，详情查询应使用同次搜索返回的标识。

开发者可运行 `python3 -m unittest discover -s tests -v`，离线检查工具范围、客户端配置和调用行为。

## 许可与图标

插件代码采用 [Apache-2.0](LICENSE)。平台图标来自 [Lobe Icons](https://github.com/lobehub/lobe-icons)（[MIT 许可](assets/platforms/LICENSE.txt)）。各品牌名称和标识归相应权利人所有，代码许可不授予商标使用权。
