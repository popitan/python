import random

hands = ["グー", "チョキ", "パー"]

print("じゃんけんゲーム！")

while True:
    print("0: グー, 1: チョキ, 2: パー")

    # 入力チェック付き
    try:
        player = int(input("数字を入力してね: "))
        if player not in [0, 1, 2]:
            print("0〜2の数字を入力してね！\n")
            continue
    except ValueError:
        print("数字を入力してね！（例: 0, 1, 2）\n")
        continue

    computer = random.randint(0, 2)

    print(f"あなた: {hands[player]}")
    print(f"コンピュータ: {hands[computer]}")

    if player == computer:
        print("あいこ！もう一回！\n")
        continue

    elif (player == 0 and computer == 1) or \
         (player == 1 and computer == 2) or \
         (player == 2 and computer == 0):
        print("あなたの勝ち！")
    else:
        print("あなたの負け…")

    break