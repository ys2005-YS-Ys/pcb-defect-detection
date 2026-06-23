# 根据评审建议的整改清单

## ✅ 已完成整改

- [x] 项目主线已从"工业质检 YOLO Demo"重构为"基于 Smartbi 的订单全流程透明化管理与履约风险预警平台"
- [x] 已重写项目简介、学生赛道申报方案、成果展示页、单页 PPT 文案和视频脚本
- [x] 已明确平台闭环：数据收集→ETL清洗→数据建模→BI分析+可视化→AI洞察报告
- [x] 已将 YOLO11 降级为质检环节的质量感知节点，Smartbi 升级为全链路分析核心
- [x] 已新建订单履约主表 + 物料/生产/物流三张节点事件表（共5张数据表）
- [x] 已扩展 Smartbi 看板规划为6个页面（履约全景/节点超时/物料缺料/生产偏差/质检异常/物流延迟）
- [x] 已重写 AI 辅助决策案例，从质检根因分析改为全链路履约预警案例
- [x] 已补充订单履约维度的量化指标（履约节点覆盖、风险预警类型、看板页数等）
- [x] 已删除不兼容的旧 CSV 模板（detection_results_template.csv、quality_dashboard_template.csv）
- [x] 已更新配置文件 inspection_demo.yaml 为订单履约视角
- [x] 已更新数据来源合规声明，补充订单履约扩展数据说明

## 🔴 P0 — 必须立即修复

- [ ] **在 Smartbi 中搭建6个原生看板页并截图**：这是替代独立 HTML 看板的关键步骤
  - 参考 `docs/smartbi_native_dashboard_deliverable.md` 中的看板设计方案
  - 参考 `docs/smartbi_actual_run_record.md` 中的环境配置
- [ ] **补充核心算法指标**：mAP@0.5 / mAP@0.5:0.95 / Precision / Recall / F1-Score
  - 已有验证脚本 `scripts/validate_model.py`，需准备标注数据集后运行
  - 推荐数据集：DeepPCB（https://github.com/tangsanli5201/DeepPCB）

## 🟡 P1 — 强烈建议完成

- [ ] **录制3分钟演示视频**：按照 `docs/challenge_pitch_cn_script.txt` 新脚本录制
  - 核心展示 Smartbi 操作流程与履约全链路数据钻取
- [ ] **增加真实样本数量**：当前仅 5 张真实 PCB 图片，建议扩充到 20-50 张
- [ ] **提高模型置信度**：当前平均置信度 0.4187，建议用 DeepPCB 数据集重新训练
- [ ] **补充推理速度指标**：单张图片推理耗时（ms），通过 `validate_model.py --benchmark` 获取

## 🟢 P2 — 锦上添花

- [ ] **更新生成脚本**：`run_real_pcb_inference.py` 新增物料/生产/物流表输出函数
- [ ] **更新 README.md**：统一数据口径，补充订单履约相关描述
- [ ] **填写项目元信息**：学校名称、团队名称、指导教师
- [ ] **展示 Smartbi AI 功能**：智能问数、智能报告生成等
- [ ] **更新 final_showcase_index.html**：标题和内容改为订单履约平台

## 推荐执行顺序

1. 在 Smartbi 中手动搭建6个原生看板页并截图（P0，最关键的交付物）
2. 准备 DeepPCB 数据集，运行 `train_pcb_model.py` 训练模型
3. 运行 `validate_model.py` 获取核心算法指标
4. 录制3分钟演示视频
5. 扩充真实样本图片数量
6. 重新生成 PPT、报告和视频
