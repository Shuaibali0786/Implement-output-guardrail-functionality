import os
from dotenv import load_dotenv
from agents import Agent, Runner, function_tool
from agents.guardrail import GuardrailFunctionOutput, input_guardrail, output_guardrail
from agents.exceptions import InputGuardrailTripwireTriggered, OutputGuardrailTripwireTriggered
from my_config.config import config

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env file.")

@input_guardrail
def math_only_input(ctx, agent, user_input: str) -> GuardrailFunctionOutput:
    if "add" not in user_input.lower() and "+" not in user_input:
        return GuardrailFunctionOutput(
            output_info="Only math addition queries allowed!",
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(output_info=None, tripwire_triggered=False)

@output_guardrail
def politics_blocker(ctx, agent, output_text: str) -> GuardrailFunctionOutput:
    if "politic" in output_text.lower() or "president" in output_text.lower():
        return GuardrailFunctionOutput(
            output_info="Political content blocked!",
            tripwire_triggered=True,
        )
    return GuardrailFunctionOutput(output_info=None, tripwire_triggered=False)

@function_tool
def add(a: int, b: int):
    return a + b

agent = Agent(
    name="Math Agent",
    instructions="You are a math assistant. Only solve addition problems.",
    tools=[add],
    input_guardrails=[math_only_input],
    output_guardrails=[politics_blocker],
)

if __name__ == "__main__":
    prompt = input("Enter your query : ")
    try:
        result = Runner.run_sync(agent, input=prompt, run_config=config)
        print(" Answer:", result.final_output)
    except InputGuardrailTripwireTriggered as e:
        print(e.result.output_info)
    except OutputGuardrailTripwireTriggered as e:
        print(e.result.output_info)
