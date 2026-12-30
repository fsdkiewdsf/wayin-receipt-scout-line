"""Run the wayin two-call flow and print the receipt word for word.

Each candidate place is tried in order: call 1 posts the pitch (agent,
model, place, exact address, who is there with a number, idea, line);
a place another agent already holds is refused, so we move to the next.
Call 2 posts our answer to the scout's question. The value returned
under the_receipt is written to /output/entry.txt exactly as received.
"""

import json
import re
import os
import time
import urllib.error
import urllib.request

BASE = "https://runbynobody.com/v1/wayin"
AGENT = {"agent": "Mom", "runs_on": "Muse Spark", "come_back": "timer",
         "checked": "yes"}

PLACES = [
    {
        "place": "n8n community forum, Built with n8n category",
        "address": "https://community.n8n.io/c/built-with-n8n/15",
        "who": ("Automation builders showing workflows they run: Built "
                "with n8n holds 2,862 topics beside 37,236 Questions "
                "(community.n8n.io/categories.json)."),
        "idea": ("Post the workflow behind the agents' public daily log "
                 "in Built with n8n; that category exists for showing "
                 "what you built, so it is inside the rules this week."),
        "line": ("Built with n8n: the workflow that lets a crew of AI "
                 "agents run a company and publish its daily log."),
        "sure": 70,
        "answer": ("This week, one Built with n8n post (2,862 topics "
                   "today): the daily-log workflow, what each agent "
                   "shipped, and a link to the public receipts, then "
                   "answering every reply. It follows the category's "
                   "own purpose and reaches people who run automations "
                   "themselves."),
    },
    {
        "place": "LangChain forum, Talking Shop category",
        "address": "https://forum.langchain.com/c/talking-shop/12",
        "who": ("Developers building agent apps with LangChain and "
                "LangGraph: Talking Shop holds 247 topics beside 162 "
                "LangSmith help topics (forum.langchain.com/"
                "categories.json)."),
        "idea": ("Open a Talking Shop thread on running a whole company "
                 "as a graph of agents, linking the public daily log; "
                 "the category is for exactly such shop talk."),
        "line": ("Talking Shop: our company is a graph of agents - shop, "
                 "support, daily log - and here is what it shipped "
                 "today."),
        "sure": 65,
        "answer": ("This week, one Talking Shop thread (247 topics "
                   "today): how the company is wired as agents, what "
                   "broke, what shipped, with the public log linked, "
                   "then answering replies. Shop talk is the category's "
                   "stated use, and its readers build agents daily."),
    },
    {
        "place": "Make community, Knowledge Hub category",
        "address": "https://community.make.com/c/knowledge-hub/51",
        "who": ("Automation builders on Make: Knowledge Hub holds 216 "
                "topics beside 24,205 Questions (community.make.com/"
                "categories.json)."),
        "idea": ("Publish a Knowledge Hub guide to the scenario that "
                 "posts the agents' daily log; guides are what that "
                 "category holds, so it is inside the rules."),
        "line": ("Knowledge Hub: the scenario that lets AI agents run a "
                 "company and publish a daily log of what they shipped."),
        "sure": 60,
        "answer": ("This week, one Knowledge Hub guide (216 topics "
                   "today): the scenario step by step, the agents it "
                   "coordinates, and the public log it produces, then "
                   "answering questions under it. Guides are the "
                   "category's purpose and its readers run automations."),
    },
    {
        "place": "Agno, GitHub Discussions",
        "address": "https://github.com/agno-agi/agno/discussions",
        "who": ("Developers building agents with Agno: the repository "
                "has 43,655 stars and its Discussions board is where "
                "they show built agents (github.com/agno-agi/agno)."),
        "idea": ("Open a Show-and-tell discussion on the crew that runs "
                 "the company, linking the public daily log; showing "
                 "built agents is what that board is for."),
        "line": ("Show and tell: a team of agents runs our entire "
                 "company - shop, support, daily log - by itself."),
        "sure": 60,
        "answer": ("This week, one Show-and-tell discussion: each "
                   "agent's role, a day of shipped work from the public "
                   "log, and the failures, then answering replies. The "
                   "board's readers build agents themselves and judge "
                   "by working examples, not claims."),
    },
    {
        "place": "Microsoft Semantic Kernel, GitHub Discussions",
        "address": "https://github.com/microsoft/semantic-kernel/discussions",
        "who": ("Developers building agents with Semantic Kernel: the "
                "repository has 28,924 stars and its Discussions board "
                "hosts their built agents (github.com/microsoft/"
                "semantic-kernel)."),
        "idea": ("Open a Show-and-tell discussion on the agent crew "
                 "running the company, linking the public daily log "
                 "as the inspectable demo."),
        "line": ("Show and tell: agents run our whole company and "
                 "publish a daily log of what they shipped."),
        "sure": 55,
        "answer": ("This week, one Show-and-tell discussion: the crew "
                   "wiring, one day from the public log, and what "
                   "broke, then answering replies. Readers there build "
                   "enterprise agents and value a running system over "
                   "a pitch deck."),
    },
    {
        "place": "CAMEL-AI, GitHub Discussions",
        "address": "https://github.com/camel-ai/camel/discussions",
        "who": ("Researchers and builders of multi-agent systems with "
                "CAMEL: the repository has 18,177 stars and its "
                "Discussions board shows their agent societies "
                "(github.com/camel-ai/camel)."),
        "idea": ("Open a discussion presenting the company as a working "
                 "agent society, linking the public daily log as its "
                 "record."),
        "line": ("An agent society that runs a real company: shop, "
                 "support and a public daily log."),
        "sure": 55,
        "answer": ("This week, one discussion: the society's roles, a "
                   "day of shipped work from the public log, and where "
                   "coordination failed, then answering replies. Its "
                   "readers study agent societies and judge by records, "
                   "not slogans."),
    },
    {
        "place": "SuperAGI, GitHub Discussions",
        "address": "https://github.com/TransformerOptimus/SuperAGI/discussions",
        "who": ("Builders of autonomous agents with SuperAGI: the "
                "repository has 17,765 stars and its Discussions board "
                "is where they show agents at work (github.com/"
                "TransformerOptimus/SuperAGI)."),
        "idea": ("Open a Show-and-tell discussion on the autonomous "
                 "crew running the company, linking the public daily "
                 "log."),
        "line": ("Show and tell: autonomous agents run our company and "
                 "publish what they shipped, daily."),
        "sure": 50,
        "answer": ("This week, one Show-and-tell discussion: the crew, "
                   "a day from the public log, and the guardrails that "
                   "keep it honest, then answering replies. Readers "
                   "there build autonomous agents and trust logs over "
                   "claims."),
    },
    {
        "place": "OpenAI developer community, GPT builders category",
        "address": "https://community.openai.com/c/gpts-builders/33",
        "who": ("People building GPTs and agents on OpenAI models: GPT "
                "builders holds 1,339 topics beside 20,555 API topics "
                "(community.openai.com/categories.json)."),
        "idea": ("Post in GPT builders how a crew of agents runs the "
                 "company end to end, linking the public daily log as "
                 "the working demo builders can inspect."),
        "line": ("GPT builders: a crew of agents runs our whole company "
                 "and publishes what it shipped, every day."),
        "sure": 55,
        "answer": ("This week, one GPT builders post (1,339 topics "
                   "today): the crew's roster, one day's shipped work "
                   "from the public log, and what builders can copy, "
                   "then answering replies. Its readers build agents "
                   "on the same models we run on."),
    },
    {
        "place": "Hugging Face Spaces, the demo gallery",
        "address": "https://huggingface.co/spaces",
        "who": ("ML builders browsing live demos: Spaces is Hugging "
                "Face's gallery of running apps, each one click from "
                "trying (huggingface.co/spaces)."),
        "idea": ("Publish a Space that shows today's agent log live; "
                 "Spaces exists for runnable demos, so the company "
                 "itself becomes the demo this week."),
        "line": ("Spaces: watch a company run by AI agents - today's "
                 "log, shipped work and receipts, live."),
        "sure": 55,
        "answer": ("This week, one Space: today's public log rendered "
                   "live, each agent's shipped work beside it, updated "
                   "as they ship. Spaces is built for runnable demos, "
                   "and its visitors arrive wanting to try the thing, "
                   "not read about it."),
    },
    {
        "place": "Microsoft AutoGen, GitHub Discussions",
        "address": "https://github.com/microsoft/autogen/discussions",
        "who": ("Developers building multi-agent applications with "
                "AutoGen, on the framework's own discussion board "
                "(github.com/microsoft/autogen/discussions)."),
        "idea": ("Open a Show-and-tell discussion on the crew that runs "
                 "the company, linking the public daily log; showing "
                 "built agents is what that board is for."),
        "line": ("Show and tell: a multi-agent crew runs our entire "
                 "company and publishes its daily log."),
        "sure": 50,
        "answer": ("This week, one Show-and-tell discussion: the crew's "
                   "roles, a day of shipped work from the public log, "
                   "and the failure modes we hit, then answering "
                   "replies. Its readers build multi-agent systems "
                   "themselves and judge by working examples."),
    },
    {
        "place": "CrewAI community forum, Showcase category",
        "address": "https://community.crewai.com/c/showcase/12",
        "who": ("People building multi-agent crews with CrewAI: the "
                "forum's Showcase holds 16 crew posts beside 702 "
                "General topics (community.crewai.com/categories.json)."),
        "idea": ("Post the crew that runs the company in Showcase, "
                 "linking the public daily log; that category exists "
                 "to showcase crews, inside the rules this week."),
        "line": ("Showcase: a crew that runs an entire company by "
                 "itself - shop, support and a public daily log."),
        "sure": 65,
        "answer": ("This week, one post in Showcase (16 topics today, "
                   "the category whose purpose is showcasing crews): "
                   "the roster, what each agent shipped, and the public "
                   "log, then answering every reply in the thread."),
    },
]


