"""初始化数据库：建表 + 种子数据（可重复执行，先清后插）。

包含：
- 四分类字典；
- 演示账号（admin / user1 / user2）；
- 10 篇分类知识文章；
- 300+ 条逼真识别测试记录（近 90 天、四分类分布、置信度 0.55~0.98）。

运行方式（在 backend 目录下）：
    python scripts/init_db.py
"""
import os
import sys
import json
import random
from datetime import datetime, timedelta

# 把 backend 目录加入 sys.path，便于直接运行脚本
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from app import create_app
from app.extensions import db
from app.models import User, DetectRecord, GarbageCategory, KnowledgeArticle, OperationLog
from app.core.categories import CATEGORY_META

random.seed(20261204)


def seed_categories():
    """写入四分类字典。"""
    for meta in CATEGORY_META:
        cat = GarbageCategory(
            code=meta["code"], name=meta["name"], color=meta["color"],
            icon=meta["icon"], description=meta["description"],
            disposal_tip=meta["disposal_tip"], examples=meta["examples"],
            sort_order=meta["sort_order"], status=1,
        )
        db.session.add(cat)
    db.session.flush()
    return {c.code: c for c in GarbageCategory.query.all()}


def seed_users():
    """写入演示账号。"""
    admin = User(username="admin", nickname="系统管理员", role="admin",
                 phone="13800000000", email="admin@example.com", points=128, status=1)
    admin.set_password("admin123")
    user1 = User(username="user1", nickname="环保小卫士", role="user",
                 phone="13911112222", email="user1@example.com", points=56, status=1)
    user1.set_password("123456")
    user2 = User(username="user2", nickname="分类新手", role="user",
                 phone="13933334444", email="user2@example.com", points=21, status=1)
    user2.set_password("123456")
    db.session.add_all([admin, user1, user2])
    db.session.flush()
    return {u.username: u for u in User.query.all()}


