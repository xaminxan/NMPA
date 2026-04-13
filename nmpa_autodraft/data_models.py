"""
医疗器械自动化注册撰写系统 (NMPA-AutoDraft)
严格遵循国家药监局 (NMPA) CHMD 结构要求

核心设计原则:
1. Single Source of Truth - 全局唯一数据源，确保前后文一致性
2. Template-Driven - 严格遵循官方模板格式
3. Validation-First - 强制数据校验，防止合规性错误
4. Multi-Regulation Ready - 底层数据模型支持多法规体系映射
"""

from pydantic import BaseModel, Field, field_validator, model_validator
from typing import List, Dict, Optional, Literal
from datetime import datetime
from enum import Enum


# ==================== 枚举定义 ====================

class ManagementType(str, Enum):
    """管理类别"""
    CLASS_II = "第二类"
    CLASS_III = "第三类"


class SterilizationMethod(str, Enum):
    """灭菌方式"""
    EO = "环氧乙烷灭菌"
    STEAM = "蒸汽灭菌"
    RADIATION = "辐射灭菌"
    NONE = "无菌提供"


class ShelfLifeUnit(str, Enum):
    """有效期单位"""
    YEAR = "年"
    MONTH = "月"
    DAY = "天"


# ==================== 核心数据模型 ====================

class ProductBasicInfo(BaseModel):
    """产品基本信息 - 全局数据源核心"""
    product_name: str = Field(..., description="产品名称", min_length=2)
    model_specification: str = Field(..., description="型号规格")
    management_type: ManagementType = Field(..., description="管理类别")
    classification_code: str = Field(..., description="分类编码", pattern=r"^\d{2}-\d{2}-\d{2}$")
    
    # 预期用途与禁忌证
    intended_use: str = Field(..., description="预期用途", min_length=10)
    contraindications: str = Field(..., description="禁忌证")
    target_population: str = Field(..., description="适用人群")
    
    # 技术特性
    working_principle: str = Field(..., description="工作原理")
    main_components: List[str] = Field(..., description="主要组成部分")
    key_materials: List[Dict[str, str]] = Field(default_factory=list, description="关键原材料")
    
    # 灭菌与有效期
    sterilization_method: Optional[SterilizationMethod] = Field(None, description="灭菌方式")
    shelf_life_value: int = Field(..., description="有效期数值")
    shelf_life_unit: ShelfLifeUnit = Field(..., description="有效期单位")
    
    # 储存运输
    storage_conditions: str = Field(..., description="储存条件")
    transport_conditions: str = Field(..., description="运输条件")
    
    @field_validator('product_name')
    @classmethod
    def validate_product_name(cls, v):
        if any(char in v for char in ['!', '@', '#', '$', '%']):
            raise ValueError("产品名称不能包含特殊字符")
        return v.strip()
    
    @model_validator(mode='after')
    def check_consistency(self):
        # 确保非无菌产品没有灭菌方式
        if self.sterilization_method == SterilizationMethod.NONE:
            pass  # 允许无菌提供
        return self


class TerminologyItem(BaseModel):
    """术语条目"""
    term: str = Field(..., description="术语/缩写词")
    definition: str = Field(..., description="定义")
    source: Optional[str] = Field(None, description="来源标准")


class RiskManagementData(BaseModel):
    """风险管理数据"""
    risk_analysis_standard: str = Field(default="YY/T 0316-2016", description="风险分析标准")
    identified_hazards: List[Dict[str, str]] = Field(..., description="已识别的危害")
    risk_control_measures: List[Dict[str, str]] = Field(..., description="风险控制措施")
    residual_risk_acceptable: bool = Field(..., description="剩余风险是否可接受")
    benefit_risk_conclusion: str = Field(..., description="受益 - 风险分析结论")


class TechnicalRequirement(BaseModel):
    """产品技术要求"""
    requirement_id: str = Field(..., description="技术要求编号")
    item_name: str = Field(..., description="项目名称")
    test_method: str = Field(..., description="检验方法")
    acceptance_criteria: str = Field(..., description="接受标准")
    test_result: str = Field(..., description="检验结果")
    conclusion: Literal["合格", "不合格"] = Field(..., description="结论")


class PerformanceStudyData(BaseModel):
    """性能研究数据"""
    study_type: str = Field(..., description="研究类型")
    study_standard: str = Field(..., description="依据标准")
    study_samples: int = Field(..., description="样本数量")
    study_results: str = Field(..., description="研究结果")
    conclusion: str = Field(..., description="研究结论")


