import random

print("数当てゲーム！ 0〜9 の中から当ててね！")

# 0〜9 のランダムな数字を作る
answer = random.randint(0, 9)

while True:
    try:
        guess = int(input("数字を入力してね: "))

        # 範囲チェック
        if guess < 0 or guess > 9:
            print("0〜9 の数字を入力してね！\n")
            continue

    except ValueError:
        print("数字を入力してね！（例: 0, 1, 2）\n")
        continue

    # 判定
    if guess == answer:
        print("正解！おめでとう！")
        break
    elif guess < answer:
        print("もっと大きい数字だよ！\n")
    else:
        print("もっと小さい数字だよ！\n")
        
