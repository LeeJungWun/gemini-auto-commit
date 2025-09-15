"""
使い方:
1) ファイルを編集
2) git add <ファイル>
3) python auto_commit_gemini.py
"""

import os
import subprocess
from google import genai

# 1. APIキーの取得
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("環境変数 GEMINI_API_KEY が設定されていません。")

client = genai.Client(api_key=API_KEY)
MODEL_NAME = "gemini-2.0-flash"  # 無料アカウント推奨

# 2. ステージングされた変更(diff)の取得
def get_staged_diff():
    try:
        diff_bytes = subprocess.check_output(["git", "diff", "--staged", "--unified=3"])
        return diff_bytes.decode("utf-8").strip()
    except subprocess.CalledProcessError:
        return ""

# 3. モデルに送るプロンプト作成（日本語、1行コミット用）
def make_prompt(diff_text, max_chars=2000):
    if not diff_text:
        return "No staged changes."

    truncated = diff_text[:max_chars] if len(diff_text) > max_chars else diff_text

    prompt = f"""
以下は git staged 状態の diff です。
コミットメッセージを必ず日本語で作成してください。
diffの言語は無視してください。

条件:
1) タイトルと本文を1行にまとめる
2) Conventional Commits (feat:, fix:, docs:) スタイルを適用
3) 最大100文字程度に要約
4) 重要な内容のみ含む

diff内容:
{truncated}
"""
    return prompt

# 4. モデル呼び出し & 1行メッセージ生成
def generate_commit_message(prompt):
    resp = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    text = resp.text.strip().replace("\n", " ")  # 改行削除
    text = text[:100]  # 最大100文字
    # Conventional Commitsスタイルがなければ feat: を追加
    if not any(text.startswith(prefix) for prefix in ["feat:", "fix:", "docs:", "chore:", "refactor:"]):
        text = "feat: " + text
    return text

# 5. ユーザー確認後にコミット
def commit_with_message(commit_msg):
    print("=== 生成されたコミットメッセージ ===")
    print(commit_msg)
    print("===============================")
    yn = input("このコミットメッセージでコミットしますか？ (y/N): ").strip().lower()
    if yn == "y":
        p = subprocess.Popen(["git", "commit", "-F", "-"], stdin=subprocess.PIPE)
        p.communicate(input=(commit_msg + "\n").encode("utf-8"))
        if p.returncode == 0:
            print("コミット完了。")
        else:
            print("コミット失敗。gitの状態を確認してください。")
    else:
        print("コミットキャンセル。")

# 6. メイン
def main():
    diff_text = get_staged_diff()
    if not diff_text:
        print("ステージングされた変更がありません。まず git add を行ってください。")
        return
    prompt = make_prompt(diff_text)
    commit_msg = generate_commit_message(prompt)
    if not commit_msg:
        print("モデルがコミットメッセージを生成できませんでした。")
        return
    commit_with_message(commit_msg)

if __name__ == "__main__":
    main()
