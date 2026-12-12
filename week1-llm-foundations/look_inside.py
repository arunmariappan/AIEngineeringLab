"""LOOK INSIDE one call to the model, one step at a time, with every value printed.

Run it all:             uv run look_inside.py
Or one step at a time:  open this file in VS Code and press Run Cell above each "# %%" line, from the top.

The page that explains the code behind each step, line by line: exercises/how-the-code-works.html
It uses the functions you ran in Labs 1 to 3. It needs your class key, and makes three calls: about $0.0003.
"""
import demo_memory
import lab1_first_call
import lab2_cost
import lab3_prompt_as_spec
import tokens_minilab

QUESTION = ("At a tea stall, tea costs Rs 15 and coffee costs Rs 25. A group bought 13 drinks and paid Rs 245. "
            "How many coffees did they buy? Answer in one line.")           # CHANGE ME: ask your own question

# %% 1 · THE KEY: is it loaded? (We never print a key.)
print("1 · THE KEY")
if not lab1_first_call.client.api_key:
    raise SystemExit("  STOP: no key found. Put ANTHROPIC_API_KEY=... in the .env file in this folder, and save it.")
print("  loaded from .env, and not printed here")

# %% 2 · THE QUESTION, COUNTED: how many tokens will it cost to send? (Counting is free.)
tokens = tokens_minilab.count(QUESTION)
print("\n2 · THE QUESTION, COUNTED")
print(f"  {len(QUESTION)} characters, {tokens} tokens")

# %% 3 · ONE CALL: the question goes out, a reply comes back
answer, message, seconds = lab1_first_call.ask(QUESTION)
print("\n3 · ONE CALL")
print(f"  {answer}")
print(f"  it took {seconds:.1f} seconds")

# %% 4 · THE REPLY, OPENED UP: its blocks, why it stopped, and the receipt
usage = message.usage
print("\n4 · THE REPLY, OPENED UP")
for block in message.content:
    print(f"  a block of type: {block.type}")
print(f"  stop_reason: {message.stop_reason}")
print(f"  tokens in: {usage.input_tokens} · tokens out: {usage.output_tokens}")

# %% 5 · THE PRICE: the receipt, times the price list
cost = lab2_cost.cost_usd(usage.input_tokens, usage.output_tokens)
print("\n5 · THE PRICE")
print(f"  {usage.input_tokens} in x $0.10 + {usage.output_tokens} out x $0.50, per million = ${cost:.6f}")

# %% 6 · A PROMPT FROM A FILE: the ticket goes into the blank (free: nothing is sent)
prompt = lab3_prompt_as_spec.load_prompt(ticket="The Export button throws a 500 for every paid user.")
print("\n6 · A PROMPT FROM A FILE, with its blank filled in")
print(prompt[prompt.index("If the ticket"):])

# %% 7 · MEMORY: the same question twice, without the conversation and then with it
hello = {"role": "user", "content": "Hi! I'm Priya, and I look after the payments service."}
reply = {"role": "assistant", "content": "Hi Priya! How can I help?"}
ask_name = {"role": "user", "content": "What's my name?"}
print("\n7 · MEMORY")
print("  sending 1 message: ", demo_memory.ask([ask_name]))
print("  sending 3 messages:", demo_memory.ask([hello, reply, ask_name]))
