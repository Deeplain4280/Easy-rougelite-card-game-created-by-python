import tkinter as tk
from tkinter import messagebox
import os
from PIL import Image, ImageTk
from game_core import GameCore
from shop_system import ShopSystem

class GameGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Rouge斗地主 - 单人闯关模式")
        self.root.geometry("1200x700")

        # 初始化游戏核心和商店
        self.game_core = GameCore()
        self.shop_system = ShopSystem(self.game_core)

        # 资源路径配置
        self.assets_path = "./assets"
        self.cards_path = os.path.join(self.assets_path, "cards")
        self.specials_path = os.path.join(self.assets_path, "specials")
        self.collections_path = os.path.join(self.assets_path, "collections")

        # 图片尺寸配置
        self.card_img_size = (80, 120)
        self.collection_img_size = (60, 60)

        # 三类资源命名映射
        self.rank_to_num = {
            'A': '1', '2': '2', '3': '3', '4': '4', '5': '5',
            '6': '6', '7': '7', '8': '8', '9': '9', '10': '10',
            'J': '11', 'Q': '12', 'K': '13'
        }
        self.suit_to_abbr = {
            '♠': 's', '♥': 'h', '♣': 'c', '♦': 'd'
        }
        self.special_type_to_img = {
            'universal': 'universal.png',
            'double_rank': 'double_rank.png',
            'score_double': 'score_double.png'
        }
        self.collection_type_to_img = {
            'money_rate': 'money_rate.png',
            'card_type_buff': 'card_buff.png',
            'unlock_special': 'unlock_special.png',
            'money_box': 'gold_box.png'
        }

        # 初始化手牌
        self.init_cards()

        # 选中的牌管理（修复：不再用dict作为键）
        self.selected_cards = []  # 仍存储card字典，不影响原有逻辑
        # 键：卡牌唯一标识（字符串），值：(card字典, 按钮对象)
        self.card_btn_dict = {}

        # 创建界面组件
        self.create_widgets()
        self.update_player_status()
        self.show_player_hand()

    def init_cards(self):
        """初始化手牌"""
        deck = self.game_core.generate_card_deck()
        deck = self.game_core.shuffle_deck(deck)
        self.game_core.deal_cards(deck)

    def get_card_unique_key(self, card):
        """
        核心修复：为每个卡牌生成唯一可哈希标识（字符串）
        :param card: 卡牌字典
        :return: 唯一字符串键
        """
        if card.get("is_special", False):
            # 特殊牌：用 type + 随机标识（避免同类型特殊牌重复，此处用id临时替代，可优化）
            return f"special_{card['type']}_{id(card)}"
        else:
            # 普通牌：用 suit + rank 作为唯一标识（无重复）
            return f"normal_{card['suit']}_{card['rank']}"

    def load_image(self, img_path, img_size):
        """通用图片加载方法"""
        placeholder_path = os.path.join(self.assets_path, "placeholder.png")
        try:
            image = Image.open(img_path).convert("RGBA")
            image = image.resize(img_size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(image)
        except (FileNotFoundError, IOError):
            try:
                placeholder = Image.open(placeholder_path).convert("RGBA")
                placeholder = placeholder.resize(img_size, Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(placeholder)
            except:
                blank_img = Image.new("RGBA", img_size, (255, 255, 255, 0))
                return ImageTk.PhotoImage(blank_img)

    def get_card_img_path(self, card):
        """获取普通牌/特殊牌图片路径"""
        if card.get("is_special", False):
            special_type = card["type"]
            img_filename = self.special_type_to_img.get(special_type, f"{special_type}.png")
            return os.path.join(self.specials_path, img_filename)
        else:
            original_suit = card["suit"]
            original_rank = card["rank"]
            suit_abbr = self.suit_to_abbr.get(original_suit, "s")
            rank_num = self.rank_to_num.get(original_rank, "2")
            card_filename = f"{rank_num}_{suit_abbr}.png"
            return os.path.join(self.cards_path, card_filename)

    def get_collection_img_path(self, collection_type):
        """获取藏品图片路径"""
        img_filename = self.collection_type_to_img.get(collection_type, f"{collection_type}.png")
        return os.path.join(self.collections_path, img_filename)

    def create_widgets(self):
        """创建界面组件（含横向滚动条）"""
        # 顶部状态区
        self.status_frame = tk.Frame(self.root, bd=2, relief=tk.GROOVE)
        self.status_frame.pack(pady=10, fill=tk.X, padx=20)

        self.level_label = tk.Label(self.status_frame, text="关卡：1", font=("Arial", 12, "bold"))
        self.level_label.pack(side=tk.LEFT, padx=20, pady=5)
        self.target_label = tk.Label(self.status_frame, text="本关目标：500分", font=("Arial", 12))
        self.target_label.pack(side=tk.LEFT, padx=20, pady=5)
        self.score_label = tk.Label(self.status_frame, text="当前得分：0", font=("Arial", 12))
        self.score_label.pack(side=tk.LEFT, padx=20, pady=5)
        self.total_score_label = tk.Label(self.status_frame, text="累计总得分：0", font=("Arial", 12))
        self.total_score_label.pack(side=tk.LEFT, padx=20, pady=5)
        self.money_label = tk.Label(self.status_frame, text="金币：200", font=("Arial", 12))
        self.money_label.pack(side=tk.LEFT, padx=20, pady=5)
        self.rate_label = tk.Label(self.status_frame, text="得分倍率：1.0x", font=("Arial", 12))
        self.rate_label.pack(side=tk.LEFT, padx=20, pady=5)

        # 手牌展示区（带横向滚动条）
        self.hand_frame = tk.Frame(self.root, bd=2, relief=tk.GROOVE)
        self.hand_frame.pack(pady=10, fill=tk.BOTH, padx=20, expand=True)

        self.hand_title = tk.Label(
            self.hand_frame,
            text="你的手牌（点击选择出牌，可多选；选中后边框变红）",
            font=("Arial", 12, "bold")
        )
        self.hand_title.pack(pady=5)

        # 横向滚动条
        self.card_scrollbar = tk.Scrollbar(self.hand_frame, orient=tk.HORIZONTAL)
        self.card_scrollbar.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=5)

        # Canvas承载容器
        self.card_canvas = tk.Canvas(
            self.hand_frame,
            xscrollcommand=self.card_scrollbar.set,
            height=self.card_img_size[1] + 40
        )
        self.card_canvas.pack(side=tk.TOP, fill=tk.X, padx=20, pady=5)
        self.card_scrollbar.config(command=self.card_canvas.xview)

        # 内部Frame
        self.cards_inner_frame = tk.Frame(self.card_canvas)
        self.card_canvas_window = self.card_canvas.create_window(
            (0, 0), window=self.cards_inner_frame, anchor=tk.NW
        )
        self.cards_inner_frame.bind(
            "<Configure>",
            lambda e: self.card_canvas.configure(scrollregion=self.card_canvas.bbox("all"))
        )

        # 操作按钮区
        self.btn_frame = tk.Frame(self.root)
        self.btn_frame.pack(pady=10)

        self.play_btn = tk.Button(
            self.btn_frame, text="出牌得分", font=("Arial", 12), width=10, command=self.play_cards
        )
        self.play_btn.pack(side=tk.LEFT, padx=10)
        self.shop_btn = tk.Button(
            self.btn_frame, text="进入商店", font=("Arial", 12), width=10, command=self.open_shop
        )
        self.shop_btn.pack(side=tk.LEFT, padx=10)
        self.refresh_btn = tk.Button(
            self.btn_frame, text="刷新手牌", font=("Arial", 12), width=10, command=self.refresh_hand
        )
        self.refresh_btn.pack(side=tk.LEFT, padx=10)

    def update_player_status(self):
        """更新玩家状态"""
        self.level_label.config(text=f"关卡：{self.game_core.current_level}")
        self.target_label.config(text=f"本关目标：{self.game_core.target_score}分")
        self.score_label.config(text=f"当前得分：{self.game_core.player_score}")
        self.total_score_label.config(text=f"累计总得分：{self.game_core.total_score}")
        self.money_label.config(text=f"金币：{self.game_core.player_money}")
        self.rate_label.config(text=f"得分倍率：{self.game_core.score_rate:.1f}x")

    def show_player_hand(self):
        """展示手牌（核心修复：使用唯一标识作为键）"""
        # 清空原有内容
        for widget in self.cards_inner_frame.winfo_children():
            widget.destroy()
        self.card_btn_dict.clear()

        # 遍历手牌生成按钮
        for card in self.game_core.player_hand:
            # 1. 获取卡牌唯一标识
            card_key = self.get_card_unique_key(card)
            # 2. 加载图片
            card_img_path = self.get_card_img_path(card)
            card_img = self.load_image(card_img_path, self.card_img_size)
            # 3. 创建按钮
            card_btn = tk.Button(
                self.cards_inner_frame,
                image=card_img,
                bd=2,
                relief=tk.FLAT,
                command=lambda c=card: self.select_card(c)
            )
            card_btn.image = card_img
            card_btn.pack(side=tk.LEFT, padx=5, pady=10)
            # 4. 存储映射：唯一标识 → (卡牌字典, 按钮对象)
            self.card_btn_dict[card_key] = (card, card_btn)

        # 更新滚动范围
        self.card_canvas.configure(scrollregion=self.card_canvas.bbox("all"))

    def get_card_key_by_card(self, card):
        """根据卡牌字典，反向获取其唯一标识"""
        for key, (c, btn) in self.card_btn_dict.items():
            # 特殊牌：比较type和id（避免同类型重复）
            if card.get("is_special", False):
                if c.get("is_special") and c["type"] == card["type"] and id(c) == id(card):
                    return key
            # 普通牌：比较suit和rank
            else:
                if not c.get("is_special") and c["suit"] == card["suit"] and c["rank"] == card["rank"]:
                    return key
        return None

    def select_card(self, card):
        """选择/取消选择卡牌（适配修复后的映射）"""
        # 1. 获取卡牌唯一标识
        card_key = self.get_card_key_by_card(card)
        if not card_key or card_key not in self.card_btn_dict:
            return
        # 2. 获取按钮对象
        _, card_btn = self.card_btn_dict[card_key]

        if card not in self.selected_cards:
            # 选中卡牌
            self.selected_cards.append(card)
            card_btn.config(bd=3, relief=tk.RAISED, highlightbackground="red", highlightcolor="red")
            card_display = card.get('name') or f"{card['suit']}{card['rank']}"
            messagebox.showinfo("选中卡牌", f"已选中：{card_display}")
        else:
            # 取消选中
            self.selected_cards.remove(card)
            card_btn.config(bd=2, relief=tk.FLAT, highlightbackground="gray", highlightcolor="gray")
            card_display = card.get('name') or f"{card['suit']}{card['rank']}"
            messagebox.showinfo("取消选中", f"已取消：{card_display}")

    def play_cards(self):
        """出牌得分（适配修复后的映射）"""
        if not self.selected_cards:
            messagebox.showwarning("无牌选中", "请先点击手牌选择要出的牌！")
            return

        # 判断牌型
        card_type, card_value = self.game_core.judge_card_type(self.selected_cards)
        if card_type == "未知牌型" or not card_type:
            messagebox.showwarning("无效牌型", "你选择的牌不符合斗地主牌型规则，请重新选择！")
            return

        # 计算得分
        score_gain = self.game_core.calculate_score(card_type, card_value)
        messagebox.showinfo(
            "出牌成功",
            f"牌型：{card_type}\n本次得分：{score_gain}\n当前关卡得分：{self.game_core.player_score}"
        )

        # 移除已出牌和按钮
        for card in self.selected_cards:
            # 获取唯一标识
            card_key = self.get_card_key_by_card(card)
            if not card_key:
                continue
            # 移除手牌
            if card in self.game_core.player_hand:
                self.game_core.player_hand.remove(card)
            # 销毁按钮
            _, card_btn = self.card_btn_dict[card_key]
            card_btn.destroy()
            # 从映射中删除
            del self.card_btn_dict[card_key]

        # 重置选中状态
        self.selected_cards = []

        # 更新界面
        self.update_player_status()
        self.show_player_hand()

        # 通关判断
        if self.game_core.check_pass_level():
            if messagebox.askyesno(
                "恭喜通关！",
                f"第{self.game_core.current_level}关已通关！\n是否进入下一关？"
            ):
                self.game_core.enter_next_level()
                self.init_cards()
                self.update_player_status()
                self.show_player_hand()
            else:
                self.root.quit()

    def open_shop(self):
        """打开商店"""
        shop_window = tk.Toplevel(self.root)
        shop_window.title("游戏商店 - 藏品购买")
        shop_window.geometry("600x400")

        shop_title = tk.Label(
            shop_window,
            text="当前商品（点击购买，藏品跨关卡保留）",
            font=("Arial", 12, "bold")
        )
        shop_title.pack(pady=10)

        for item in self.shop_system.shop_items:
            item_main_frame = tk.Frame(shop_window, bd=1, relief=tk.SUNKEN)
            item_main_frame.pack(pady=8, fill=tk.X, padx=30)

            # 藏品图片
            coll_type = item["type"]
            coll_img_path = self.get_collection_img_path(coll_type)
            coll_img = self.load_image(coll_img_path, self.collection_img_size)
            coll_img_label = tk.Label(item_main_frame, image=coll_img)
            coll_img_label.image = coll_img
            coll_img_label.pack(side=tk.LEFT, padx=10, pady=8)

            # 藏品信息
            item_info_frame = tk.Frame(item_main_frame)
            item_info_frame.pack(side=tk.LEFT, padx=10, pady=8)

            item_name_label = tk.Label(
                item_info_frame,
                text=f"{item['name']}（{item['price']}金币）",
                font=("Arial", 10, "bold")
            )
            item_name_label.pack(anchor=tk.W, pady=2)

            item_desc_label = tk.Label(
                item_info_frame,
                text=f"效果：{item['desc']}",
                font=("Arial", 9),
                wraplength=300
            )
            item_desc_label.pack(anchor=tk.W, pady=2)

            # 购买按钮
            buy_btn = tk.Button(
                item_main_frame,
                text="购买",
                font=("Arial", 10),
                width=8,
                command=lambda i=item, w=shop_window: self.buy_shop_item(i, w)
            )
            buy_btn.pack(side=tk.RIGHT, padx=10, pady=8)

        # 刷新按钮
        refresh_shop_btn = tk.Button(
            shop_window,
            text="刷新商品",
            font=("Arial", 12),
            command=lambda w=shop_window: self.refresh_shop_items(w)
        )
        refresh_shop_btn.pack(pady=10)

    def buy_shop_item(self, item, shop_window):
        """购买藏品"""
        success = self.shop_system.buy_item(item)
        if success:
            self.update_player_status()
            self.refresh_shop_items(shop_window)

    def refresh_shop_items(self, shop_window):
        """刷新商店"""
        for widget in shop_window.winfo_children():
            widget.destroy()
        self.shop_system.refresh_shop()
        self.open_shop()

    def refresh_hand(self):
        """刷新手牌"""
        self.game_core.player_hand = []
        self.init_cards()
        self.show_player_hand()
        messagebox.showinfo("刷新成功", "手牌已重新刷新！")