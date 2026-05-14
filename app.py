import streamlit as st
import json
import time
from groq import Groq
from tools import TOOLS, TOOLS_GROQ, execute_tool
from agents import AGENTS

st.set_page_config(
    page_title="Multi-Agent Pipeline",
    page_icon="🤖",
    layout="wide",
)

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
  .step-card {
    border: 1px solid #e2e8f0;
    border-radius: 10px;
    padding: 14px 18px;
    margin: 8px 0;
    background: #fff;
  }
  .step-card.tool   { border-left: 4px solid #7c3aed; }
  .step-card.think  { border-left: 4px solid #0ea5e9; }
  .step-card.result { border-left: 4px solid #10b981; }
  .step-card.agent  { border-left: 4px solid #f59e0b; background: #fffbeb; }
  .step-header { font-weight: 600; font-size: 14px; margin-bottom: 4px; }
  .step-body   { font-size: 13px; color: #475569; white-space: pre-wrap; word-break: break-word; }
</style>
""", unsafe_allow_html=True)

# ── Load API key from Streamlit secrets if available ──────────────────────────
default_key = st.secrets.get("GROQ_API_KEY", "")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")
    st.markdown(
        "🆓 Get a **free** Groq API key at "
        "[console.groq.com](https://console.groq.com) — no credit card needed."
    )
    api_key = st.text_input(
        "Groq API Key",
        value=default_key,
        type="password",
        placeholder="gsk_...",
    )
    model = st.selectbox("Model", [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "mixtral-8x7b-32768",
    ], help="All support tool calling. 70b is smartest, 8b is fastest.")
    max_iter = st.slider("Max iterations per agent", 2, 8, 4)
    st.divider()
    st.markdown("### 🤖 Agents")
    for name, info in AGENTS.items():
        st.markdown(f"**{info['emoji']} {name}** — {info['desc']}")
    st.divider()
    st.markdown("### 🔧 Tools")
    for t in TOOLS:
        st.markdown(f"- `{t['name']}`")

# ── Session state ─────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "running" not in st.session_state:
    st.session_state.running = False

# ── Header ────────────────────────────────────────────────────────────────────
st.title("🤖 Multi-Agent Pipeline")
st.caption("Powered by **Groq (free)** + Llama 3 · Watch agents collaborate step-by-step.")

col_input, col_run = st.columns([4, 1])
with col_input:
    user_query = st.text_input(
        "Task",
        placeholder="e.g. Research quantum computing and write a summary report",
        label_visibility="collapsed",
    )
with col_run:
    run_btn = st.button("▶ Run", use_container_width=True, disabled=st.session_state.running)

st.markdown("**Try an example:**")
examples = [
    "Calculate compound interest for $5,000 at 8% over 15 years and summarize",
    "Search for AI trends and write a short executive brief",
    "Analyse sentiment: 'The stock market crashed 5% today on recession fears'",
    "Get today's date and weather in Tokyo then write a travel tip",
]
ecols = st.columns(len(examples))
for i, ex in enumerate(examples):
    with ecols[i]:
        if st.button(ex[:38] + "…", key=f"ex_{i}", use_container_width=True):
            user_query = ex
            run_btn = True

st.divider()


# ── Agent runner ──────────────────────────────────────────────────────────────
def run_agent(client: Groq, agent_name: str, agent_info: dict,
              task: str, max_iterations: int, step_container) -> str:

    messages = [{"role": "user", "content": task}]
    final_output = ""

    with step_container:
        st.markdown(
            f'<div class="step-card agent">'
            f'<div class="step-header">{agent_info["emoji"]} Agent started: {agent_name}</div>'
            f'<div class="step-body">{agent_info["desc"]}</div></div>',
            unsafe_allow_html=True,
        )

        for iteration in range(max_iterations):
            response = client.chat.completions.create(
                model=model,
                max_tokens=1024,
                tools=TOOLS_GROQ,
                tool_choice="auto",
                messages=[
                    {"role": "system", "content": agent_info["system"]},
                    *messages,
                ],
            )

            msg = response.choices[0].message
            stop_reason = response.choices[0].finish_reason

            if msg.content:
                final_output = msg.content
                st.markdown(
                    f'<div class="step-card think">'
                    f'<div class="step-header">💭 Reasoning (iter {iteration + 1})</div>'
                    f'<div class="step-body">{msg.content[:700]}{"…" if len(msg.content) > 700 else ""}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

            if stop_reason == "stop" or not msg.tool_calls:
                break

            # Append assistant turn with tool calls
            messages.append({
                "role": "assistant",
                "content": msg.content or "",
                "tool_calls": [
                    {
                        "id": tc.id,
                        "type": "function",
                        "function": {
                            "name": tc.function.name,
                            "arguments": tc.function.arguments,
                        },
                    }
                    for tc in msg.tool_calls
                ],
            })

            for tc in msg.tool_calls:
                fn_name = tc.function.name
                try:
                    fn_args = json.loads(tc.function.arguments)
                except (json.JSONDecodeError, Exception):
                    st.markdown(
                        f'<div class="step-card tool">'
                        f'<div class="step-header">⚠️ Skipped malformed tool call: <code>{fn_name}</code></div>'
                        f'<div class="step-body">Model returned invalid arguments — skipping.</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": "Error: invalid tool arguments, please continue without this tool.",
                    })
                    continue

                st.markdown(
                    f'<div class="step-card tool">'
                    f'<div class="step-header">🔧 Tool call: <code>{fn_name}</code></div>'
                    f'<div class="step-body">{json.dumps(fn_args, indent=2)[:400]}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                try:
                    result = execute_tool(fn_name, fn_args)
                except Exception as tool_exc:
                    result = {"error": str(tool_exc)}
                result_str = json.dumps(result) if isinstance(result, dict) else str(result)

                st.markdown(
                    f'<div class="step-card result">'
                    f'<div class="step-header">✅ Result: <code>{fn_name}</code></div>'
                    f'<div class="step-body">{result_str[:500]}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

                messages.append({
                    "role": "tool",
                    "tool_call_id": tc.id,
                    "content": result_str,
                })

        st.markdown(
            f'<div class="step-card result">'
            f'<div class="step-header">🏁 {agent_name} complete</div>'
            f'<div class="step-body">{final_output[:500]}{"…" if len(final_output) > 500 else ""}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    return final_output


# ── Pipeline ──────────────────────────────────────────────────────────────────
def run_pipeline(query: str, api_key: str):
    client = Groq(api_key=api_key)
    run_record = {"query": query, "agents": [], "start": time.time()}

    st.markdown("### 🎯 Orchestrator")
    with st.spinner("Deciding which agents to run…"):
        orch = client.chat.completions.create(
            model=model,
            max_tokens=80,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an orchestrator. Given a task, pick the minimum agents needed "
                        "IN ORDER from: Researcher, Analyst, Writer. "
                        "Reply with ONLY a JSON array, e.g. [\"Researcher\",\"Writer\"]. "
                        "No explanation, no markdown fences."
                    ),
                },
                {"role": "user", "content": query},
            ],
        )
        raw = orch.choices[0].message.content.strip().strip("```json").strip("```").strip()
        try:
            agent_sequence = json.loads(raw)
            agent_sequence = [a for a in agent_sequence if a in AGENTS]
            if not agent_sequence:
                raise ValueError
        except Exception:
            agent_sequence = ["Researcher", "Writer"]

    st.success(f"Pipeline: **{' → '.join(agent_sequence)}**")

    prog = st.progress(0)
    context = ""

    for idx, agent_name in enumerate(agent_sequence):
        agent_info = AGENTS[agent_name]
        prog.progress(int(idx / len(agent_sequence) * 100), text=f"Running {agent_name}…")

        st.markdown(f"### {agent_info['emoji']} Agent {idx + 1}: {agent_name}")
        container = st.container()

        task = (
            query if idx == 0
            else f"Original task: {query}\n\nPrevious agent output:\n{context}\n\nContinue from here."
        )
        output = run_agent(client, agent_name, agent_info, task, max_iter, container)
        context = output
        run_record["agents"].append({"name": agent_name, "output": output})

    prog.progress(100, text="Done ✅")
    run_record["final"] = context
    run_record["elapsed"] = round(time.time() - run_record["start"], 1)
    st.session_state.history.append(run_record)

    st.divider()
    st.markdown("### 📋 Final Output")
    st.markdown(context)
    st.caption(f"⏱ Completed in {run_record['elapsed']}s using `{model}`")


# ── Trigger ───────────────────────────────────────────────────────────────────
if run_btn and user_query:
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar. Free at console.groq.com")
    else:
        st.session_state.running = True
        try:
            run_pipeline(user_query, api_key)
        except Exception as e:
            st.error(f"Pipeline error: {e}")
        finally:
            st.session_state.running = False

# ── History ───────────────────────────────────────────────────────────────────
if st.session_state.history:
    st.divider()
    with st.expander(f"📜 History ({len(st.session_state.history)} runs)", expanded=False):
        for i, run in enumerate(reversed(st.session_state.history)):
            st.markdown(
                f"**Run {len(st.session_state.history) - i}** — "
                f"`{run['query'][:60]}` — {run['elapsed']}s"
            )
            for ag in run["agents"]:
                st.markdown(f"- **{ag['name']}**: {ag['output'][:120]}…")
            st.divider()
