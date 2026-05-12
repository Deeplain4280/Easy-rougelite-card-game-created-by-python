import random
from game_config import (CARD_RANKS, CARD_SUITS, RANK_VALUE, SPECIAL_CARDS,
                         CARD_TYPE_PRIORITY, LEVEL_DATA)

class GameCore:
    def __init__(self):
        # 玩家状态（跨关卡保留）
        self.player_hand = []  # 玩家手牌（每关重置）
        self.player_money = 200  # 初始金币
        self.player_score = 0  # 当前关卡得分（每关重置）
        self.total_score = 0  # 累计总得分（永久保留）
        self.player_collections = []  # 持有藏品（永久保留）
        self.score_rate = 1.0  # 基础得分倍率

        # 关卡状态
        self.current_level = 1  # 初始关卡1
        self.target_score = self.get_level_target()  # 当前关卡目标分数
        self.level_reward = self.get_level_reward()  # 当前关卡通关奖励

    def get_level_target(self):
        """获取当前关卡的目标分数"""
        for level in LEVEL_DATA:
            if level["level"] == self.current_level:
                return level["target_score"]
        return 10000  # 超出预设关卡后默认高目标

    def get_level_reward(self):
        """获取当前关卡的通关金币奖励"""
        for level in LEVEL_DATA:
            if level["level"] == self.current_level:
                return level["reward_money"]
        return 500  # 超出预设关卡后默认高奖励

    def generate_card_deck(self):
        """生成标准斗地主牌组（不含大小王）"""
        deck = []
        # 生成普通牌
        for suit in CARD_SUITS:
            for rank in CARD_RANKS:
                deck.append({"suit": suit, "rank": rank, "is_special": False})
        # 随关卡提升增加特殊牌数量（难度适配）
        special_card_num = min(2 + (self.current_level - 1), 4)  # 关卡1给2张，最多4张
        special_cards_sample = random.sample(SPECIAL_CARDS, special_card_num)
        for card in special_cards_sample:
            self.player_hand.append({
                "name": card["name"],
                "desc": card["desc"],
                "type": card["type"],
                "is_special": True
            })
        return deck

    def shuffle_deck(self, deck):
        """洗牌"""
        random.shuffle(deck)
        return deck

    def deal_cards(self, deck, num=17):
        """发牌（默认17张，斗地主玩家手牌数）"""
        self.player_hand = deck[:num] + self.player_hand  # 普通牌+特殊牌
        return deck[num:]  # 返回剩余牌组

    def judge_card_type(self, cards):
        """判断出牌牌型（简化版，可扩展复杂牌型）"""
        if not cards:
            return None, 0  # 无牌出

        # 分离普通牌和特殊牌
        normal_cards = [c for c in cards if not c.get("is_special", False)]
        special_cards = [c for c in cards if c.get("is_special", False)]

        # 万能牌处理
        has_universal = any(c["type"] == "universal" for c in special_cards)
        if has_universal:
            return "炸弹", 100  # 万能牌充当炸弹

        # 仅出非万能特殊牌
        if not normal_cards:
            return "特殊牌", 50

        # 普通牌牌型判断
        ranks = [c["rank"] for c in normal_cards]
        rank_counts = {}
        for r in ranks:
            rank_counts[r] = rank_counts.get(r, 0) + 1

        # 单牌
        if len(normal_cards) == 1:
            return "单牌", RANK_VALUE[normal_cards[0]["rank"]]
        # 对子
        elif len(normal_cards) == 2 and len(rank_counts) == 1:
            return "对子", RANK_VALUE[normal_cards[0]["rank"]] * 2
        # 炸弹
        elif any(v == 4 for v in rank_counts.values()):
            bomb_rank = [k for k, v in rank_counts.items() if v == 4][0]
            return "炸弹", RANK_VALUE[bomb_rank] * 4
        # 顺子
        elif len(normal_cards) >= 5:
            rank_values = sorted([RANK_VALUE[r] for r in ranks])
            is_straight = True
            for i in range(1, len(rank_values)):
                if rank_values[i] + 1 != rank_values[i-1]:
                    is_straight = False
                    break
            if is_straight:
                return "顺子", sum(rank_values)
        # 连对
        elif len(normal_cards) >= 6 and len(normal_cards) % 2 == 0:
            pair_ranks = sorted([RANK_VALUE[r] for r in ranks if rank_counts[r] == 2])
            if len(pair_ranks) == len(normal_cards) // 2:
                is_pair_straight = True
                for i in range(1, len(pair_ranks)):
                    if pair_ranks[i] + 1 != pair_ranks[i-1]:
                        is_pair_straight = False
                        break
                if is_pair_straight:
                    return "连对", sum(pair_ranks) * 2
        # 三带一
        elif len(normal_cards) == 4:
            has_three = any(v == 3 for v in rank_counts.values())
            has_one = any(v == 1 for v in rank_counts.values())
            if has_three and has_one:
                three_rank = [k for k, v in rank_counts.items() if v == 3][0]
                return "三带一", RANK_VALUE[three_rank] * 3 + sum(RANK_VALUE[r] for r in ranks if rank_counts[r] == 1)
        # 未知牌型
        return "未知牌型", 0

    def calculate_score(self, card_type, card_value):
        """计算得分（含藏品倍率加成）"""
        if not card_type or card_type == "未知牌型":
            return 0

        # 更新得分倍率
        self.update_score_rate()

        # 牌型基础得分（按优先级加权）
        type_weight = CARD_TYPE_PRIORITY.index(card_type) + 1
        base_score = card_value * type_weight

        # 翻倍牌加成（一次性消耗）
        has_double = any(c["type"] == "score_double" for c in self.player_hand if c.get("is_special", False))
        if has_double:
            base_score *= 2
            self.player_hand = [c for c in self.player_hand if not (c.get("is_special", False) and c["type"] == "score_double")]

        # 最终得分
        final_score = int(base_score * self.score_rate)
        self.player_score += final_score
        self.total_score += final_score
        return final_score

    def update_score_rate(self):
        """根据持有藏品更新得分倍率"""
        self.score_rate = 1.0
        # 金酒之杯效果
        has_money_rate = any(c["type"] == "money_rate" for c in self.player_collections)
        if has_money_rate:
            money_rate = self.player_money // 100 * 0.1
            self.score_rate += money_rate
        # 成对化效果
        has_card_buff = any(c["type"] == "card_type_buff" for c in self.player_collections)
        if has_card_buff:
            self.score_rate += 0.2

    def check_pass_level(self):
        """判断是否通关当前关卡"""
        return self.player_score >= self.target_score

    def enter_next_level(self):
        """进入下一关（重置关卡状态，发放奖励）"""
        # 发放奖励
        self.player_money += self.level_reward
        # 推进关卡
        self.current_level += 1
        # 重置当前关卡得分和手牌
        self.player_score = 0
        self.player_hand = []
        # 更新新关卡目标和奖励
        self.target_score = self.get_level_target()
        self.level_reward = self.get_level_reward()