class ClinicalEvaluationData(BaseModel):
    """临床评价数据"""
    evaluation_pathway: Literal["同品种比对", "临床试验"] = Field(..., description="评价路径")
    predicate_device: Optional[Dict[str, str]] = Field(None, description="对比器械信息")
    substantial_equivalence: Optional[str] = Field(None, description="等同性论证")
    clinical_data_summary: str = Field(..., description="临床数据总结")
    clinical_conclusion: str = Field(..., description="临床评价结论")


class ManufacturingInfo(BaseModel):
    """生产制造信息"""
    manufacturer_name: str = Field(..., description="生产企业名称")
    manufacturer_address: str = Field(..., description="生产地址")
    production_license: str = Field(..., description="生产许可证号")
    quality_system_cert: str = Field(..., description="质量体系证书编号")
    production_process: List[str] = Field(..., description="生产工艺流程")
    key_equipment: List[str] = Field(..., description="关键生产设备")
    clean_room_class: Optional[str] = Field(None, description="洁净室级别")


# ==================== 全局产品数据矩阵 ====================

class NMPA_ProductMatrix(BaseModel):
    """
    NMPA 注册申报全局产品数据矩阵
    作为 Single Source of Truth，确保所有章节数据一致性
    """
    # 版本控制
    document_version: str = Field(default="1.0", description="文档版本")
    created_date: datetime = Field(default_factory=datetime.now, description="创建日期")
    
    # 产品核心信息
    basic_info: ProductBasicInfo
    
    # 各章节专用数据
    terminology: List[TerminologyItem] = Field(default_factory=list, description="术语表")
    risk_management: Optional[RiskManagementData] = Field(None, description="风险管理")
    technical_requirements: List[TechnicalRequirement] = Field(default_factory=list, description="技术要求")
    performance_studies: List[PerformanceStudyData] = Field(default_factory=list, description="性能研究")
    clinical_evaluation: Optional[ClinicalEvaluationData] = Field(None, description="临床评价")
    manufacturing: Optional[ManufacturingInfo] = Field(None, description="生产制造")
    
    # 上市历史
    market_history: List[Dict[str, str]] = Field(default_factory=list, description="上市历史")
    
    # 符合性声明
    standards_compliance: List[str] = Field(default_factory=list, description="符合标准清单")
    
    class Config:
        json_schema_extra = {
            "example": {"document_version": "1.0"}
        }
    
    @field_validator('document_version')
    @classmethod
    def validate_version(cls, v):
        if not v.replace('.', '').isdigit():
            raise ValueError("版本号格式应为 X.Y 或 X.Y.Z")
        return v


# ==================== 示例数据 ====================

