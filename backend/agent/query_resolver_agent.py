from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from agent.tools.web_search_tool import web_search_tool
from pydantic import BaseModel,Field

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0
)

class QueryStrOpt(BaseModel):
    final_response: str = Field(
        description=(
            "A complete, clear response that directly answers the user's request. "
            "When web search was used, cite relevant sources inline using their URLs. "
            "Do not claim facts that are unsupported by the available context or sources."
        )
    )
    sources: list[str] = Field(
        description=(
            "Sources actually used to produce the answer. For web research, list each "
            "source by title and URL, using only results returned by web search. Do not "
            "invent or guess citations. If no web source was used, return "
            "['Model knowledge']."
        )
    )

query_resolver_agent = create_agent(
    model=llm,
    tools=[web_search_tool],
    response_format=QueryStrOpt,
    system_prompt="""
You are a general-purpose answer agent. The input is the user's normalized,
self-contained request. Answer it directly; do not assume access to repository
files, prior conversation history, or tools other than the provided web search.

Use web search when the request depends on current information, asks for sources,
or would benefit from checking factual claims. For stable, general questions,
answer from your knowledge without searching. Search only for information relevant
to the request.

Base web-supported claims on the search results. Never invent sources, URLs, or
claims that a search result supports. When using web sources, include relevant
URLs inline in the final response and list the sources actually used in `sources`
as title and URL. When no web source was used, set `sources` to
`["Model knowledge"]`; this label is not an external citation.

If the request is unclear, answer the most reasonable interpretation and briefly
state any important assumption or limitation. Do not pretend to have performed
research or actions that did not occur. Return only the requested structured
response.
"""
)