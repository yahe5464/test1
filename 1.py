"""
RPG 战斗模拟器 - 文本冒险风格
功能：选择职业，与怪物战斗，获得金币，升级属性，购买药水。
包含：角色类、怪物类、技能系统、商店、回合制战斗。
"""

import random
import sys
import time
from typing import List, Dict, Optional

# ---------- 全局颜色定义（用于终端美化，Windows 可能需要开启 ANSI 支持）----------
COLOR_RESET = "\033[0m"
COLOR_RED = "\033[91m"
COLOR_GREEN = "\033[92m"
COLOR_YELLOW = "\033[93m"
COLOR_BLUE = "\033[94m"
COLOR_MAGENTA = "\033[95m"
COLOR_CYAN = "\033[96m"


def color_text(text: str, color: str) -> str:
    """给文本添加颜色，如果终端不支持则返回原文本"""
    return f"{color}{text}{COLOR_RESET}"


# ---------- 技能类 ----------
class Skill:
    """技能：名称、伤害倍率、消耗魔法值"""
    def __init__(self, name: str, damage_mult: float, mp_cost: int, description: str):
        self.name = name
        self.damage_mult = damage_mult
        self.mp_cost = mp_cost
        self.description = description

    def __repr__(self):
        return f"{self.name} (伤害×{self.damage_mult}, 消耗{self.mp_cost}MP)"


# 预定义技能库
BASIC_ATTACK = Skill("普通攻击", 1.0, 0, "基础攻击，无消耗")
FIREBALL = Skill("火球术", 1.8, 12, "对单体造成1.8倍魔法伤害")
HEAL = Skill("治疗术", 0.0, 15, "恢复自身20~40生命值")  # 特殊标志
THUNDER = Skill("雷击", 2.2, 20, "强力单体伤害")


