import random
import time  # ← これを追加！

def show_status(name, hp, max_hp):
    """ステータスを表示する関数"""
    bar = "█" * (hp * 10 // max_hp) + "░" * (10 - hp * 10 // max_hp)
    print(f"\n{name} HP: [{bar}] {hp}/{max_hp}")


def attack(attacker, defender_hp, min_dmg, max_dmg):
    """攻撃して、相手のHPを減らす関数"""
    damage = random.randint(min_dmg, max_dmg)
    new_hp = defender_hp - damage
    
    # 攻撃メッセージを出してから少し待つ
    print(f"  ⚔️  {attacker} の攻撃！")
    time.sleep(0.8)                          # 0.8秒待つ
    print(f"  💥 {damage} ダメージ！")
    time.sleep(0.5)                          # 0.5秒待つ
    
    return new_hp


def player_action():
    """プレイヤーに行動を選ばせる関数"""
    print("\n行動を選んでください")
    print("  1: 攻撃")
    print("  2: 強攻撃（威力2倍、外れることも）")
    choice = input("> ")
    return choice


# =====================
# 🎮 ゲーム本体
# =====================
print("=== ドラゴンとの戦い ===")
time.sleep(1)                                # タイトル表示後1秒待つ
print("ドラゴンが現れた！\n")
time.sleep(1.5)                              # 演出として1.5秒待つ

player_hp     = 100
player_max_hp = 100
dragon_hp     = 80
dragon_max_hp = 80

while player_hp > 0 and dragon_hp > 0:

    show_status("勇者", player_hp, player_max_hp)
    show_status("ドラゴン", dragon_hp, dragon_max_hp)

    action = player_action()

    if action == "1":
        dragon_hp = attack("勇者", dragon_hp, 10, 20)

    elif action == "2":
        if random.random() < 0.6:
            dragon_hp = attack("勇者(強攻撃)", dragon_hp, 25, 40)
        else:
            print("  攻撃は外れた！")
            time.sleep(1)                    # 外れたときも少し待つ
    else:
        print("  その行動はありません")
        continue

    if dragon_hp > 0:
        print("\n  ドラゴンが反撃の体勢をとった…")
        time.sleep(1.2)                      # ドラゴンの「溜め」演出
        player_hp = attack("ドラゴン", player_hp, 8, 18)

    time.sleep(0.5)                          # 次のターンまで少し間を置く

print("\n=== 結果 ===")
time.sleep(1)
if player_hp > 0:
    print("🏆 ドラゴンを倒した！勇者の勝利！")
else:
    print("💀 勇者は倒れた…ゲームオーバー")