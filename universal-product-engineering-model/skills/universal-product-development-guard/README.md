# Universal Product Development Guard（通用产品研发约束 Skill）

**版本：** 1.1.0  
**模型依据：** Universal Product Engineering Model（UPEM）V1.4。

## 这是什么

面向 AI 编程代理的研发约束 Skill。它把商业判断、产品设计、工程实现和真实验收转化为可调用的工作规程，并通过项目规则、结构化资产和自动化门禁降低重复返工。

## V1.1 新增能力

- **Image-first UI Design：** 新页面和重大 UI 改版先出设计图，用户确认后再开发；设计图转成布局、组件、交互、状态和响应式规格。
- **UI Quality Engine：** 源码文案检查、实际页面截图/文本采集、设计图基线和发布前视觉/交互复核。
- **Change Impact Engine：** 根据项目依赖映射识别直接和间接受影响模块，并生成必须执行的回归测试清单。
- **Business Validation Engine：** 检查需求证据、替代方案、价值假设、单位经济和试点停止条件。
- **Architecture Decision Engine：** 用 ADR 记录架构备选、取舍、后端框架、SSO/身份、数据和运维决策。
- **Evidence & Release Engine：** 验证本地证据文件和真实交付产物哈希；不把清单字段存在误当作证据已验证。

## 核心原则

1. 新产品从商业价值和真实需求出发。
2. 页面设计先出图，重大视觉设计经确认后再实现。
3. 既有产品先检查基线、授权范围和依赖影响。
4. 优先使用成熟且适用的架构，不为技术复杂度而增加技术。
5. 真实执行、真实数据和真实运行证据优先于模拟展示。
6. 测试预期独立于实现；未验证的内容不得宣称通过。

## 安装

在完整 UPEM 仓库根目录执行：

```bash
# Codex
python universal-product-engineering-model/skills/universal-product-development-guard/scripts/install_skill.py --repo "<目标项目目录>" --target codex

# Claude Code
python universal-product-engineering-model/skills/universal-product-development-guard/scripts/install_skill.py --repo "<目标项目目录>" --target claude
```

安装后，将 Skill 的 `templates/AGENTS.md` 中适用规则合并到项目规则文件；不要覆盖已有项目规则。完整安装和接入步骤见 [QUICKSTART](QUICKSTART.md)。

## 目录

- `SKILL.md`：AI 执行约束。
- `references/`：各引擎的设计方法、适用边界和使用说明。
- `scripts/`：文案、设计图、影响分析、商业验证、架构决策和证据检查工具。
- `templates/`：项目级清单、ADR、设计基线、CI 和回归映射模板。
- `tests/`：自动化测试。

## 验证

```bash
python -m unittest discover -s universal-product-engineering-model/skills/universal-product-development-guard/tests -v
```

## 重要边界

自动化门禁只对已配置路径、依赖映射、清单和测试范围负责。它们不能替代用户确认、真实浏览器/设备验收、安全评估或商业试点。图片哈希只能证明设计文件未变化，不能证明设计本身正确；外部证据 URL 不会由本地文件校验器自动抓取。

## 公开案例依据

公开案例仅使用可核验的 OPC Issue #27、PR #66、PR #68。私人对话和内部项目文件不随开源包发布。
