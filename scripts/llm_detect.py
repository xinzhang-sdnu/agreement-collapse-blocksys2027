import os
import sys
import json

PROXY_KEYS = ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY")
for k in PROXY_KEYS:
    os.environ.pop(k, None)

from dotenv import load_dotenv

load_dotenv()

from openai import OpenAI

PROMPT = """你是智能合约安全审计员。分析下面的 Solidity 合约，判断是否存在漏洞。
只输出 JSON，不要输出任何其他文字，格式：
{{"vulnerable": true或false, "type": "漏洞类型英文小写(如 reentrancy)，无漏洞则为 null", "lines": [可疑行号数组，无则为空数组], "reason": "一句话中文理由"}}

合约源码：
```solidity
{code}
```"""


def main():
    if len(sys.argv) < 2:
        print("用法: python llm_detect.py <合约.sol>")
        sys.exit(1)
    path = sys.argv[1]
    with open(path) as f:
        code = f.read()

    client = OpenAI(
        api_key=os.getenv("DEEPSEEK_API_KEY"),
        base_url="https://api.deepseek.com",
        timeout=120,
    )
    resp = client.chat.completions.create(
        model="deepseek-chat",
        messages=[{"role": "user", "content": PROMPT.format(code=code)}],
        temperature=0,
        max_tokens=300,
        response_format={"type": "json_object"},
    )
    verdict = json.loads(resp.choices[0].message.content)
    verdict["_meta"] = {
        "file": path,
        "model": "deepseek-chat",
        "prompt_tokens": resp.usage.prompt_tokens,
        "completion_tokens": resp.usage.completion_tokens,
        "cost_cny_estimate": round(
            resp.usage.prompt_tokens / 1e6 * 1.0
            + resp.usage.completion_tokens / 1e6 * 4.0,
            6,
        ),
    }
    out = json.dumps(verdict, ensure_ascii=False, indent=2)
    print(out)

    os.makedirs("results_llm", exist_ok=True)
    base = os.path.splitext(os.path.basename(path))[0]
    with open(f"results_llm/{base}.json", "w") as f:
        f.write(out)


if __name__ == "__main__":
    main()
