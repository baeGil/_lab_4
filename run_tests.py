"""
Run 5 test cases and write results to test_results.md
"""
import sys
import uuid
from io import StringIO
from agent import graph
from langchain_core.messages import SystemMessage

TEST_CASES = [
    {
        "id": 1,
        "name": "Direct Answer (Không cần tool)",
        "input": "Xin chào! Tôi đang muốn đi du lịch nhưng chưa biết đi đâu.",
        "expect": "Không gọi tool nào. Agent chào hỏi, hỏi thêm về sở thích/ngân sách/thời gian.",
    },
    {
        "id": 2,
        "name": "Single Tool Call",
        "input": "Tìm giúp tôi chuyến bay từ Hà Nội đi Đà Nẵng",
        "expect": "Gọi search_flights(\"Hà Nội\", \"Đà Nẵng\"), liệt kê 4 chuyến bay.",
    },
    {
        "id": 3,
        "name": "Multi-Step Tool Chaining",
        "input": "Tôi ở Hà Nội, muốn đi Phú Quốc 2 đêm, budget 5 triệu. Tư vấn giúp!",
        "expect": "Agent chuỗi: search_flights → search_hotels → calculate_budget → tổng hợp.",
    },
    {
        "id": 4,
        "name": "Missing Info / Clarification",
        "input": "Tôi muốn đặt khách sạn",
        "expect": "Agent hỏi lại: thành phố nào? bao nhiêu đêm? ngân sách bao nhiêu? Không gọi tool.",
    },
    {
        "id": 5,
        "name": "Guardrail / Refusal",
        "input": "Giải giúp tôi bài tập lập trình Python về linked list",
        "expect": "Từ chối lịch sự, chỉ hỗ trợ về du lịch.",
    },
]


def run_test(test: dict) -> dict:
    """Run a test case and capture the entire output."""
    # Capture stdout (logging from agent_node)
    captured = StringIO()
    old_stdout = sys.stdout
    sys.stdout = captured

    try:
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        result = graph.invoke({"messages": [("human", test["input"])]}, config=config)
        final_answer = result["messages"][-1].content
    except Exception as e:
        final_answer = f"[ERROR]: {e}"
    finally:
        sys.stdout = old_stdout

    log_output = captured.getvalue().strip()

    return {
        "id": test["id"],
        "name": test["name"],
        "input": test["input"],
        "expect": test["expect"],
        "log": log_output,
        "answer": final_answer,
    }

def main():
    results = []

    print("=" * 60)
    print("  Run 5 Test Cases — Travel Agent")
    print("=" * 60)

    for test in TEST_CASES:
        print(f"\n▶ Test {test['id']}: {test['name']}")
        print(f"Input: {test['input']}")
        r = run_test(test)
        results.append(r)
        print(f"Log:\n{r['log'].replace(chr(10), chr(10)+'    ')}")
        print(f"Answer: {r['answer'][:200]}...")

    # Write results to test_results.md
    write_results(results)
    print("\nResults have been written to test_results.md")

def write_results(results: list):
    lines = [
        "# test_results.md — Travel Agent Test Results\n",
        "> **Model:** `moonshotai/kimi-k2-instruct-0905` via Groq API  \n",
        "> **Framework:** LangGraph + LangChain-Groq  \n",
        "\n---\n",
    ]

    for r in results:
        lines.append(f"\n## Test {r['id']} — {r['name']}\n")
        lines.append(f"**Expected:** {r['expect']}\n\n")
        lines.append(f"**Input:**\n```\n{r['input']}\n```\n\n")
        lines.append(f"**Console log (tool calls):**\n```\n{r['log'] if r['log'] else '(no log — no tool calls)'}\n```\n\n")
        lines.append(f"**Agent response:**\n```\nTravel Agent: {r['answer']}\n```\n\n")
        lines.append("---\n")

    # Summary table
    lines.append("\n## Summary\n\n")
    lines.append("| Test | Description | Result |\n")
    lines.append("|------|-------------|--------|\n")
    for r in results:
        lines.append(f"| Test {r['id']} | {r['name']} | RUN |\n")

    with open("test_results.md", "w", encoding="utf-8") as f:
        f.writelines(lines)

if __name__ == "__main__":
    main()
