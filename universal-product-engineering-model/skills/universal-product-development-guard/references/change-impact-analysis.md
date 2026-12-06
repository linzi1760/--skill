# 变更影响分析引擎

## 目的

文件改动范围不等于实际影响范围。修改公共组件、共享样式、路由、状态、API 或数据模型时，可能间接影响未被直接编辑的页面和业务流程。本引擎将项目维护的依赖关系映射为可检查的回归范围。

## 项目需要维护的映射

使用 `templates/impact-map.example.json` 建立节点。每个节点包含：

- `id`：稳定的模块或能力标识。
- `paths`：对应源码路径模式。
- `depends_on`：当前节点依赖的其他节点。
- `regression_tests`：该节点变化时必须考虑的回归测试ID。

当底层节点发生变化时，引擎沿反向依赖关系计算所有受影响节点，并汇总必须执行的测试。

## 使用方式

```bash
python scripts/change_impact_gate.py --base origin/main --map .product-assets/impact-map.json --root . --strict-unmapped --report artifacts/change-impact.json
```

如需校验回归结果，再提供：

```bash
python scripts/change_impact_gate.py --base origin/main --map .product-assets/impact-map.json --results artifacts/regression-results.json --strict-unmapped
```

回归结果格式：

```json
{
  "results": [
    {"id": "e2e:data-source-create", "status": "passed", "evidence": "CI run 123 / report path"}
  ]
}
```

## 使用边界

引擎只知道项目映射中声明的依赖。动态导入、运行时插件、配置驱动关系、反射和外部系统依赖可能不会出现在静态映射中。因此，映射必须随着架构和代码变更维护；高风险业务流程仍需端到端回归测试。引擎输出的是影响范围和测试门禁，不自动证明所有间接影响均已发现。
