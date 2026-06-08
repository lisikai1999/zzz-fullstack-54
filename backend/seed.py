from database import engine, SessionLocal, Base
from models import Product, BoxType, PalletSpec

Base.metadata.create_all(bind=engine)

db = SessionLocal()

products = [
    Product(name="蓝牙音箱", sku="BT-SPK-001", length=150, width=80, height=70, weight=350, max_load_capacity=5000, is_fragile=False, orientation_constraint="any"),
    Product(name="陶瓷花瓶", sku="VASE-001", length=120, width=120, height=250, weight=800, max_load_capacity=500, is_fragile=True, orientation_constraint="this_side_up"),
    Product(name="笔记本电脑", sku="LAPTOP-001", length=360, width=250, height=25, weight=1800, max_load_capacity=2000, is_fragile=True, orientation_constraint="this_side_up"),
    Product(name="运动鞋盒", sku="SHOE-001", length=330, width=200, height=120, weight=900, max_load_capacity=8000, is_fragile=False, orientation_constraint="any"),
    Product(name="书籍套装", sku="BOOK-SET-001", length=240, width=170, height=150, weight=2500, max_load_capacity=15000, is_fragile=False, orientation_constraint="this_side_up"),
    Product(name="保温杯", sku="FLASK-001", length=75, width=75, height=260, weight=380, max_load_capacity=3000, is_fragile=False, orientation_constraint="any"),
    Product(name="手机壳", sku="CASE-001", length=160, width=80, height=12, weight=45, max_load_capacity=10000, is_fragile=False, orientation_constraint="any"),
    Product(name="键盘", sku="KB-001", length=440, width=140, height=40, weight=650, max_load_capacity=3000, is_fragile=False, orientation_constraint="this_side_up"),
    Product(name="玻璃杯套装", sku="GLASS-SET-001", length=300, width=200, height=120, weight=1600, max_load_capacity=800, is_fragile=True, orientation_constraint="this_side_up"),
    Product(name="充电宝", sku="POWERBANK-001", length=140, width=70, height=25, weight=280, max_load_capacity=20000, is_fragile=False, orientation_constraint="any"),
]

box_types = [
    BoxType(name="小型快递盒", inner_length=250, inner_width=200, inner_height=150, max_weight=5000, cost=2.5),
    BoxType(name="中型快递盒", inner_length=400, inner_width=300, inner_height=250, max_weight=10000, cost=4.0),
    BoxType(name="大型快递盒", inner_length=500, inner_width=400, inner_height=350, max_weight=20000, cost=6.5),
    BoxType(name="特大快递盒", inner_length=600, inner_width=500, inner_height=450, max_weight=30000, cost=9.0),
]

pallet_specs = [
    PalletSpec(name="欧标托盘 EUR", length=1200, width=800, max_stack_height=1800, max_weight=1000000),
    PalletSpec(name="美标托盘 US", length=1219, width=1016, max_stack_height=1800, max_weight=1000000),
]

for item in products + box_types + pallet_specs:
    db.merge(item)

db.commit()
db.close()
print("Seed data loaded successfully.")
