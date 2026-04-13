"""
NMPA 注册申报文档生成引擎
严格遵循国家药监局 CHMD 结构要求和官方模板格式

核心特性:
1. 模板驱动 - 严格按照法规模板格式生成
2. 数据一致性 - 从全局数据矩阵自动提取，避免前后矛盾
3. 章节策略化 - 不同章节采用不同生成策略
4. 可追溯性 - 所有内容均可追溯到源头数据
"""

import os
from datetime import datetime
from typing import Dict, List, Optional
from docx import Document
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT, WD_LINE_SPACING
from docx.shared import Pt, Cm, Inches
from docx.oxml.ns import qn

from .data_models import NMPA_ProductMatrix, ManagementType


class NMPA_DocumentGenerator:
    """NMPA 注册申报文档生成器"""
    
    # CHMD 完整目录结构 (严格遵循 NMPA 要求)
    CHMD_STRUCTURE = {
        "CH1 监管信息": [
            "1.1 章节目录",
            "1.2 申请表",
            "1.3 术语、缩写词列表",
            "1.4 产品列表",
            "1.5 关联文件",
            "1.6 申报前与监管机构的联系情况和沟通记录",
            "1.7 申报产品符合现行国家标准、行业标准的清单"
        ],
        "CH2 综述资料": [
            "2.1 章节目录",
            "2.2 概述",
            "2.3 产品描述",
            "2.4 适用范围和禁忌证",
            "2.5 申报产品上市历史",
            "2.6 其他需说明的内容"
        ],
        "CH3 非临床资料": [
            "3.1 章节目录",
            "3.2 产品风险管理资料",
            "3.3 医疗器械安全和性能基本原则清单",
            "3.4 产品技术要求及检验报告",
            "3.5 研究资料",
            "3.6 非临床文献",
            "3.7 稳定性研究",
            "3.8 其他资料"
        ],
        "CH4 临床评价资料": [
            "4.1 章节目录",
            "4.2 临床评价资料",
            "4.3 其他资料"
        ],
        "CH5 产品说明书和标签样稿": [
            "5.1 章节目录",
            "5.2 产品说明书",
            "5.3 标签样稿",
            "5.4 其他资料"
        ],
        "CH6 质量管理体系文件": [
            "6.1 综述",
            "6.2 章节目录",
            "6.3 生产制造信息",
            "6.4 质量管理体系程序",
            "6.5 管理职责程序",
            "6.6 资源管理程序",
            "6.7 产品实现程序",
            "6.8 质量管理体系的测量、分析和改进程序",
            "6.9 其他质量体系程序信息",
            "6.10 质量管理体系核查文件"
        ]
    }
    
    def __init__(self, product_matrix: NMPA_ProductMatrix):
        """
        初始化文档生成器
        
        Args:
            product_matrix: 全局产品数据矩阵 (Single Source of Truth)
        """
        self.product = product_matrix
        self.doc = Document()
        self._setup_document_style()
    
    def _setup_document_style(self):
        """设置符合 NMPA 公文要求的样式"""
        # 设置正文字体为宋体，小四号，1.5 倍行距
        style = self.doc.styles['Normal']
        style.font.name = 'SimSun'
        style.font.size = Pt(12)  # 小四
        style._element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
        
        # 设置段落格式
        paragraph_format = style.paragraph_format
        paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
        paragraph_format.space_after = Pt(0)
        paragraph_format.space_before = Pt(0)
        
        # 设置页面边距 (A4 纸标准)
        section = self.doc.sections[0]
        section.page_height = Cm(29.7)
        section.page_width = Cm(21.0)
        section.top_margin = Cm(3.0)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.8)
        section.right_margin = Cm(2.6)
    
    def _add_chapter_heading(self, title: str):
        """添加一级标题 (章标题)"""
        heading = self.doc.add_heading(title, level=1)
        heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run = heading.runs[0]
        run.font.name = 'Heiti'
        run.font.size = Pt(16)  # 三号
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
    
    def _add_section_heading(self, title: str):
        """添加二级标题 (节标题)"""
        heading = self.doc.add_heading(title, level=2)
        heading.alignment = WD_PARAGRAPH_ALIGNMENT.LEFT
        run = heading.runs[0]
        run.font.name = 'Heiti'
        run.font.size = Pt(14)  # 四号
        run.font.bold = True
        run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
    
    def _add_content_paragraph(self, text: str, bold_prefix: Optional[str] = None):
        """添加正文段落"""
        p = self.doc.add_paragraph()
        if bold_prefix:
            run_bold = p.add_run(bold_prefix)
            run_bold.font.bold = True
            run_bold.font.name = 'SimSun'
            run_bold._element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
            run_content = p.add_run(text)
            run_content.font.name = 'SimSun'
            run_content._element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
        else:
            run = p.add_run(text)
            run.font.name = 'SimSun'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), 'SimSun')
    
    def _build_ch1_regulatory_info(self):
        """构建 CH1 监管信息"""
        self._add_chapter_heading("CH1 监管信息")
        
        for section in self.CHMD_STRUCTURE["CH1 监管信息"]:
            self._add_section_heading(section)
            
            if section == "1.3 术语、缩写词列表":
                self._build_terminology_table()
            elif section == "1.7 申报产品符合现行国家标准、行业标准的清单":
                self._build_standards_compliance_table()
            else:
                self._add_placeholder_content(section)
    
    def _build_ch2_overview(self):
        """构建 CH2 综述资料"""
        self._add_chapter_heading("CH2 综述资料")
        
        for section in self.CHMD_STRUCTURE["CH2 综述资料"]:
            self._add_section_heading(section)
            
            if section == "2.2 概述":
                self._generate_section_2_2()
            elif section == "2.3 产品描述":
                self._generate_section_2_3()
            elif section == "2.4 适用范围和禁忌证":
                self._generate_section_2_4()
            elif section == "2.5 申报产品上市历史":
                self._generate_section_2_5()
            else:
                self._add_placeholder_content(section)
    
    def _build_ch3_non_clinical(self):
        """构建 CH3 非临床资料"""
        self._add_chapter_heading("CH3 非临床资料")
        
        for section in self.CHMD_STRUCTURE["CH3 非临床资料"]:
            self._add_section_heading(section)
            
            if section == "3.2 产品风险管理资料":
                self._generate_section_3_2()
            elif section == "3.4 产品技术要求及检验报告":
                self._generate_section_3_4()
            elif section == "3.5 研究资料":
                self._generate_section_3_5()
            else:
                self._add_placeholder_content(section)
    
    def _build_ch4_clinical(self):
        """构建 CH4 临床评价资料"""
        self._add_chapter_heading("CH4 临床评价资料")
        
        for section in self.CHMD_STRUCTURE["CH4 临床评价资料"]:
            self._add_section_heading(section)
            
            if section == "4.2 临床评价资料":
                self._generate_section_4_2()
            else:
                self._add_placeholder_content(section)
    
    def _build_ch5_labeling(self):
        """构建 CH5 产品说明书和标签样稿"""
        self._add_chapter_heading("CH5 产品说明书和标签样稿")
        
        for section in self.CHMD_STRUCTURE["CH5 产品说明书和标签样稿"]:
            self._add_section_heading(section)
            
            if section == "5.2 产品说明书":
                self._generate_section_5_2()
            else:
                self._add_placeholder_content(section)
    
    def _build_ch6_quality_system(self):
        """构建 CH6 质量管理体系文件"""
        self._add_chapter_heading("CH6 质量管理体系文件")
        
        for section in self.CHMD_STRUCTURE["CH6 质量管理体系文件"]:
            self._add_section_heading(section)
            
            if section == "6.3 生产制造信息" and self.product.manufacturing:
                self._generate_section_6_3()
            else:
                self._add_placeholder_content(section)
    
    # ==================== 具体章节生成方法 ====================
    
    def _generate_section_2_2(self):
        """生成 2.2 概述 - 严格遵循法规模板"""
        basic = self.product.basic_info
        
        content = f"""{basic.product_name}（型号规格：{basic.model_specification}）属于{basic.management_type.value}医疗器械，分类编码为{basic.classification_code}。

一、产品基本信息
1. 产品名称：{basic.product_name}
2. 型号规格：{basic.model_specification}
3. 管理类别：{basic.management_type.value}
4. 分类编码：{basic.classification_code}

二、工作原理
{basic.working_principle}

三、主要组成部分
"""
        self._add_content_paragraph(content)
        
        # 添加组件列表
        for i, component in enumerate(basic.main_components, 1):
            self._add_content_paragraph(f"{i}. {component}\n")
        
        # 关键材料
        if basic.key_materials:
            self._add_content_paragraph("\n四、主要原材料\n")
            for item in basic.key_materials:
                self._add_content_paragraph(f"• {item['component']}：{item['material']}\n")
        
        # 灭菌与有效期
        if basic.sterilization_method:
            self._add_content_paragraph(f"\n五、灭菌方式\n{basic.sterilization_method.value}\n")
        
        self._add_content_paragraph(f"\n六、有效期\n{basic.shelf_life_value}{basic.shelf_life_unit.value}\n")
    
    def _generate_section_2_3(self):
        """生成 2.3 产品描述"""
        basic = self.product.basic_info
        
        content = f"""一、产品结构组成
本产品主要由以下部分组成：
"""
        self._add_content_paragraph(content)
        for i, component in enumerate(basic.main_components, 1):
            self._add_content_paragraph(f"{i}. {component}\n")
        
        self._add_content_paragraph("\n二、产品工作原理\n")
        self._add_content_paragraph(basic.working_principle + "\n")
        
        self._add_content_paragraph("\n三、主要原材料\n")
        for item in basic.key_materials:
            self._add_content_paragraph(f"• {item['component']}采用{item['material']}制成\n")
    
    def _generate_section_2_4(self):
        """生成 2.4 适用范围和禁忌证 - 确保与说明书完全一致"""
        basic = self.product.basic_info
        
        self._add_content_paragraph("一、适用范围\n", bold_prefix="")
        self._add_content_paragraph(f"{basic.intended_use}\n")
        
        self._add_content_paragraph("\n二、适用人群\n", bold_prefix="")
        self._add_content_paragraph(f"{basic.target_population}\n")
        
        self._add_content_paragraph("\n三、禁忌证\n", bold_prefix="")
        self._add_content_paragraph(f"{basic.contraindications}\n")
    
    def _generate_section_2_5(self):
        """生成 2.5 申报产品上市历史"""
        if not self.product.market_history:
            self._add_content_paragraph("本产品为首次申报，无上市历史。\n")
            return
        
        self._add_content_paragraph("本产品上市历史如下：\n")
        for item in self.product.market_history:
            self._add_content_paragraph(
                f"• 国家/地区：{item.get('country', 'N/A')}，"
                f"批准日期：{item.get('approval_date', 'N/A')}，"
                f"状态：{item.get('status', 'N/A')}\n"
            )
    
    def _generate_section_3_2(self):
        """生成 3.2 产品风险管理资料"""
        if not self.product.risk_management:
            self._add_placeholder_content("3.2 产品风险管理资料")
            return
        
        risk = self.product.risk_management
        
        self._add_content_paragraph(f"一、风险分析依据标准\n{risk.risk_analysis_standard}\n")
        
        self._add_content_paragraph("\n二、已识别的危害\n")
        for i, hazard in enumerate(risk.identified_hazards, 1):
            self._add_content_paragraph(
                f"{i}. 危害类型：{hazard.get('hazard', 'N/A')}，"
                f"原因：{hazard.get('cause', 'N/A')}，"
                f"可能导致的伤害：{hazard.get('harm', 'N/A')}\n"
            )
        
        self._add_content_paragraph("\n三、风险控制措施\n")
        for i, measure in enumerate(risk.risk_control_measures, 1):
            self._add_content_paragraph(
                f"{i}. 措施：{measure.get('measure', 'N/A')}，"
                f"剩余风险：{measure.get('residual_risk', 'N/A')}\n"
            )
        
        self._add_content_paragraph(f"\n四、剩余风险可接受性\n剩余风险是否可接受：{'是' if risk.residual_risk_acceptable else '否'}\n")
        
        self._add_content_paragraph(f"\n五、受益 - 风险分析结论\n{risk.benefit_risk_conclusion}\n")
    
    def _generate_section_3_4(self):
        """生成 3.4 产品技术要求及检验报告"""
        if not self.product.technical_requirements:
            self._add_placeholder_content("3.4 产品技术要求及检验报告")
            return
        
        self._add_content_paragraph("一、产品技术要求\n")
        
        # 创建技术要求表格
        table = self.doc.add_table(rows=1, cols=6)
        table.style = 'Table Grid'
        
        # 表头
        headers = ['编号', '项目名称', '检验方法', '接受标准', '检验结果', '结论']
        for i, header in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = header
            cell.paragraphs[0].runs[0].font.bold = True
        
        # 填充数据
        for req in self.product.technical_requirements:
            row = table.add_row().cells
            row[0].text = req.requirement_id
            row[1].text = req.item_name
            row[2].text = req.test_method
            row[3].text = req.acceptance_criteria
            row[4].text = req.test_result
            row[5].text = req.conclusion
    
    def _generate_section_3_5(self):
        """生成 3.5 研究资料"""
        if not self.product.performance_studies:
            self._add_placeholder_content("3.5 研究资料")
            return
        
        for i, study in enumerate(self.product.performance_studies, 1):
            self._add_content_paragraph(f"\n研究{i}: {study.study_type}\n")
            self._add_content_paragraph(f"依据标准：{study.study_standard}\n")
            self._add_content_paragraph(f"样本数量：{study.study_samples}\n")
            self._add_content_paragraph(f"研究结果：{study.study_results}\n")
            self._add_content_paragraph(f"研究结论：{study.conclusion}\n")
            self._add_content_paragraph("-" * 50 + "\n")
    
    def _generate_section_4_2(self):
        """生成 4.2 临床评价资料"""
        if not self.product.clinical_evaluation:
            self._add_placeholder_content("4.2 临床评价资料")
            return
        
        clinical = self.product.clinical_evaluation
        
        self._add_content_paragraph(f"一、临床评价路径\n{clinical.evaluation_pathway}\n")
        
        if clinical.predicate_device:
            self._add_content_paragraph("\n二、对比器械信息\n")
            for key, value in clinical.predicate_device.items():
                self._add_content_paragraph(f"• {key}: {value}\n")
        
        if clinical.substantial_equivalence:
            self._add_content_paragraph(f"\n三、等同性论证\n{clinical.substantial_equivalence}\n")
        
        self._add_content_paragraph(f"\n四、临床数据总结\n{clinical.clinical_data_summary}\n")
        self._add_content_paragraph(f"\n五、临床评价结论\n{clinical.clinical_conclusion}\n")
    
    def _generate_section_5_2(self):
        """生成 5.2 产品说明书 - 严格遵循 6 号令要求"""
        basic = self.product.basic_info
        
        # 确保与 2.4 章节完全一致
        self._add_content_paragraph("【产品名称】\n")
        self._add_content_paragraph(f"通用名称：{basic.product_name}\n")
        self._add_content_paragraph(f"型号规格：{basic.model_specification}\n\n")
        
        self._add_content_paragraph("【预期用途】\n")
        self._add_content_paragraph(f"{basic.intended_use}\n\n")
        
        self._add_content_paragraph("【禁忌证】\n")
        self._add_content_paragraph(f"{basic.contraindications}\n\n")
        
        self._add_content_paragraph("【注意事项】\n")
        self._add_content_paragraph("1. 本品一次性使用，用后请立即销毁，禁止重复使用。\n")
        self._add_content_paragraph("2. 包装破损、保护套脱落或损坏的产品禁止使用。\n")
        self._add_content_paragraph("3. 请在有效期内使用。\n\n")
        
        self._add_content_paragraph("【储存条件】\n")
        self._add_content_paragraph(f"{basic.storage_conditions}\n\n")
        
        self._add_content_paragraph("【有效期】\n")
        self._add_content_paragraph(f"{basic.shelf_life_value}{basic.shelf_life_unit.value}\n\n")
        
        if self.product.manufacturing:
            mfg = self.product.manufacturing
            self._add_content_paragraph("【生产企业信息】\n")
            self._add_content_paragraph(f"生产企业：{mfg.manufacturer_name}\n")
            self._add_content_paragraph(f"生产地址：{mfg.manufacturer_address}\n")
            self._add_content_paragraph(f"生产许可证号：{mfg.production_license}\n")
    
    def _generate_section_6_3(self):
        """生成 6.3 生产制造信息"""
        if not self.product.manufacturing:
            self._add_placeholder_content("6.3 生产制造信息")
            return
        
        mfg = self.product.manufacturing
        
        self._add_content_paragraph(f"一、生产企业名称\n{mfg.manufacturer_name}\n")
        self._add_content_paragraph(f"\n二、生产地址\n{mfg.manufacturer_address}\n")
        self._add_content_paragraph(f"\n三、生产许可证号\n{mfg.production_license}\n")
        self._add_content_paragraph(f"\n四、质量体系证书编号\n{mfg.quality_system_cert}\n")
        
        if mfg.clean_room_class:
            self._add_content_paragraph(f"\n五、洁净室级别\n{mfg.clean_room_class}\n")
        
        self._add_content_paragraph("\n六、生产工艺流程\n")
        for i, process in enumerate(mfg.production_process, 1):
            self._add_content_paragraph(f"{i}. {process}\n")
        
        self._add_content_paragraph("\n七、关键生产设备\n")
        for i, equipment in enumerate(mfg.key_equipment, 1):
            self._add_content_paragraph(f"{i}. {equipment}\n")
    
    # ==================== 辅助方法 ====================
    
    def _build_terminology_table(self):
        """构建术语表"""
        if not self.product.terminology:
            self._add_content_paragraph("暂无术语和缩写词。\n")
            return
        
        table = self.doc.add_table(rows=1, cols=3)
        table.style = 'Table Grid'
        
        # 表头
        headers = ['术语/缩写词', '定义', '来源标准']
        for i, header in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = header
            cell.paragraphs[0].runs[0].font.bold = True
        
        # 填充数据
        for term in self.product.terminology:
            row = table.add_row().cells
            row[0].text = term.term
            row[1].text = term.definition
            row[2].text = term.source or "N/A"
    
    def _build_standards_compliance_table(self):
        """构建符合标准清单"""
        if not self.product.standards_compliance:
            self._add_content_paragraph("暂无符合标准清单。\n")
            return
        
        table = self.doc.add_table(rows=1, cols=2)
        table.style = 'Table Grid'
        
        # 表头
        headers = ['序号', '标准名称']
        for i, header in enumerate(headers):
            cell = table.rows[0].cells[i]
            cell.text = header
            cell.paragraphs[0].runs[0].font.bold = True
        
        # 填充数据
        for i, standard in enumerate(self.product.standards_compliance, 1):
            row = table.add_row().cells
            row[0].text = str(i)
            row[1].text = standard
    
    def _add_placeholder_content(self, section_name: str):
        """添加占位符内容"""
        self._add_content_paragraph(f"[{section_name} 内容待补充]\n")
    
    def generate_full_document(self) -> Document:
        """生成完整的 CHMD 结构文档"""
        # 添加封面
        self._add_cover_page()
        
        # 逐章生成
        self._build_ch1_regulatory_info()
        self.doc.add_page_break()
        
        self._build_ch2_overview()
        self.doc.add_page_break()
        
        self._build_ch3_non_clinical()
        self.doc.add_page_break()
        
        self._build_ch4_clinical()
        self.doc.add_page_break()
        
        self._build_ch5_labeling()
        self.doc.add_page_break()
        
        self._build_ch6_quality_system()
        
        return self.doc
    
    def _add_cover_page(self):
        """添加封面页"""
        # 标题
        title = self.doc.add_paragraph()
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        title_run = title.add_run("医疗器械注册申报资料\n")
        title_run.font.name = 'Heiti'
        title_run.font.size = Pt(22)  # 二号
        title_run.font.bold = True
        title_run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
        
        # 产品名称
        product_para = self.doc.add_paragraph()
        product_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        product_run = product_para.add_run(f"产品名称：{self.product.basic_info.product_name}\n")
        product_run.font.name = 'Heiti'
        product_run.font.size = Pt(16)  # 三号
        product_run.font.bold = True
        product_run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
        
        # 申报单位
        if self.product.manufacturing:
            company_para = self.doc.add_paragraph()
            company_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
            company_run = company_para.add_run(f"申报单位：{self.product.manufacturing.manufacturer_name}\n")
            company_run.font.name = 'Heiti'
            company_run.font.size = Pt(14)  # 四号
            company_run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
        
        # 日期
        date_para = self.doc.add_paragraph()
        date_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        date_run = date_para.add_run(f"申报日期：{datetime.now().strftime('%Y年%m月%d日')}\n")
        date_run.font.name = 'Heiti'
        date_run.font.size = Pt(14)
        date_run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
        
        # 版本号
        version_para = self.doc.add_paragraph()
        version_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        version_run = version_para.add_run(f"文档版本：V{self.product.document_version}\n")
        version_run.font.name = 'Heiti'
        version_run.font.size = Pt(12)
        version_run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Heiti')
        
        self.doc.add_page_break()
    
    def export(self, filepath: str):
        """导出文档"""
        # 确保目录存在
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)
        
        self.doc.save(filepath)
        print(f"✅ NMPA 注册申报资料已成功生成：{filepath}")
        print(f"   产品名称：{self.product.basic_info.product_name}")
        print(f"   文档版本：V{self.product.document_version}")
        print(f"   生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
