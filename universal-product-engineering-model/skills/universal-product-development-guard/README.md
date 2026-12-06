# Universal Product Development Guard（通用产品研发约束 Skill）

**版本：** 1.0.0  
**模型依据：** Universal Product Engineering Model（UPEM）V1.4。

## 这是什么

这是一个面向 AI 编程代理的研发约束 Skill。它把商业价值判断、产品与业务设计、前后端实现、数据、安全、变更控制和真实验收方法转化为可调用的工作规程。

它不承诺让 AI 永远不犯错。它提供三类约束：

1. `SKILL.md`：指导 AI 如何理解任务、读取基线、选择规范、实施最小变更和验收。
2. `references/`：提供 UI 文案治理、变更范围、证据要求、公开案例及模型模块索引。
3. `scripts/`、`templates/`、`tests/`：提供可运行的检查器、项目模板和自动化测试。

## 关键能力

- UI 文案治理：检查未登记的新增说明性文案，保护必要风险与可访问性文本。
- 变更范围控制：检查文件级修改是否超出授权范围。
- 发布证据检查：核对源码与测试版本身份及证据清单结构。
- 模型按需装配：根据任务读取UPEM九大资产域中的相关模块。

这些脚本是有边界的门禁，不是完整语义理解器。必须结合人工 diff、真实页面和业务验收。

## 安装

在完整仓库根目录运行：

```bash
python skills/universal-product-development-guard/scripts/install_skill.py --repo "." --target codex
```

Claude Code：

```bash
python skills/universal-product-development-guard/scripts/install_skill.py --repo "." --target claude
```

安装脚本会复制 Skill，并将完整 `model/` 目录放入安装副本的 `references/model/`。如果目标位置已存在，脚本默认拒绝覆盖；确认需要替换后才使用 `--replace`。

安装后，将 `skills/universal-product-development-guard/templates/AGENTS.md` 中适用的规则合并进项目根目录 `AGENTS.md`。不要覆盖已有项目规则。

其他支持 Agent Skills 的工具，可按其文档放置 Skill 目录；若手动安装，需同时复制 `model/` 到 Skill 的 `references/model/`。

## 现有项目接入

1. 读取项目当前规则、源码、构建方式和测试命令。
2. 确认源码基线及用户已认可的行为/UI。
3. 先盘点旧文案和现有组件，不要求一次性重构整个项目。
4. 建立本次变更范围、UI文案基线和必要验收用例。
5. 先在小范围变更上运行检查，再逐步接入CI与CODEOWNERS。

## 测试

```bash
python -m unittest discover -s skills/universal-product-development-guard/tests -v
```

## 重要限制

- UI文案扫描器使用启发式规则，不能识别所有动态拼接、图片文字或服务端生成内容。
- JSON文案登记表不是身份认证；团队门禁需要真实 CODEOWNERS 审查和 GitHub 分支保护。
- 结构检查不等于设计质量判断；发布证据检查不替代真实浏览器、设备、安全或业务验收。
- 安装 Skill 不会自动修改你的 GitHub 仓库、分支保护或CI；需要按快速接入说明配置。

## 公开案例依据

本公开版仅引用 [OPC Issue #27](https://github.com/linzi1760/OPC/issues/27)、[PR #66](https://github.com/linzi1760/OPC/pull/66) 和 [PR #68](https://github.com/linzi1760/OPC/pull/68)。未公开的历史对话和内部项目文件不随包发布。
