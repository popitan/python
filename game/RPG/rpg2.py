# =====================
# 🔧 クラスとは？
# 「データ（変数）と処理（関数）をひとつにまとめた設計図」
#
# class クラス名:
#     def __init__(self, 引数):   ← インスタンスを作るときに自動で呼ばれる
#         self.変数 = 値          ← selfは「自分自身」を指す
#
#     def メソッド名(self):       ← クラスの中の関数を「メソッド」という
#         処理
# =====================

import random
import time

class Character:
    """キャラクター全員の共通設計図"""

    def __init__(self, name, hp, attack_min, attack_max):
        # self.〇〇 がこのキャラの「データ」
        self.name       = name
        self.hp         = hp
        self.max_hp     = hp        # 最大HPは最初のHPと同じ
        self.attack_min = attack_min
        self.attack_max = attack_max
        self.alive      = True      # 生存フラグ

    def show_status(self):
        """HPバーを表示するメソッド"""
        ratio = self.hp * 10 // self.max_hp
        bar   = "█" * ratio + "░" * (10 - ratio)
        print(f"{self.name:　<6} HP [{bar}] {self.hp:3}/{self.max_hp}")

    def attack(self, target):
        """targetに攻撃するメソッド"""
        damage = random.randint(self.attack_min, self.attack_max)
        target.hp -= damage
        print(f"  {self.name} の攻撃！ → {target.name} に {damage} ダメージ！")
        time.sleep(0.6)

        if target.hp <= 0:
            target.hp    = 0
            target.alive = False
            print(f"  💀 {target.name} は倒れた！")
            time.sleep(0.8)


# =====================
# 🔧 継承とは？
# 「設計図を引き継いで、機能を追加・上書きする」
# class 子クラス(親クラス):
# =====================

class Hero(Character):
    """勇者クラス：Characterを継承して、魔法を追加"""

    def __init__(self, name):
        # 親クラスの__init__を呼び出す
        super().__init__(name, hp=100, attack_min=10, attack_max=20)
        self.mp     = 30
        self.max_mp = 30

    def show_status(self):
        """親のshow_statusを上書き（オーバーライド）してMPも表示"""
        super().show_status()   # 親のメソッドを呼ぶ
        mp_ratio = self.mp * 10 // self.max_mp
        mp_bar   = "▓" * mp_ratio + "░" * (10 - mp_ratio)
        print(f"{'':　<6} MP [{mp_bar}] {self.mp:3}/{self.max_mp}")

    def magic(self, target):
        """魔法攻撃（MP消費）"""
        if self.mp < 10:
            print("  MPが足りない！")
            return
        self.mp -= 10
        damage = random.randint(25, 40)
        target.hp -= damage
        print(f"  ✨ {self.name} のメラゾーマ！ → {damage} ダメージ！")
        time.sleep(0.6)
        if target.hp <= 0:
            target.hp    = 0
            target.alive = False
            print(f"  💀 {target.name} は倒れた！")
            time.sleep(0.8)

    def heal(self):
        """回復魔法（MP消費）"""
        if self.mp < 5:
            print("  MPが足りない！")
            return
        self.mp -= 5
        amount  = random.randint(20, 35)
        self.hp = min(self.hp + amount, self.max_hp)
        print(f"  💊 ホイミ！ HP +{amount} 回復！")
        time.sleep(0.6)


class Dragon(Character):
    """ドラゴンクラス：Characterを継承して、炎を追加"""

    def __init__(self):
        super().__init__("ドラゴン", hp=80, attack_min=8, attack_max=18)
        self.flame_count = 2    # 炎は2回だけ使える

    def flame(self, target):
        """炎攻撃（回数制限あり）"""
        if self.flame_count <= 0:
            self.attack(target)   # 炎が切れたら通常攻撃
            return
        self.flame_count -= 1
        damage = random.randint(20, 30)
        target.hp -= damage
        print(f"  🔥 ドラゴンの炎！ → {damage} ダメージ！（残り{self.flame_count}回）")
        time.sleep(0.6)
        if target.hp <= 0:
            target.hp    = 0
            target.alive = False


# =====================
# 🎮 ゲーム本体
# =====================

# クラスから「インスタンス（実体）」を作る
hero   = Hero("勇者")
dragon = Dragon()

print("=" * 30)
print("   ドラゴンが現れた！")
print("=" * 30)
time.sleep(1)

while hero.alive and dragon.alive:

    print()
    hero.show_status()
    dragon.show_status()

    print("\n行動を選んでください")
    print("  1: こうげき")
    print("  2: まほう (MP10)")
    print("  3: かいふく (MP5)")
    action = input("> ")

    print()
    if action == "1":
        hero.attack(dragon)
    elif action == "2":
        hero.magic(dragon)
    elif action == "3":
        hero.heal()
    else:
        print("その行動はありません")
        continue

    # ドラゴンのターン
    if dragon.alive:
        print()
        if random.random() < 0.4:
            dragon.flame(hero)   # 40%で炎
        else:
            dragon.attack(hero)  # 60%で通常攻撃

print("\n" + "=" * 30)
if hero.alive:
    print("🏆 勇者の勝利！")
else:
    print("💀 ゲームオーバー")
print("=" * 30)