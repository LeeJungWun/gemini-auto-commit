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
