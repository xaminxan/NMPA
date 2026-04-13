# NMPA 医疗器械自动化注册撰写系统

## 项目简介

**NMPA-AutoDraft** 是一款面向医疗器械注册专员（RA）及研发团队的本地化智能文档装配与撰写引擎。通过输入结构化的"产品核心参数矩阵"，自动生成符合国家药监局（NMPA）CHMD (Table of Contents of Medical Device) 结构要求的注册资料初稿（Word 格式）。

## 核心特性

### 1. Single Source of Truth（全局唯一数据源）
- 基于 Pydantic 构建强类型数据模型
- 所有章节内容均从同一数据源提取，彻底避免前后文矛盾
- 强制数据校验，防止合规性错误

### 2. 严格遵循法规模板
- 完整实现 CH1-CH6 六大章节结构
- 符合 NMPA 公文格式要求（宋体小四、1.5 倍行距、A4 纸）
- 关键章节（如 2.4 适用范围、5.2 说明书）确保内容完全一致

### 3. 差异化生成策略
| 章节 | 生成策略 |
|------|----------|
| CH1 监管信息 | 静态模板 + 规则填充 |
| CH2 综述资料 | 结构化数据自动组装 |
| CH3 非临床资料 | 表格化技术要求 + 研究数据汇总 |
| CH4 临床评价 | 同品种比对逻辑框架 |
| CH5 说明书标签 | 严格遵循 6 号令格式 |
| CH6 质量体系 | 企业体系文件映射 |

### 4. 多法规体系就绪
底层数据模型设计支持未来扩展至：
- 美国 FDA 510(k) / PMA
- 欧盟 CE MDR
- 其他海外市场

## 快速开始

### 安装依赖

```bash
pip install pydantic python-docx
```

### 基本使用

```python
from nmpa_autodraft.data_models import create_sample_product_matrix, NMPA_ProductMatrix
from nmpa_autodraft.document_generator import NMPA_DocumentGenerator

# 方法 1: 使用示例数据
product = create_sample_product_matrix()

# 方法 2: 自定义产品数据
product = NMPA_ProductMatrix(
    basic_info={...},  # 填写产品信息
    terminology=[...],
    # ... 其他字段
)

# 生成文档
generator = NMPA_DocumentGenerator(product)
doc = generator.generate_full_document()
generator.export("output/My_Product_NMPA_Submission.docx")
```

## 项目结构

```
nmpa_autodraft/
├── __init__.py           # 包初始化
├── data_models.py        # Pydantic 数据模型定义
├── document_generator.py # Word 文档生成引擎
└── templates/            # (预留) 法规模板文件
```

## 生成的文档结构

系统严格按照 NMPA CHMD 格式生成以下六大章节：

### CH1 监管信息
- 1.3 术语、缩写词列表 ✓
- 1.7 符合标准清单 ✓

### CH2 综述资料
- 2.2 概述 ✓
- 2.3 产品描述 ✓
- 2.4 适用范围和禁忌证 ✓
- 2.5 申报产品上市历史 ✓

### CH3 非临床资料
- 3.2 产品风险管理资料 ✓
- 3.4 产品技术要求及检验报告 ✓
- 3.5 研究资料 ✓

### CH4 临床评价资料
- 4.2 临床评价资料 ✓

### CH5 产品说明书和标签样稿
- 5.2 产品说明书 ✓

### CH6 质量管理体系文件
- 6.3 生产制造信息 ✓

> ✓ 表示已实现自动化生成，其他章节为占位符待补充

## 质量保证

### 数据一致性保障
- ✅ 2.4 适用范围与 5.2 说明书完全一致
- ✅ 2.3 产品描述与 3.4 技术要求参数统一
- ✅ 所有数据均可追溯到源头数据矩阵

### 合规性校验
- 产品名称不含特殊字符
- 分类编码格式校验（XX-XX-XX）
- 版本号格式校验（X.Y.Z）
- 必填字段强制验证

## 技术栈

- **Python 3.10+**
- **Pydantic V2**: 数据验证与序列化
- **python-docx**: Word 文档生成

## 注意事项

1. **本系统生成的是申报资料初稿**，仍需 RA 专业人员审核确认
2. **占位符章节**需要手动补充具体内容
3. **法规更新**时需及时更新模板和校验规则

## 许可证

本项目仅供医疗器械注册专业人士参考使用。使用前请确保符合所在机构的合规要求。