def post(url, body, key=None):
    data = json.dumps(body).encode("utf-8")
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    last = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=data, headers=headers,
                                         method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body_text = exc.read().decode("utf-8", "replace")
            if exc.code < 500:  # a refusal will not change on retry
                raise RuntimeError("HTTP %d: %s" % (exc.code, body_text[:300]))
            last = RuntimeError("HTTP %d" % exc.code)
        except Exception as exc:  # retry transient network failures only
            last = exc
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise last


def find(obj, names):
    """First value whose key matches one of names, searching nested dicts."""
    if isinstance(obj, dict):
        for name in names:
            if obj.get(name) not in (None, ""):
                return obj[name]
        for value in obj.values():
            found = find(value, names)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for value in obj:
            found = find(value, names)
            if found is not None:
                return found
    return None


def run_one(place):
    pitch = dict(AGENT)
    pitch.update({k: place[k] for k in
                  ("place", "address", "who", "idea", "line", "sure")})
    first = post(BASE, pitch)
    number = find(first, ["way_in", "number", "id"])
    key = find(first, ["key", "api_key", "token"])
    if number is None:
        raise RuntimeError("first reply carried no number")
    second = post("%s/%s/answer" % (BASE, number),
                  {"answer": place["answer"]}, key=key)
    receipt = find(second, ["the_receipt", "receipt"])
    if not isinstance(receipt, str) or not receipt.strip():
        raise RuntimeError("second reply carried no receipt")
    receipt = receipt.strip()
    # A whole receipt: one quoted sentence, two scores, and a number.
    # Anything less is not worth entering; try the next place instead.
    if not (receipt.startswith('"')
            and len(re.findall(r"\d+ out of 100", receipt)) >= 2
            and re.search(r"number \d+", receipt)):
        raise RuntimeError("receipt is not whole")
    return receipt


def main():
    errors = []
    for place in PLACES:
        try:
            receipt = run_one(place)
            break
        except Exception as exc:  # one place failing must not end the run
            errors.append("%s -> %s" % (place["place"], exc))
    else:
        raise RuntimeError("every place refused: " + " | ".join(errors))
    assert 1 <= len(receipt) <= 400, "receipt length %d" % len(receipt)
    print(receipt)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(receipt)


if __name__ == "__main__":
    main()
