# PCB 缺陷检测 — 基于 Ultralytics YOLO11 的工业质检项目

> 🏆 **2026年"揭榜挂帅"擂台赛参赛作品**（学生赛道 · XH-202612）
> 
> 基于 YOLO11 的 PCB（印刷电路板）缺陷检测系统，结合 Smartbi 平台实现订单履约全链路管理。

## 项目概述

本项目使用 **Ultralytics YOLO11** 深度学习模型对 PCB 制造过程中的常见缺陷进行自动检测，覆盖 5 类缺陷：

| 缺陷类型 | 英文名 | 说明 |
|---------|--------|------|
| 开路 | Open | 电路铜线断裂 |
| 短路 | Short | 不应连接的线路连通 |
| 鼠咬 | Mouse bite | 铜线边缘缺口 |
| 杂铜 | Spurious copper | 多余的铜残留 |
| 漏孔 | Missing hole | 钻孔缺失 |

## 技术栈

- **目标检测**: Ultralytics YOLO11 (yolo11n)
- **推理环境**: Python 3.8+, CPU / GPU
- **数据来源**: 真实 PCB 缺陷样本图片
- **输出格式**: CSV 检测结果 + JSON 汇总 + 看板数据

## 快速开始

### 1. 安装依赖

```bash
pip install ultralytics
```

### 2. 运行推理

```bash
python run_inference.py
```

### 3. 生成看板

```bash
python generate_dashboard.py
```

### 4. 查看结果

- `outputs/detection_results.csv` — 检测结果明细
- `outputs/detection_summary.json` — 检测汇总统计
- `outputs/quality_dashboard.csv` — 质量看板数据
- `outputs/dashboard.html` — 可视化看板页面

## 检测效果

| 指标 | 数值 |
|------|------|
| 样本图片数 | 4 张 |
| 检测缺陷总数 | 18 个 |
| 缺陷类别 | 5 类 |
| 平均置信度 | 0.4187 |
| AI 辅助复检效率提升 | 46.67% |

## 项目结构

```
├── run_inference.py        # 主推理脚本
├── generate_dashboard.py   # 看板生成脚本
├── models/                  # 预训练模型权重
│   └── yolo11n_model_copper_track.pt
├── data/
│   ├── samples/             # PCB 样本图片
│   └── templates/           # 数据模板
├── outputs/                 # 输出结果
│   ├── detection_results.csv
│   ├── detection_summary.json
│   ├── quality_dashboard.csv
│   └── dashboard.html
└── docs/                    # 项目文档
```

## 模型信息

- **基础模型**: YOLO11n (Ultralytics)
- **微调数据**: PCB 缺陷数据集
- **输入尺寸**: 960×960
- **置信度阈值**: 0.25

## 声明

本项目基于 [Ultralytics YOLO11](https://github.com/ultralytics/ultralytics)（AGPL-3.0 License）构建，PCB 样本图片来源于开源数据集，订单履约场景数据为结构化演示数据。

## 作者

- **袁帅** — 广州华立学院 计算机科学与技术 2023级
- GitHub: [@ys2005-YS-Ys](https://github.com/ys2005-YS-Ys)
