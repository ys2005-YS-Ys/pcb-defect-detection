# Smartbi 原生仪表盘交付清单

## 目标

在 Smartbi 内完成订单全流程透明化管理与履约风险预警原生仪表盘，替代单纯 HTML 演示页，作为答辩核心证据。

## 数据源（5张表）

| 表名 | 文件 | 用途 |
|------|------|------|
| fact_order_master | order_fulfillment_master.csv | 订单履约主表 |
| fact_material_events | material_events.csv | 物料节点事件 |
| fact_production_events | production_events.csv | 生产节点事件 |
| fact_quality_detection | real_detection_results.csv | 质检明细 |
| fact_logistics_events | logistics_events.csv | 物流节点事件 |

## 原生页面结构（6页）

### 页面1 履约全景总览
- KPI卡：订单总数、高风险订单数、当前履约进度、物料异常数、物流异常数
- 订单履约进度甘特图（每个订单从创建到交付的进度条）
- 风险订单列表（按延期风险排序）

### 页面2 节点超时预警
- 各订单当前节点停留时长 vs 计划时长对比图
- 超时订单列表
- 瓶颈节点识别（哪个环节最易超时）

### 页面3 物料缺料预警
- 库存水位仪表盘（当前库存/安全库存/需求量）
- 缺料风险订单列表
- 供应商交付准时率趋势

### 页面4 生产进度偏差预警
- 各产线生产进度对比（计划 vs 实际）
- 返工率趋势（按产线/按工序）
- 工序间等待时间分析

### 页面5 质检异常预警
- 缺陷率趋势折线图
- 缺陷类型分布饼图
- AI辅助复检效率对比

### 页面6 物流延迟预警
- 在途状态列表
- 承运商准时率对比
- 延误原因分布

## 数据钻取路径

```
订单履约全景(页1) 
  → 节点超时(页2) → 物料缺料(页3) → 定位供应商问题
  → 生产偏差(页4) → 质检异常(页5) → 定位工序/参数问题
  → 物流延迟(页6) → 定位运输问题
```

## 关键字段

- 订单维度：`order_id`、`customer_name`、`customer_level`、`order_priority`
- 履约维度：`current_node`、`overall_status`、`delay_risk_level`、`estimated_delivery`、`actual_delivery`
- 物料维度：`material_name`、`required_qty`、`available_qty`、`shortage_qty`、`supplier`、`shortage_risk`
- 生产维度：`process_stage`、`planned_start`、`planned_finish`、`actual_start`、`actual_finish`、`progress_deviation_hours`、`rework_count`
- 质检维度：`defect_type`、`defect_count`、`confidence_avg`、`warning_level`
- 物流维度：`carrier`、`tracking_no`、`estimated_arrival`、`current_location`、`delay_reason`

## 必拍截图

1. Smartbi 登录成功首页
2. 数据准备/数据集配置页
3. 履约全景总览页面
4. 节点超时预警页面
5. 物料缺料预警页面
6. 生产进度偏差预警页面
7. 质检异常预警页面
8. 物流延迟预警页面
9. 订单下钻详情页面

## 答辩口径

- 真实证据层来自 YOLO11 缺陷识别结果，作为质检节点的数据来源。
- Smartbi 负责串联五类数据，原生承载全链路业务分析、多维度下钻和多类型预警。
- 订单扩展字段（物料/生产/物流）用于业务演示，基于真实推理结果构建业务场景。
- 当前工作重点不是"做一个图"，而是完成"从全链路数据串联到多维度履约预警的完整平台闭环"。
