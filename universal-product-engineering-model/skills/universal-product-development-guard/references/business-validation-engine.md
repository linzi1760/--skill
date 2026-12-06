# 商业价值验证引擎

## 目的

将商业价值分析从一次性立项报告变成有证据、有假设、有停止条件的决策过程。它不替用户作无依据的市场判断，也不把模型计算结果当成客户真实付费意愿。

## 必须明确的内容

1. 目标客户及实际使用者。
2. 具体问题、发生频率和当前替代方案。
3. 证据来源、日期、观察结果及其局限。
4. 价值假设及可测量指标。
5. 收费方式或内部效率收益方式。
6. 单位收入、单位变动成本、固定成本及关键敏感性。
7. 试点成功指标和停止条件。
8. 继续、试点、暂缓或停止的决策及依据。

## 使用方式

```bash
python scripts/business_validation_gate.py --manifest .product-assets/business-case.json --phase draft
python scripts/business_validation_gate.py --manifest .product-assets/business-case.json --phase decision --report artifacts/business-check.json
```

引擎会检查决策材料是否具备必要字段，并计算声明的单位贡献、盈亏平衡数量或内部效率净值。它不会验证市场数据真假、客户是否愿意付费，也不会自动决定项目是否值得做。

## 决策原则

- 缺少真实需求证据时，应输出待验证假设，而不是市场结论。
- 用户愿意试用不等于愿意付费。
- 节约工时不自动等于现金收益；需说明兑现比例和实际成本变化。
- 单位贡献为负时，不能仅凭规模增长推断商业模式可行。
- 允许结论为试点、暂缓或停止。
