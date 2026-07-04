# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import LlmAgent
from google.adk.apps import App
from google.adk.models import Gemini
from google.genai import types
from google.adk.workflow import Workflow, START
from google.adk.events import Event, EventActions
from google.adk.agents.context import Context
from pydantic import BaseModel, Field


class Classification(BaseModel):
    """Pydantic model for user query classification."""

    is_shipping_related: bool = Field(
        description="True if the user query is related to shipping (rates, tracking, delivery, returns). False otherwise."
    )
    reason: str = Field(description="A brief explanation for the classification.")


def get_user_query(node_input) -> str:
    """Helper function to extract user query text from node input."""
    if isinstance(node_input, str):
        return node_input
    if hasattr(node_input, "parts") and node_input.parts:
        return "".join([part.text for part in node_input.parts if part.text])
    if isinstance(node_input, dict) and "query" in node_input:
        return node_input["query"]
    return str(node_input)


def save_query(ctx: Context, node_input) -> Event:
    """Extract and save the query to the state, passing it along to the classifier."""
    query_str = get_user_query(node_input)
    return Event(
        output=node_input,
        actions=EventActions(state_delta={"user_query": query_str}),
    )


# Classification LLM Agent (must be single_turn to be a static graph node)
classifier = LlmAgent(
    name="classifier",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    mode="single_turn",
    instruction=(
        "You are a customer query classifier for a shipping company. "
        "Analyze the user's query and determine if it is related to shipping "
        "(rates, tracking, delivery, returns) or unrelated. "
        "Provide your classification in the required output schema."
    ),
    output_schema=Classification,
)


def route_query(node_input: dict | Classification) -> Event:
    """Router node to route based on classification output."""
    is_shipping = False
    if isinstance(node_input, dict):
        is_shipping = node_input.get("is_shipping_related", False)
    elif hasattr(node_input, "is_shipping_related"):
        is_shipping = bool(node_input.is_shipping_related)

    if is_shipping:
        return Event(actions=EventActions(route="shipping"))
    return Event(actions=EventActions(route="unrelated"))


# LLM Agent to handle shipping queries (must be single_turn to be a static graph node)
shipping_faq_agent = LlmAgent(
    name="shipping_faq_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    mode="single_turn",
    instruction=(
        "You are a customer support representative for a shipping company. "
        "Provide a polite, accurate, and concise answer to the user's shipping query. "
        "The query is about shipping rates, tracking, delivery, or returns."
    ),
)


# LLM Agent to politely decline unrelated queries (must be single_turn to be a static graph node)
decline_agent = LlmAgent(
    name="decline_agent",
    model=Gemini(
        model="gemini-flash-latest",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    mode="single_turn",
    instruction=(
        "You are a customer support representative for a shipping company. "
        "Politely decline to answer the user's query because it is not related to shipping. "
        "Remind them that you can only assist with shipping rates, tracking, delivery, or returns."
    ),
)


# Graph Workflow definition
root_agent = Workflow(
    name="customer_support_workflow",
    edges=[
        (START, save_query),
        (save_query, classifier),
        (classifier, route_query),
        (route_query, {"shipping": shipping_faq_agent, "unrelated": decline_agent}),
    ],
    description="Customer support agent that handles shipping queries or politely declines unrelated ones.",
)


app = App(
    root_agent=root_agent,
    name="app",
)
