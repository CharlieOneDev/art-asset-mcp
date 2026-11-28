# Art Asset MCP · 0.1.0

独立、只读的 MCP 服务器，帮助 AI 客户端发现、预览、筛选和比较 3D 模型、PBR 材质和 HDRI。

[English](README.md) · [测试报告](docs/TEST_REPORT.md) · [安全审计](docs/SECURITY_AUDIT.md)

**本项目只负责资产发现和筛选。实际模型下载及使用由其他工具完成。项目 MIT 开源许可证不授予第三方资产的额外使用权利。** 不依赖 Blender，不含游戏代码、AI 模型、资产导入、任意代码执行、购买、上传或遥测。

Powered by Poly Haven。本项目与 Poly Haven 无隶属或官方背书关系。

## 运行

安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)，在项目目录运行：

```sh
uv sync --frozen --python 3.12
uv run --frozen art-asset-mcp
uv run --frozen art-asset-mcp --transport http
curl http://127.0.0.1:8765/health
```

默认 stdio；HTTP 地址为 `http://127.0.0.1:8765/mcp`。Windows PowerShell 同样使用 uv 命令，环境变量用 `$env:NAME = 'value'`。已在 macOS 实测；Linux/Windows 提供 CI 矩阵，尚未实际执行。

Poly Haven 无需密钥。Sketchfab 可选：通过服务端环境变量 `SKETCHFAB_API_TOKEN` 设置凭证，推荐安全凭证存储；不向客户端返回密钥。服务器不自动加载 `.env`。未配置时仅该来源返回错误，不阻止 Poly Haven。Sketchfab 部分官方接口公开；本 MVP 主动要求其适配器配置 Token，不代表所有官方接口都必须认证。不会调用 Download API 或获取模型下载授权。

## 工具

仅暴露 `search_assets`、`get_asset_details`、`get_asset_previews`、`compare_assets`。参数均放在 `request` 对象内。只读注解为 true，破坏性注解为 false；幂等及访问外部世界注解为 true。

```json
{"request":{"query":"深色胡桃木地板","sources":["polyhaven","sketchfab"],"filters":{"asset_type":"texture","min_resolution":4096,"license":"CC0"},"page":1,"page_size":10,"preview_count":3}}
```

类型为 `texture/model/hdri`。筛选支持分类、标签、分辨率、许可证、下载状态、格式、面数上限、绑定、动画及属性键值。详情和预览使用 `source` 与 `asset_id`；比较使用最多 10 个来源/ID 对象组成的 `assets`。

默认返回 10 个候选、最多 3 张预览；每页最多 20 项、最多 20 页。未知字段为 null，列入 unknown_fields，并提供 verified_metadata 来源依据。未知条件默认不通过筛选；`include_unknown=true` 可以保留，但不会计为匹配。技术评分仅为满足条件的等权比例，绝不是美术品质评分。绑定状态不能由动画数量推断。

中英文搜索使用有限同义词表和词项相关性，不是通用语义搜索。部分匹配可能不符合最终需求，例如茶几不等于床头柜；风格和美术品质必须由客户端查看图片判断。去重只依据来源和 ID，不推测跨库作品身份。

Poly Haven 缓存仅为内存中的公共目录，5 分钟过期；Sketchfab 每次最多检索 72 个候选，格式/下载状态最多补查 24 个 Poly Haven 候选，截断会明确返回。分页基于当前候选窗口，资源库更新可能改变后续页。目录分辨率为原始像素尺寸；Poly Haven 详情中为可用分辨率档位边长。未确认尺寸单位时保留原始值和 `unit:null`。字段依据不等于独立鉴定作者声明。

`/files/{id}` 只读取 JSON 格式与分辨率元数据，不获取或返回实际下载地址。预览限制为输入 4 MiB、解码 800 万像素、输出 768×768、JPEG 512 KiB，并重新编码去除元数据。Sketchfab 图片转发条款尚未核实，因此只返回原始缩略图链接。所有第三方描述和图片都作为不可信数据处理。

## 客户端与部署

[Codex](docs/CODEX.md) 已实际连接并读取图片；[ChatGPT](docs/CHATGPT.md)、[Claude](docs/CLAUDE.md)、[Grok](docs/GROK.md) 均为 Untested。[独立 Secure MCP Tunnel](docs/TUNNEL.md) 提供私有测试说明，未创建 Tunnel。[部署与手动发布步骤](docs/DEPLOYMENT.md) 不包含自动发布。

HTTP 无状态，默认仅回环监听，校验 Host/Origin；不内置 OAuth 服务。云部署需独立 HTTPS/认证网关、限流与出口限制，不能直接开放个人电脑。`ART_ASSET_ALLOWED_HOSTS` 设置精确域名。Docker Compose 使用非 root、只读根文件系统、删除能力及回环端口映射；容器运行尚未实测。

## 测试

```sh
uv run --frozen pytest -q -m 'not integration'
uv run --frozen ruff check src tests scripts
uv run --frozen ruff format --check src tests scripts
uv build
ART_ASSET_LIVE_TEST=1 uv run --frozen pytest -q -m integration
uv run --frozen python scripts/live_probe.py
uv run --frozen python scripts/protocol_probe.py
uv run --frozen python scripts/inspector_probe.py
```

Inspector 需要 Node/npm。PowerShell 集成测试先设置 `$env:ART_ASSET_LIVE_TEST = '1'`。测试证据保存在 gitignored 的 artifacts；服务器正常运行不保存搜索历史。查看测试报告中的限制与未完成项。项目不会自动发布代码、软件包、服务器或公开插件。