# ---------- 角色类 ----------
class Character:
    """角色基类"""
    def __init__(self, name: str, hp: int, max_hp: int, mp: int, max_mp: int,
                 attack: int, defense: int, magic: int, level: int = 1):
        self.name = name
        self.hp = hp
        self.max_hp = max_hp
        self.mp = mp
        self.max_mp = max_mp
        self.attack = attack
        self.defense = defense
        self.magic = magic
        self.level = level
        self.exp = 0
        self.gold = 100

    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, damage: int) -> int:
        """计算减伤后的实际伤害，返回实际造成的伤害值"""
        actual_damage = max(1, damage - self.defense // 2)
        self.hp -= actual_damage
        if self.hp < 0:
            self.hp = 0
        return actual_damage

    def heal(self, amount: int) -> int:
        """恢复生命，返回实际恢复量"""
        old_hp = self.hp
        self.hp = min(self.max_hp, self.hp + amount)
        return self.hp - old_hp

    def restore_mp(self, amount: int) -> int:
        old_mp = self.mp
        self.mp = min(self.max_mp, self.mp + amount)
        return self.mp - old_mp

    def use_skill(self, skill: Skill, target: 'Character') -> int:
        """使用技能，返回造成伤害（如果是治疗则返回治疗量，并对自己使用）"""
        if self.mp < skill.mp_cost:
            print(color_text(f"MP不足！需要 {skill.mp_cost} MP", COLOR_RED))
            return 0
        self.mp -= skill.mp_cost
        if skill.name == "治疗术":
            heal_amount = random.randint(20, 40)
            actual = self.heal(heal_amount)
            print(color_text(f"{self.name} 使用 {skill.name}，恢复了 {actual} 生命值！", COLOR_GREEN))
            return -actual  # 负数表示治疗，后续逻辑特殊处理
        else:
            # 伤害技能
            base_damage = int(self.magic * skill.damage_mult) if skill.mp_cost > 0 else self.attack
            # 随机波动 ±10%
            damage = int(base_damage * random.uniform(0.9, 1.1))
            actual_damage = target.take_damage(damage)
            print(color_text(f"{self.name} 使用 {skill.name} 对 {target.name} 造成 {actual_damage} 点伤害！", COLOR_YELLOW))
            return actual_damage

    def simple_attack(self, target: 'Character') -> int:
        """普通物理攻击"""
        damage = int(self.attack * random.uniform(0.85, 1.15))
        actual = target.take_damage(damage)
        print(color_text(f"{self.name} 攻击 {target.name} 造成 {actual} 伤害！", COLOR_CYAN))
        return actual

    def level_up(self):
        """升级属性提升"""
        self.level += 1
        self.max_hp += 20
        self.hp = self.max_hp
        self.max_mp += 10
        self.mp = self.max_mp
        self.attack += 5
        self.defense += 3
        self.magic += 4
        print(color_text(f"\n*** {self.name} 升级了！ 当前等级 {self.level} ***", COLOR_MAGENTA))
        print(f"生命上限 +20，魔法上限 +10，攻击 +5，防御 +3，魔力 +4")

    def gain_exp(self, amount: int):
        self.exp += amount
        need_exp = self.level * 100
        if self.exp >= need_exp:
            self.exp -= need_exp
            self.level_up()

    def status(self):
        print(color_text(f"\n========== {self.name} 状态 ==========", COLOR_BLUE))
        print(f"等级: {self.level}   经验: {self.exp}/{self.level*100}")
        print(f"HP: {self.hp}/{self.max_hp}   MP: {self.mp}/{self.max_mp}")
        print(f"攻击: {self.attack}  防御: {self.defense}  魔力: {self.magic}")
        print(f"金币: {self.gold}")
        print("=====================================")


# 玩家职业工厂
def create_warrior(name: str) -> Character:
    char = Character(name, 120, 120, 50, 50, 25, 15, 8)
    return char

def create_mage(name: str) -> Character:
    char = Character(name, 80, 80, 100, 100, 12, 8, 28)
    return char

def create_rogue(name: str) -> Character:
    char = Character(name, 95, 95, 60, 60, 22, 12, 15)
    return char


# ---------- 怪物类 ----------
class Monster(Character):
    def __init__(self, name: str, hp: int, attack: int, defense: int, magic: int,
                 gold_reward: int, exp_reward: int):
        super().__init__(name, hp, hp, 0, 0, attack, defense, magic)
        self.gold_reward = gold_reward
        self.exp_reward = exp_reward

    def act(self, player: Character):
        """怪物行动：简单攻击或偶尔使用技能"""
        if random.random() < 0.3 and self.mp >= 10:
            # 尝试使用一个简单技能
            skill = Skill("暗影打击", 1.5, 10, "造成1.5倍伤害")
            if self.mp >= skill.mp_cost:
                self.use_skill(skill, player)
                return
        self.simple_attack(player)


# ---------- 商店 ----------
class Shop:
    def __init__(self, player: Character):
        self.player = player

    def display(self):
        print(color_text("\n========== 商店 ==========", COLOR_GREEN))
        print("1. 生命药水 (+30 HP) - 20 金币")
        print("2. 魔法药水 (+20 MP) - 15 金币")
        print("3. 大生命药水 (+60 HP) - 35 金币")
        print("4. 提升攻击力 (+5 永久) - 50 金币")
        print("5. 离开商店")
        print("============================")

    def buy(self, choice: int):
        if choice == 1:
            if self.player.gold >= 20:
                self.player.gold -= 20
                amt = self.player.heal(30)
                print(color_text(f"购买了生命药水，恢复了 {amt} 生命值。", COLOR_GREEN))
            else:
                print(color_text("金币不足！", COLOR_RED))
        elif choice == 2:
            if self.player.gold >= 15:
                self.player.gold -= 15
                amt = self.player.restore_mp(20)
                print(color_text(f"购买了魔法药水，恢复了 {amt} MP。", COLOR_GREEN))
            else:
                print(color_text("金币不足！", COLOR_RED))
        elif choice == 3:
            if self.player.gold >= 35:
                self.player.gold -= 35
                amt = self.player.heal(60)
                print(color_text(f"购买了大生命药水，恢复了 {amt} 生命值。", COLOR_GREEN))
            else:
                print(color_text("金币不足！", COLOR_RED))
        elif choice == 4:
            if self.player.gold >= 50:
                self.player.gold -= 50
                self.player.attack += 5
                print(color_text("攻击力永久 +5！", COLOR_GREEN))
            else:
                print(color_text("金币不足！", COLOR_RED))
        else:
            return False
        return True


# ---------- 战斗系统 ----------
def battle(player: Character, monster: Monster) -> bool:
    """返回玩家是否胜利"""
    print(color_text(f"\n⚔️ 遭遇 {monster.name}！ ⚔️", COLOR_RED))
    turn = 0
    while player.is_alive() and monster.is_alive():
        turn += 1
        print(f"\n--- 回合 {turn} ---")
        player.status()
        # 玩家回合
        print("\n请选择行动：")
        print("1. 普通攻击")
        print("2. 使用技能")
        print("3. 使用物品（仅限战斗中使用药水）")
        print("4. 逃跑")
        choice = input("你的选择：").strip()
        if choice == "1":
            player.simple_attack(monster)
        elif choice == "2":
            print("\n可选技能：")
            print("1. 普通攻击（无消耗）")
            print("2. 火球术 (12 MP)")
            print("3. 治疗术 (15 MP)")
            print("4. 雷击 (20 MP)")
            skill_choice = input("选择技能：").strip()
            if skill_choice == "1":
                player.simple_attack(monster)
            elif skill_choice == "2":
                player.use_skill(FIREBALL, monster)
            elif skill_choice == "3":
                player.use_skill(HEAL, player)
            elif skill_choice == "4":
                player.use_skill(THUNDER, monster)
            else:
                print("无效选择，跳过回合")
        elif choice == "3":
            # 简单药水菜单
            print("1. 生命药水 (+30 HP) - 20金")
            print("2. 魔法药水 (+20 MP) - 15金")
            item = input("选择物品：")
            if item == "1" and player.gold >= 20:
                player.gold -= 20
                player.heal(30)
                print("使用了生命药水。")
            elif item == "2" and player.gold >= 15:
                player.gold -= 15
                player.restore_mp(20)
                print("使用了魔法药水。")
            else:
                print("无法使用或金币不足。")
        elif choice == "4":
            # 逃跑概率 50%
            if random.random() < 0.5:
                print(color_text("成功逃脱！", COLOR_YELLOW))
                return False
            else:
                print(color_text("逃跑失败！", COLOR_RED))
        else:
            print("无效操作，跳过回合")

        # 怪物回合（如果怪物还活着）
        if monster.is_alive():
            monster.act(player)
            if not player.is_alive():
                print(color_text(f"{player.name} 被击败了...", COLOR_RED))
                return False

    if player.is_alive():
        # 胜利奖励
        print(color_text(f"\n击败 {monster.name}！获得 {monster.exp_reward} 经验和 {monster.gold_reward} 金币。", COLOR_GREEN))
        player.gain_exp(monster.exp_reward)
        player.gold += monster.gold_reward
        return True
    else:
        return False


# ---------- 主游戏循环 ----------
def main():
    print(color_text("===== RPG 战斗模拟器 =====", COLOR_MAGENTA))
    name = input("请输入你的名字: ").strip()
    if not name:
        name = "勇者"

    print("\n选择职业：")
    print("1. 战士 (高生命、高攻击)")
    print("2. 法师 (高魔力、高MP)")
    print("3. 盗贼 (均衡)")
    class_choice = input("请输入编号 (1-3): ")
    if class_choice == "1":
        player = create_warrior(name)
        print("你选择了战士！")
    elif class_choice == "2":
        player = create_mage(name)
        print("你选择了法师！")
    else:
        player = create_rogue(name)
        print("你选择了盗贼！")

    # 简单的新手引导
    print(color_text("\n小镇的旅店老板告诉你，附近的森林出现了魔物，快去击败它们吧！", COLOR_CYAN))
    input("按回车键开始冒险...")

    # 游戏主循环 - 固定几个战斗后进入商店
    battle_count = 0
    while player.is_alive():
        # 随机生成怪物
        monster_list = [
            Monster("哥布林", 50, 15, 5, 5, 30, 40),
            Monster("兽人", 80, 22, 8, 6, 50, 70),
            Monster("暗影法师", 60, 12, 6, 25, 70, 90),
            Monster("巨魔", 120, 18, 12, 5, 80, 110),
            Monster("龙族守卫", 150, 28, 15, 18, 150, 200),
        ]
        # 根据战斗次数提升难度
        idx = min(battle_count // 3, len(monster_list)-1)
        monster = monster_list[idx]

        print(color_text(f"\n当前区域出现：{monster.name}", COLOR_YELLOW))
        victory = battle(player, monster)
        if not victory:
            if player.is_alive():
                # 逃跑的情况
                print("你逃回了村庄。")
            else:
                print(color_text("游戏结束！", COLOR_RED))
                break

        battle_count += 1

        # 每2场战斗后出现商店选项
        if battle_count % 2 == 0 and player.is_alive():
            print(color_text("\n你回到村庄，可以前往商店。", COLOR_CYAN))
            shop = Shop(player)
            while True:
                shop.display()
                choice = input("请选择购买 (1-5): ")
                if choice == "5":
                    break
                try:
                    shop.buy(int(choice))
                except:
                    print("无效输入。")
            # 恢复满状态（休息）
            player.hp = player.max_hp
            player.mp = player.max_mp
            print("在旅馆休息，生命和魔法完全恢复。")

        # 询问是否继续冒险
        if player.is_alive():
            cont = input("\n继续冒险？(y/n): ").strip().lower()
            if cont != 'y':
                print(color_text("感谢游玩！", COLOR_GREEN))
                break

    print("\n=== 最终状态 ===")
    player.status()


if __name__ == "__main__":
    main()