# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.code_executors import BuiltInCodeExecutor
from google.adk.sessions import InMemorySessionService
from google.adk.tools import google_search, AgentTool
from google.genai import types
import asyncio

APP_NAME="Multi-Agent System"
USER_ID="user1234"
SESSION_ID="1234"

math_agent = Agent(
    name="math_expert",
    model="gemini-2.0-flash",
    instruction="Perform complex calculations using your code executor.",
    code_executor=BuiltInCodeExecutor()
)

# 2. Create a specialized Search Agent
search_agent = Agent(
    name="researcher",
    model="gemini-2.0-flash",
    instruction="Browse the internet using Google Search to answer to questions.",
    tools=[google_search]
)

# 3. Create the Root Coordinator (No tools of its own, just delegates)
root_agent = Agent(
    name="root_coordinator",
    model="gemini-2.0-flash",
    instruction="""
    You are a coordinator. 
    1. If a prompt requires generating or running code, or performing math operations, transfer to 'math_expert'.
    2. If the prompt given by the user requires answers that must be found by browsing the internet, transfer to 'researcher'.
    3. IMPORTANT: Once 'math_expert' or 'researcher' generates the code or result, you must take that output and display it directly to the user in your response. 
    Do not just say you transferred it; actually show the result.
    """,
    tools=[
        AgentTool(agent=math_agent),
        AgentTool(agent=search_agent)
    ]
)

# Session and Runner
async def setup_session_and_runner():
    session_service = InMemorySessionService()
    session = await session_service.create_session(app_name=APP_NAME, user_id=USER_ID, session_id=SESSION_ID)
    runner = Runner(agent=root_agent, app_name=APP_NAME, session_service=session_service)
    return session, runner

# Agent Interaction
async def call_agent_async(query):
    content = types.Content(role='user', parts=[types.Part(text=query)])
    session, runner = await setup_session_and_runner()
    events = runner.run_async(user_id=USER_ID, session_id=SESSION_ID, new_message=content)

    async for event in events:
        if event.is_final_response():
            final_response = event.content.parts[0].text
            print("Agent Response: ", final_response)

if __name__ == "__main__":
    asyncio.run(call_agent_async("What is the square root of 15241 multiplied by 12.5?"))

from google.adk.apps.app import App

app = App(root_agent=root_agent, name="my_agenttwo")
