from dotenv import load_dotenv
import anthropic
from tools import TOOLS, run_tool


load_dotenv()  # Load environment variables from .env file
client = anthropic.Anthropic()


SYSTEM = """You are a research agent. Your job is to:
1. Search the web to gather information on the given topic
2. Fetch relevant pages to get full details
3. Write a clear, structured research report in Markdown
4. Save the report using save_file as your FINAL action

IMPORTANT:
- Always trust tool results over your training knowledge
- Always end by saving the report with save_file
- Report should have: Summary, Key Findings, Sources"""


def run_agent(user_message: str, max_iterations: int = 10) -> str:
    messages = [{"role": "user", "content": user_message}]
    print(f"\n🔍 Research query: {user_message}\n{'='*50}")

    for i in range(max_iterations):
        print(f"\n--- Iteration {i + 1} ---")

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=4096,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )

        print(f"Stop reason: {response.stop_reason}")

        # Claude is done — extract final answer
        if response.stop_reason == "end_turn":
            final = next(b.text for b in response.content if b.type == "text")
            print(f"\n✅ Final answer: {final}")
            return final

        # Claude wants to call tool(s)
        if response.stop_reason == "tool_use":
            # Append Claude's response (including tool_use blocks) to history
            messages.append({"role": "assistant", "content": response.content})

            # Execute each requested tool and collect results
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    print(f"🔧 Calling tool: {block.name}({block.input})")
                    result = run_tool(block.name, block.input)
                    print(f"   Result: {result}")
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result,
                    })

            # Feed results back so Claude can continue reasoning (Observe step)
            messages.append({"role": "user", "content": tool_results})

    return "Max iterations reached."


if __name__ == "__main__":
    question = "Research the Model Context Protocol (MCP) and save a summary report."
    run_agent(question)