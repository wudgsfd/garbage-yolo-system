"""四分类元数据集中维护（前后端通过 code 对齐，避免类别顺序错位）。

顺序必须与训练 data.yaml 一致：0 recyclable, 1 kitchen, 2 hazardous, 3 other。
"""

CATEGORY_META = [
    {
        "code": "recyclable",
        "name": "可回收物",
        "color": "#3B82F6",
        "icon": "recycle",
        "description": "适宜回收利用、资源化循环利用的废弃物，如纸张、塑料、玻璃、金属、织物等。",
        "disposal_tip": "清洁干燥后投放，瓶罐压扁节省空间；被污染的纸张、塑料袋应归入其他垃圾。",
        "examples": "纸箱、报纸、塑料瓶、易拉罐、玻璃瓶、旧衣物、金属罐",
        "sort_order": 1,
    },
    {
        "code": "kitchen",
        "name": "厨余垃圾",
        "color": "#22C55E",
        "icon": "kitchen",
        "description": "易腐烂的生物质生活废弃物，包括剩菜剩饭、果皮果核、菜叶菜根、茶渣蛋壳等。",
        "disposal_tip": "沥干水分，袋装破袋投放；大骨棒、椰子壳等难腐蚀的硬壳归入其他垃圾。",
        "examples": "菜叶、果皮、鱼骨、剩饭剩菜、茶渣、蛋壳",
        "sort_order": 2,
    },
    {
        "code": "hazardous",
        "name": "有害垃圾",
        "color": "#EF4444",
        "icon": "hazard",
        "description": "对人体健康或自然环境造成直接或潜在危害，需要特殊安全处理的废弃物。",
        "disposal_tip": "单独投放至有害垃圾收集容器，避免破损泄漏；过期药品连同包装一并投放。",
        "examples": "废电池、过期药品、灯管、油漆桶、杀虫剂容器",
        "sort_order": 3,
    },
    {
        "code": "other",
        "name": "其他垃圾",
        "color": "#6B7280",
        "icon": "other",
        "description": "除可回收物、厨余垃圾、有害垃圾之外，难以回收的生活垃圾。",
        "disposal_tip": "难以辨识、污染严重且无回收价值的废弃物，一并投入其他垃圾收集容器。",
        "examples": "烟头、纸巾、湿巾、破陶瓷、尿不湿、尘土、一次性餐具",
        "sort_order": 4,
    },
]

# code -> meta 快捷映射
META_BY_CODE = {m["code"]: m for m in CATEGORY_META}
# 类别索引（按顺序）-> code
INDEX_TO_CODE = [m["code"] for m in CATEGORY_META]