# 知识文章正文（简单 HTML 段落，便于前端渲染）
ARTICLES = [
    {
        "code": "recyclable", "title": "塑料瓶、易拉罐为什么要压扁再投放？",
        "summary": "清洁干燥的饮料瓶、金属罐属于可回收物，压扁后能大幅节省回收容器空间，也便于运输压缩。",
        "content": "<p>塑料瓶、易拉罐在投放前建议先倒空残留液体并简单冲洗，然后压扁。压扁后的容器体积更小，"
                   "回收车辆可以装载更多，降低运输与压缩成本。</p><p>需要注意：被油污、食物残渣严重污染的塑料包装，"
                   "已经失去回收价值，应归入其他垃圾。</p><p>常见可回收物还包括：纸箱、报纸、旧衣物、玻璃瓶、金属罐头等。"
                   "投放时请保持干燥清洁，避免与厨余垃圾混放。</p>",
    },
    {
        "code": "recyclable", "title": "纸张回收的常见误区：沾了油的纸还能回收吗？",
        "summary": "纸张是典型可回收物，但被油污、水渍浸透的纸张纤维已被破坏，通常只能作为其他垃圾处理。",
        "content": "<p>干净的纸箱、报纸、书本、快递纸盒都属于可回收物。拆快递时尽量把胶带、泡沫单独分出，"
                   "纸盒压扁捆扎后投放。</p><p>误区一：沾了食用油的外卖纸袋仍可回收。实际上油污会污染整批纸浆，"
                   "这类纸张应投入其他垃圾。</p><p>误区二：卫生纸、纸巾可以回收。由于纤维过短且常被污染，"
                   "它们不属于可回收物。</p>",
    },
    {
        "code": "kitchen", "title": "厨余垃圾投放前为什么要沥干水分？",
        "summary": "沥干水分、破袋投放，既能减少渗滤液产生，也能避免厨余垃圾污染可回收物。",
        "content": "<p>菜叶、果皮、剩饭剩菜、鱼骨、茶渣、蛋壳都属于厨余垃圾。投放前请尽量沥干汤水，"
                   "并把塑料袋破开后将厨余倒入厨余垃圾桶，塑料袋另行归入其他垃圾。</p><p>大量水分会增加垃圾重量、"
                   "产生渗滤液，也会让可回收物受潮变脏。</p><p>例外提示：大棒骨、椰子壳、榴莲壳等质地坚硬、"
                   "难以腐烂的外壳，通常归入其他垃圾。</p>",
    },
    {
        "code": "kitchen", "title": "剩菜剩饭怎么分才正确？",
        "summary": "剩饭剩菜属于厨余垃圾，但其中的骨头、贝壳需要按软硬区分，油污餐具要单独处理。",
        "content": "<p>吃剩的米饭、面条、蔬菜、水果残渣、鱼骨等都可以投入厨余垃圾。</p><p>需要区分的是："
                   "小鱼刺、鸡骨易腐烂，归入厨余；猪大骨、牛骨等坚硬难腐的骨头，以及扇贝壳、生蚝壳，"
                   "通常归入其他垃圾。</p><p>外卖餐盒若被严重油污污染，难以清洗回收，应作为其他垃圾处理；"
                   "清洁的餐盒可冲洗后投入可回收物。</p>",
    },
    {
        "code": "hazardous", "title": "废电池、过期药品为什么必须单独投放？",
        "summary": "有害垃圾含有重金属或有毒化学成分，混入普通垃圾会污染土壤与水源，需要专门安全处置。",
        "content": "<p>废充电电池、纽扣电池、过期药品、灯管、油漆桶、杀虫剂容器等都属于有害垃圾。</p>"
                   "<p>废电池中的重金属若随生活垃圾填埋，可能渗入地下水；过期药品中的化学成分也会危害环境。"
                   "因此请投放到小区专门的有害垃圾收集点，不要随意丢弃。</p><p>投放过期药品时建议连同包装一并投放，"
                   "避免药片散落；破损的灯管、化学品容器要妥善包裹，防止泄漏。</p>",
    },
    {
        "code": "hazardous", "title": "家里这些容易被忽略的有害垃圾",
        "summary": "除了电池药品，水银温度计、指甲油、染发剂、过期杀虫剂等也属于需要特殊处理的有害垃圾。",
        "content": "<p>很多家庭会把一些有害垃圾误投到其他垃圾中。常见易被忽略的包括：水银温度计、血压计，"
                   "指甲油与洗甲水，染发剂，过期杀虫剂、消毒剂，以及废弃荧光灯管。</p><p>这些物品含有汞、"
                   "有机溶剂或有毒成分，破碎后可能挥发或渗漏。请集中收集后投放至有害垃圾收集容器。</p>",
    },
    {
        "code": "other", "title": "纸巾、湿巾为什么属于其他垃圾？",
        "summary": "卫生纸、湿巾、尿不湿等纤维过短或被污染，不具备回收价值，也不易腐烂，归入其他垃圾。",
        "content": "<p>很多人以为纸类都能回收，但卫生纸、面巾纸、湿巾由于纤维短、遇水即碎，且常被体液污染，"
                   "无法进入纸浆回收流程，属于其他垃圾。</p><p>尿不湿、卫生巾、一次性餐具、烟头、尘土、"
                   "破碎陶瓷、烟蒂等同样归入其他垃圾。</p><p>投放时尽量沥干、装袋扎紧，避免散落和异味扩散。</p>",
    },
    {
        "code": "other", "title": "分不清属于哪一类时，应该怎么投？",
        "summary": "当物品既不可回收、又非易腐厨余、也不具有害成分时，稳妥做法是投入其他垃圾。",
        "content": "<p>生活中总有一些难以判断的杂物。判断顺序可以参考：是否清洁干燥、可回收再利用？"
                   "是否易腐烂的生物质？是否含有毒有害成分？三者都不属于时，归入其他垃圾。</p><p>例如："
                   "破损的陶瓷碗、脏污的毛巾、一次性筷子、烟蒂、灰尘、扫出的杂物等，都属于其他垃圾。</p>"
                   "<p>拿不准时可以借助本系统的拍照识别功能，上传图片即可获得类别建议与处置要点。</p>",
    },
    {
        "code": "recyclable", "title": "旧衣物、旧织物属于哪一类？",
        "summary": "干净的旧衣物、床单、布艺属于可回收物，可通过旧衣回收箱或捐赠渠道再利用。",
        "content": "<p>清洗干净、完好的旧衣服、裤子、床单、毛巾等织物属于可回收物，可投入旧衣回收箱，"
                   "或通过公益捐赠、二手流转渠道再利用。</p><p>严重破损、沾满油污或霉烂的织物，已无回收价值，"
                   "应归入其他垃圾。</p><p>投放前建议叠放整齐，避免受潮发霉。</p>",
    },
    {
        "code": "kitchen", "title": "茶渣、咖啡渣和蛋壳怎么处理？",
        "summary": "茶渣、咖啡渣、蛋壳都是常见厨余垃圾，沥干后即可投放，也可堆肥资源化利用。",
        "content": "<p>泡茶剩下的茶叶渣、咖啡渣、鸡蛋壳都属于易腐烂的厨余垃圾，沥干后投入厨余垃圾桶即可。</p>"
                   "<p>这些有机质也适合家庭堆肥，发酵后可作为花草肥料。注意咖啡滤纸、茶包袋若为复合材质，"
                   "难以腐烂时应归入其他垃圾。</p>",
    },
    {
        "code": "recyclable", "title": "玻璃瓶、金属罐回收前要做哪些准备？",
        "summary": "玻璃瓶、易拉罐、金属罐头属于可回收物，倒空冲洗、去除瓶盖标签后投放，避免残留液体污染。",
        "content": "<p>玻璃瓶、易拉罐、金属罐头盒等清洁干燥后都属于可回收物。投放前请倒空残留饮品，简单冲洗，"
                   "金属罐压扁节省空间。</p><p>瓶盖、瓶身标签一般可随瓶一同回收；严重破碎的玻璃请用纸包裹后"
                   "投入其他垃圾，避免划伤分拣人员。</p>",
    },
    {
        "code": "kitchen", "title": "大骨棒、硬贝壳为什么不归厨余？",
        "summary": "猪牛大骨、椰子壳、榴莲壳、扇贝壳等坚硬难腐，易损坏堆肥设备，通常归入其他垃圾。",
        "content": "<p>不少家庭把大骨棒、硬贝壳随手丢进厨余桶。实际上这类物品质地坚硬、难以腐烂，"
                   "在堆肥和厌氧处理过程中不易分解，还可能损坏处理设备。</p><p>因此猪牛大骨、椰子壳、"
                   "榴莲壳、菠萝壳、扇贝壳、生蚝壳等一般归入其他垃圾；小鱼骨、鸡骨、蛋壳等易腐小件"
                   "仍属厨余垃圾。</p>",
    },
    {
        "code": "hazardous", "title": "锂电池、充电电池应该投放到哪里？",
        "summary": "手机电池、充电宝、充电电池属于有害垃圾，切勿戳破焚烧，应投至专门的电池回收点。",
        "content": "<p>手机锂电池、充电宝、笔记本电池、充电电池、纽扣电池都属于有害垃圾。这类电池内含重金属"
                   "与电解液，破损后可能短路发热甚至起火。</p><p>请勿自行拆解、戳破或投入火中。应保持绝缘"
                   "（电极端可贴胶带），投放至小区有害垃圾收集容器或专门的电池回收点；废弃充电宝同样按"
                   "有害垃圾处理。</p>",
    },
    {
        "code": "other", "title": "被污染的塑料袋、复合包装怎么分？",
        "summary": "沾有油污、食物残渣的塑料袋和复合包装袋失去回收价值，应归入其他垃圾。",
        "content": "<p>干净的塑料袋、饮料瓶可以回收，但被油污、酱汁、食物残渣污染后，已经无法再利用，"
                   "清洗成本也高于回收价值，应归入其他垃圾。</p><p>零食复合包装袋、外卖餐袋、镀膜纸袋等"
                   "多层复合材料同样难以分拣回收，通常投入其他垃圾。</p>",
    },
    {
        "code": "recyclable", "title": "快递纸箱、气泡膜该怎么回收？",
        "summary": "快递纸箱压扁捆扎后属可回收物；气泡膜、泡沫垫尽量清洁干燥后随包装材料一同回收。",
        "content": "<p>拆快递后，纸箱应拆平、压扁，去除胶带和面单后捆扎，投入可回收物或快递回收箱。</p>"
                   "<p>气泡膜、泡沫填充垫清洁干燥时可作为塑料包装回收；被油污污染、破损严重的则归入其他垃圾。"
                   "纸箱上的快递面单建议撕除，保护个人信息。</p>",
    },
    {
        "code": "kitchen", "title": "果皮果核、过期食品如何分类？",
        "summary": "新鲜果皮果核、剩饭剩菜属厨余；过期的干货、罐头、调味品按材质与污染情况区分投放。",
        "content": "<p>苹果皮、香蕉皮、西瓜皮、果核等新鲜生物质属于厨余垃圾，沥干后投放。</p><p>过期的米面、"
                   "干货、粮食也可归入厨余；过期罐头、瓶装调味品倒出内容物后，容器按可回收物清洗回收；"
                   "变质严重、包装破损的，整体按其他垃圾处理。</p>",
    },
    {
        "code": "other", "title": "家庭垃圾分类常见误区盘点",
        "summary": "纸巾可回收、大骨归厨余、电池都回收——这些常见判断其实都不准确，一文厘清。",
        "content": "<p>误区一：纸巾、卫生纸是纸就能回收。实际上纤维过短且常被污染，属其他垃圾。</p>"
                   "<p>误区二：大骨棒、硬贝壳归厨余。它们难腐烂，应归其他垃圾。</p>"
                   "<p>误区三：所有电池都能回收。普通一次电池现已低汞化可归其他垃圾，充电电池、锂电池、"
                   "纽扣电池属有害垃圾，需单独投放。</p><p>分类拿不准时，可用本系统拍照识别获取建议。</p>",
    },
    {
        "code": "hazardous", "title": "过期化妆品、油漆涂料属于哪类垃圾？",
        "summary": "过期指甲油、染发剂、油漆桶、杀虫剂容器残留化学成分，均需按有害垃圾单独处置。",
        "content": "<p>过期指甲油、洗甲水、染发剂、烫发剂，以及用完的油漆桶、稀料瓶、杀虫剂和消毒剂容器，"
                   "残留有机溶剂或有毒成分，属于有害垃圾。</p><p>投放前尽量盖紧瓶盖、保持包装完整，避免挥发"
                   "泄漏；空容器也不要随意压扁戳破，一并投入有害垃圾收集点。</p>",
    },
]


