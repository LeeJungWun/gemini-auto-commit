"""
사용법:
1) 파일 수정
2) git add <파일>
3) python auto_commit_gemini_kr.py
"""

import os
import subprocess
from google import genai

# 1. API 키 가져오기
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("환경변수 GEMINI_API_KEY가 설정되어 있지 않습니다.")

client = genai.Client(api_key=API_KEY)
MODEL_NAME = "gemini-2.0-flash"  # 무료 계정 추천

# 2. 스테이징된 변경(diff) 가져오기
def get_staged_diff():
    try:
        diff_bytes = subprocess.check_output(["git", "diff", "--staged", "--unified=3"])
        return diff_bytes.decode("utf-8").strip()
    except subprocess.CalledProcessError:
        return ""

# 3. 모델에 전달할 프롬프트 생성 (한국어, 1줄 커밋용)
def make_prompt(diff_text, max_chars=2000):
    if not diff_text:
        return "스테이징된 변경사항이 없습니다."

    truncated = diff_text[:max_chars] if len(diff_text) > max_chars else diff_text

    prompt = f"""
아래는 git 스테이징 상태의 diff입니다.
커밋 메시지를 반드시 한국어로 작성해주세요.

조건:
1) 제목과 본문을 한 줄로 작성
2) Conventional Commits(feat:, fix:, docs:) 스타일 적용
3) 최대 100자 정도로 요약
4) 중요한 내용만 포함

diff 내용:
{truncated}
"""
    return prompt

# 4. 모델 호출 및 1줄 메시지 생성
def generate_commit_message(prompt):
    resp = client.models.generate_content(model=MODEL_NAME, contents=prompt)
    text = resp.text.strip().replace("\n", " ")  # 개행 제거
    text = text[:100]  # 최대 100자 제한
    # 메시지에 Conventional Commits 스타일이 없으면 feat: 추가
    if not any(text.startswith(prefix) for prefix in ["feat:", "fix:", "docs:", "chore:", "refactor:"]):
        text = "feat: " + text
    return text

# 5. 사용자 확인 후 커밋
def commit_with_message(commit_msg):
    print("=== 생성된 커밋 메시지 ===")
    print(commit_msg)
    print("=========================")
    yn = input("이 커밋 메시지로 커밋하시겠습니까? (y/N): ").strip().lower()
    if yn == "y":
        p = subprocess.Popen(["git", "commit", "-F", "-"], stdin=subprocess.PIPE)
        p.communicate(input=(commit_msg + "\n").encode("utf-8"))
        if p.returncode == 0:
            print("커밋 완료.")
        else:
            print("커밋 실패. git 상태를 확인하세요.")
    else:
        print("커밋 취소됨.")

# 6. 메인
def main():
    diff_text = get_staged_diff()
    if not diff_text:
        print("스테이징된 변경사항이 없습니다. 먼저 git add를 해주세요.")
        return
    prompt = make_prompt(diff_text)
    commit_msg = generate_commit_message(prompt)
    if not commit_msg:
        print("모델이 메시지를 생성하지 못했습니다.")
        return
    commit_with_message(commit_msg)

if __name__ == "__main__":
    main()
