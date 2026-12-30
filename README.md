# 同程旅行 DeepTrip 插件

在 Codex、Claude Code 等 AI 助手中搜索机票、酒店、火车票和景点门票。可从搜索结果继续查询航班舱位和酒店房型，并打开同程链接查看最新价格和预订条件。

[安装到 Codex](#codex) · [安装到 Claude Code](#claude-code) · [独立使用 Skill](#独立使用-skill) · [工具参数示例](skills/tongcheng-travel-mcp/references/queries.md)

插件使用同程旅行线上 MCP 服务，无需 API Key。查询条件会发送至同程旅行，请勿提供身份证号、联系方式、密码或支付信息。插件只提供查询，预订和支付需在同程页面完成。

## 安装

建议先确认本机可运行 `python3 --version`（Python 3.9 或更高版本，无需安装第三方库）。插件的通用 MCP 入口及 Claude Code 使用 Python 在本地筛选工具。

### Codex

```bash
codex plugin marketplace add TongchengOpenSource/deeptrip-plugin
codex plugin add deeptrip-plugin@tongcheng-travel
```

重新打开会话，在技能选择器中选择 `tongcheng-travel-mcp`，试着说「查下周五上海直飞北京的航班，列出最便宜的三班」。

### Claude Code

```bash
claude plugin marketplace add TongchengOpenSource/deeptrip-plugin
claude plugin install deeptrip-plugin@tongcheng-travel
```

在新会话中使用 `/deeptrip-plugin:tongcheng-travel-mcp`，例如「找杭州西湖附近适合带孩子住的酒店，每晚不超过 600 元」。

### 独立使用 Skill

```bash
git clone https://github.com/TongchengOpenSource/deeptrip-plugin.git
cd deeptrip-plugin
python3 skills/tongcheng-travel-mcp/scripts/query.py --list
python3 skills/tongcheng-travel-mcp/scripts/query.py --tool site_search --args '{"keyword":"拙政园","cityInfo":{"cityName":"苏州"}}'
```

将完整的 [tongcheng-travel-mcp 目录](skills/tongcheng-travel-mcp/) 放入助手的技能目录，例如 `~/.agents/skills/` 或 `~/.claude/skills/`。保留其中的脚本、配置和参考文档。已安装本插件时无需重复安装 Skill。

### 其他客户端

Gemini CLI、Antigravity 和 Agent Plugins 的配置随仓库提供。支持本地 MCP 的客户端也可以使用下方配置，将示例路径换成克隆目录中的绝对路径。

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
