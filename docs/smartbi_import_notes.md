# Smartbi 导入说明

## 优先导入文件

- `outputs/real_detection_results.csv`
- `outputs/real_quality_dashboard.csv`

## 使用建议

- `real_detection_results.csv` 用于明细分析、缺陷分布、订单下钻。
- `real_quality_dashboard.csv` 用于管理看板、风险预警、效率对比。

## 重要口径

- 缺陷识别数据来自真实 PCB 样本推理结果。
- 订单、批次、产线、优先级、返工、延期等字段用于 Smartbi 业务演示。
- 原生交付请按 `docs/smartbi_native_dashboard_deliverable.md` 执行。