def seed_articles(category_map):
    for idx, art in enumerate(ARTICLES, start=1):
        cat = category_map[art["code"]]
        article = KnowledgeArticle(
            title=art["title"], category_id=cat.id, cover=None,
            summary=art["summary"], content=art["content"],
            views=random.randint(20, 320), status=1,
            created_at=datetime.now() - timedelta(days=random.randint(1, 80)),
        )
        db.session.add(article)
    db.session.flush()


def _random_box(w, h):
    bw = random.uniform(0.2, 0.4) * w
    bh = random.uniform(0.2, 0.4) * h
    x1 = random.uniform(0, max(1, w - bw))
    y1 = random.uniform(0, max(1, h - bh))
    return {"x1": round(x1, 1), "y1": round(y1, 1),
            "x2": round(min(w, x1 + bw), 1), "y2": round(min(h, y1 + bh), 1)}


def seed_records(users, category_map):
    """生成 320 条左右逼真识别记录。"""
    codes = list(category_map.keys())
    usernames = ["admin", "user1", "user2"]
    total = 320
    for i in range(total):
        owner = users[random.choices(usernames, weights=[2, 5, 3])[0]]
        main_code = random.choices(codes, weights=[3, 3, 1, 3])[0]
        main_cat = category_map[main_code]
        # 1~3 个目标
        n_items = random.choice([1, 1, 2, 2, 3])
        items = []
        w, h = 640, 480
        for j in range(n_items):
            code = main_code if j == 0 else random.choice(codes)
            meta = next(m for m in CATEGORY_META if m["code"] == code)
            conf = round(random.uniform(0.55, 0.98), 3)
            items.append({
                "categoryCode": code,
                "categoryName": meta["name"],
                "confidence": conf,
                "box": _random_box(w, h),
            })
        # 主类别取最高置信度
        main = max(items, key=lambda x: x["confidence"])
        day_offset = random.randint(0, 89)
        created = datetime.now() - timedelta(
            days=day_offset, hours=random.randint(0, 23), minutes=random.randint(0, 59))
        record = DetectRecord(
            user_id=owner.id,
            image_url="",
            result_url=None,
            image_name=f"垃圾照片_{i + 1}.jpg",
            category_id=category_map[main["categoryCode"]].id,
            category_code=main["categoryCode"],
            category_name=main["categoryName"],
            confidence=main["confidence"],
            boxes_count=len(items),
            result_json=json.dumps(items, ensure_ascii=False),
            source=random.choice(["upload", "upload", "upload", "camera"]),
            created_at=created,
        )
        db.session.add(record)
    db.session.flush()


def main():
    app = create_app()
    with app.app_context():
        # 先清后插，保证幂等
        db.session.query(DetectRecord).delete()
        db.session.query(KnowledgeArticle).delete()
        db.session.query(OperationLog).delete()
        db.session.query(User).delete()
        db.session.query(GarbageCategory).delete()
        db.session.commit()

        category_map = seed_categories()
        users = seed_users()
        seed_articles(category_map)
        seed_records(users, category_map)
        db.session.commit()

        record_count = DetectRecord.query.count()
        article_count = KnowledgeArticle.query.count()
        user_count = User.query.count()
        print("=" * 50)
        print("数据库初始化完成")
        print(f"  用户账号：{user_count} 个")
        print(f"  知识文章：{article_count} 篇")
        print(f"  识别记录：{record_count} 条")
        print("  默认账号：")
        print("    管理员 admin / admin123")
        print("    普通用户 user1 / 123456")
        print("    普通用户 user2 / 123456")
        print("=" * 50)


if __name__ == "__main__":
    main()