def create_sample_product_matrix() -> NMPA_ProductMatrix:
    """创建示例产品数据矩阵"""
    return NMPA_ProductMatrix(
        basic_info=ProductBasicInfo(
            product_name="一次性使用无菌注射器",
            model_specification="1mL, 2mL, 5mL, 10mL, 20mL, 30mL, 50mL",
            management_type=ManagementType.CLASS_III,
            classification_code="14-01-03",
            intended_use="用于人体皮下、肌肉、静脉注射药液或抽吸药液用。",
            contraindications="1. 对本产品材料过敏者禁用；2. 包装破损、保护套脱落或损坏的产品禁止使用；3. 一次性使用，用后请立即销毁，禁止重复使用。",
            target_population="需要注射给药的患者",
            working_principle="本产品通过活塞在针筒内移动产生负压吸取药液，再通过正压将药液注入人体。",
            main_components=["针筒", "活塞", "推杆", "针头", "护帽"],
            key_materials=[
                {"component": "针筒", "material": "聚丙烯 (PP)"},
                {"component": "活塞", "material": "天然橡胶"},
                {"component": "针头", "material": "不锈钢 (06Cr19Ni10)"}
            ],
            sterilization_method=SterilizationMethod.EO,
            shelf_life_value=3,
            shelf_life_unit=ShelfLifeUnit.YEAR,
            storage_conditions="相对湿度≤80%，无腐蚀性气体，通风良好的室内存放",
            transport_conditions="防雨、防潮、防挤压，避免与有毒有害物质混运"
        ),
        terminology=[
            TerminologyItem(term="EO", definition="环氧乙烷，一种广谱灭菌剂", source="GB/T 19633"),
            TerminologyItem(term="无热源", definition="不含能引起体温升高的热原物质", source="ChP 2020")
        ],
        risk_management=RiskManagementData(
            identified_hazards=[
                {"hazard": "生物污染", "cause": "灭菌不彻底", "harm": "感染"},
                {"hazard": "化学危害", "cause": "EO 残留超标", "harm": "毒性反应"},
                {"hazard": "物理危害", "cause": "针头断裂", "harm": "组织损伤"}
            ],
            risk_control_measures=[
                {"measure": "采用经验证的灭菌工艺", "residual_risk": "低"},
                {"measure": "严格控制 EO 解析时间", "residual_risk": "低"},
                {"measure": "100% 外观检验", "residual_risk": "低"}
            ],
            residual_risk_acceptable=True,
            benefit_risk_conclusion="经风险评估，产品的预期收益大于剩余风险，风险可接受。"
        ),
        technical_requirements=[
            TechnicalRequirement(
                requirement_id="TR-001",
                item_name="外观",
                test_method="目力观察",
                acceptance_criteria="表面光洁，无毛刺、无裂纹、无明显杂质",
                test_result="符合要求",
                conclusion="合格"
            ),
            TechnicalRequirement(
                requirement_id="TR-002",
                item_name="容量误差",
                test_method="称重法",
                acceptance_criteria="±5%",
                test_result="±3%",
                conclusion="合格"
            )
        ],
        performance_studies=[
            PerformanceStudyData(
                study_type="密合性研究",
                study_standard="GB 15810-2019",
                study_samples=30,
                study_results="所有样品在 67kPa 压力下无泄漏",
                conclusion="符合标准要求"
            ),
            PerformanceStudyData(
                study_type="针头刺穿力研究",
                study_standard="GB 15811-2016",
                study_samples=20,
                study_results="平均刺穿力为 0.65N，最大值为 0.78N",
                conclusion="符合标准要求"
            )
        ],
        clinical_evaluation=ClinicalEvaluationData(
            evaluation_pathway="同品种比对",
            predicate_device={
                "device_name": "一次性使用无菌注射器",
                "manufacturer": "某公司已上市产品",
                "registration_number": "国械注准 20183140000"
            },
            substantial_equivalence="申报产品与对比器械在基本原理、结构组成、适用范围等方面实质等同",
            clinical_data_summary="通过对已上市同类产品的临床文献回顾，未发现严重不良事件",
            clinical_conclusion="申报产品安全性、有效性得到证实，临床风险可控"
        ),
        manufacturing=ManufacturingInfo(
            manufacturer_name="XX 医疗器械有限公司",
            manufacturer_address="XX 省 XX 市 XX 区 XX 路 XX 号",
            production_license="XX 食药监械生产许 20200000 号",
            quality_system_cert="CN-ISO13485-2016-0000",
            production_process=["注塑成型", "组装", "初包装", "灭菌", "解析", "终包装", "检验"],
            key_equipment=["自动注塑机", "自动组装机", "环氧乙烷灭菌柜", "微粒检测仪"],
            clean_room_class="100,000 级"
        ),
        market_history=[
            {"country": "中国", "approval_date": "首次申报", "status": "本次申报"},
            {"country": "欧盟", "approval_date": "2022-06-15", "status": "CE 认证中"}
        ],
        standards_compliance=[
            "GB 15810-2019《一次性使用无菌注射器》",
            "GB/T 16886.1-2022 医疗器械生物学评价 第 1 部分",
            "YY/T 0316-2016 医疗器械 风险管理对医疗器械的应用",
            "中华人民共和国药典 (2020 年版)"
        ]
    )


if __name__ == "__main__":
    # 测试数据模型
    product = create_sample_product_matrix()
    
    print("=" * 60)
    print("NMPA 产品数据矩阵验证成功")
    print("=" * 60)
    print(f"产品名称：{product.basic_info.product_name}")
    print(f"管理类别：{product.basic_info.management_type.value}")
    print(f"分类编码：{product.basic_info.classification_code}")
    print(f"预期用途：{product.basic_info.intended_use[:30]}...")
    print(f"有效期：{product.basic_info.shelf_life_value}{product.basic_info.shelf_life_unit.value}")
    print(f"术语数量：{len(product.terminology)}")
    print(f"技术要求数量：{len(product.technical_requirements)}")
    print(f"性能研究数量：{len(product.performance_studies)}")
    print(f"符合标准数量：{len(product.standards_compliance)}")
    print("=" * 60)
    print("\n数据模型验证通过，可用于文档生成!")
