# Universal Product Engineering Model（UPEM）

**A value-first product engineering model and practical AI development guard.**

**通用产品研发模型与约束 Skill**：从商业价值判断开始，经过产品与业务设计，按需装配前后端、数据、安全与工程能力，并通过真实证据验收交付。

> 中文为主要维护语言。项目名称、Skill 元数据和关键命令使用英文，以便不同 AI 编程工具识别；不维护内容重复的中英文双份手册。

[![UPEM Quality](https://github.com/linzi1760/--skill/actions/workflows/upem-model.yml/badge.svg)](https://github.com/linzi1760/--skill/actions/workflows/upem-model.yml)

[正式版本发布：UPEM v1.1.0](https://github.com/linzi1760/--skill/releases/tag/v1.1.0) · [下载独立项目包 ZIP](https://github.com/linzi1760/--skill/releases/download/v1.1.0/Universal-Product-Engineering-Model-v1.1.0.zip) · [SHA-256 校验文件](https://github.com/linzi1760/--skill/releases/download/v1.1.0/Universal-Product-Engineering-Model-v1.1.0.zip.sha256)

## 它解决什么问题

AI 可以快速生成代码，但真实产品研发还需要判断是否值得做、理解业务、选择合适架构、保护既有功能，并证明最终交付确实可用。UPEM 将这些工作组织成可复用的研发模型与执行约束。

### 两个核心组成

| 组成 | 作用 |
|---|---|
| **产品研发模型（Model）** | 提供九大资产域、67个专业模块、成熟标准与技术参考、模板及公开案例 |
| **研发约束 Skill（Guard）** | 指导 AI 在需求理解、设计、编码、修改、测试和交付时遵守约束 |

### 九大资产域

1. 商业价值分析
2. 产品与业务设计
3. 前端设计与开发
4. 后端设计与开发
5. 数据与数据库
6. 集成与扩展
7. 安全与权限
8. 工程与运维
9. 质量与验收

## 你现在要做什么？

| 目标 | 从这里开始 |
|---|---|
| 判断一个产品是否值得开发 | [商业价值分析](model/01-商业价值分析/README.md) |
| 从零设计软件产品 | [产品与业务设计](model/02-产品与业务设计/README.md) |
| 让 AI 按规则开发和修改代码 | [研发约束 Skill](skills/universal-product-development-guard/README.md) |
| 为现有项目增加持续门禁 | [快速接入](skills/universal-product-development-guard/QUICKSTART.md) |
| 选择后端架构、框架或 SSO | [成熟后端架构与框架选型](model/11-成熟标准与技术参考/01-成熟后端架构与框架选型.md) |
| 检查是否可以发布 | [质量与验收](model/09-质量与验收/README.md) |

## 快速开始

### 获取项目

```bash
git clone https://github.com/linzi1760/--skill.git
cd --skill/universal-product-engineering-model
```

### 安装 Skill 到当前项目

Codex：

```bash
python skills/universal-product-development-guard/scripts/install_skill.py --repo "." --target codex
```

Claude Code：

```bash
python skills/universal-product-development-guard/scripts/install_skill.py --repo "." --target claude
```

安装脚本会把 Skill 和完整 `model/` 目录一起复制到目标项目。若目标 Skill 已存在，默认拒绝覆盖；确认需要替换时再添加 `--replace`。安装后将 `templates/AGENTS.md` 中适用规则合并进项目根目录的 `AGENTS.md`，不要覆盖已有规则。

### 在 AI 对话中使用

```text
Use $universal-product-development-guard.
先分析当前产品的真实目标和已有基线，再按适用的 UPEM 模块设计或修改。
只修改本次授权范围；开发前定义独立验收预期，交付前核对真实运行结果和未验证项。
```

## 推荐阅读顺序

1. [从这里开始](START.md)
2. [模型完整目录](model/00-模型与治理/06-完整目录树.md)
3. [Skill 使用与安装](skills/universal-product-development-guard/README.md)
4. [按任务选择研发流程](docs/使用场景指南.md)
5. [公开案例与证据边界](docs/公开案例与证据.md)

## 项目结构

```text
README.md
START.md
model/                         # 九大资产域、67个专业模块、标准、模板和公开案例
skills/                        # 可安装的 Agent Skill
docs/                          # 快速开始、场景指南、兼容性和故障排查
scripts/                       # 公开发行包检查工具
.github/workflows/             # 自动化验证
```

## 设计原则

- 从商业价值和真实用户问题出发，不预设每个想法都值得开发。
- 每个专业模块可独立阅读；不强制所有项目采用同一种 UI 或技术栈。
- 成熟框架按业务复杂度、团队能力、部署条件、风险和成本选择。
- 真实案例必须有可公开核验的来源；没有公开来源时明确说明，不编造。
- Skill 指导 AI，项目规则提供本项目基线，自动化门禁检查可机械验证的约束。
- 测试通过、真实环境验收、正式发布和商业价值验证是不同结论，不混为一谈。

## 当前验证边界

- 已有自动化测试覆盖模型结构、67个模块、公开来源、Skill脚本及门禁逻辑；以 GitHub Actions 当前运行结果为准。
- UI 文案扫描是启发式检查，不能覆盖所有动态生成文本或图片文字。
- 安装 Skill 不会自动修改项目分支保护、CODEOWNERS 或 CI；这些需要按项目权限和流程配置。
- 公开案例目前仅包含可直接访问的 OPC Issue #27、PR #66、PR #68。它们是受控问题复现或局部专项验证，不代表完整产品通过。
- 本公开版不包含私人对话、内部项目材料、第三方样例截图原件或未获再分发授权的资料。

## 许可

本子项目采用 [MIT License](LICENSE)。该许可仅适用于 `universal-product-engineering-model/` 子目录中的内容，不代表父仓库其他子项目采用相同许可。
