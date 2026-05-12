import random
from tkinter import messagebox
from game_config import SHOP_ITEMS, SPECIAL_CARDS

class ShopSystem:
    def __init__(self, game_core):
        self.game_core = game_core  # 关联游戏核心，获取玩家状态
        self.shop_items = []  # 当前商店商品
        self.refresh_shop()  # 初始刷新商品

    def refresh_shop(self):
        """刷新商店商品（随机3件，Roguelike特性）"""
        self.shop_items = random.sample(SHOP_ITEMS, 3)

    def buy_item(self, item):
        """购买商品（判断金币、生效效果）"""
        # 金币不足判断
        if self.game_core.player_money < item["price"]:
            messagebox.showwarning("金币不足", f"你的金币只有{self.game_core.player_money}，无法购买{item['name']}！")
            return False

        # 扣除金币
        self.game_core.player_money -= item["price"]

        # 按商品类型生效效果
        if item["type"] == "money_box":
            money_get = random.randint(20, 80)
            self.game_core.player_money += money_get
            messagebox.showinfo("购买成功", f"打开金币宝箱，获得{money_get}金币！")
        elif item["type"] == "unlock_special":
            # 解锁万能牌
            universal_card = [c for c in SPECIAL_CARDS if c["type"] == "universal"][0]
            self.game_core.player_hand.append({
                "name": universal_card["name"],
                "desc": universal_card["desc"],
                "type": universal_card["type"],
                "is_special": True
            })
            messagebox.showinfo("购买成功", f"解锁{universal_card['name']}，已加入手牌！")
        else:
            # 加入藏品列表（永久生效）
            self.game_core.player_collections.append(item)
            messagebox.showinfo("购买成功", f"获得藏品{item['name']}：{item['desc']}")

        return True