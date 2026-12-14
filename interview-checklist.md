# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.Module 1: The architecture is chat page to main.py, then handler.py, then gemini_client.py, then Gemini AI. There are these many modules because each module has a different task like chat page is teh front end, main.py is the main program where user enters query, handler.py checks the queries and gives them to gemini api. gemini api takes it and gives it to gemini to process and then it gives the answer.
Module 3a: handler.py receives the user's message with their asker ID.mcp_runtime.py opens a stdio connection to the tool server per request. Finnacle_mcp_server/server.py hosts the tools and reads asker_id directly from ctx.request_context.meta. There are theses many parts for securityisolation and clean decoupling.  
Module 3b: handler.py receives the message and authenticated asker_id, running the guard first before opening an MCP session.guard.py checks the message in code for any staff ID other than the asker_id and returns an immediate refusal before any AI call happens. agent.py runs a StateGraph with a model step, a tool step and a routing edge that loops back to the model until it finishes or hits the MAX_AI_CALLS (4) limit.There are this many steps for clean deteminisitic safety and clean safety of execution vs routing.
Module 6: Test cases define input/output pairs for the help desk. Test runner executes each case by calling the actual desk functions and comparing results to expectations. Replay mode intercepts Gemini API calls and returns pre-recorded responses from disk.
2.Module 2: We will check the citations given by the answer
Module 6: you know the AI's answer is right by comparing its outputs against expected scenarios and rules in evals/scenarios.yaml
3. Module 3a: The agent is not allowed to search the private expense claim of another employee. This is enforced in get_my_expense_claims by reading the authenticated asker_id directly from the system-populated _meta context.  
Module 3b: The agent is not allowed to access another employee's private claims or get stuck in an infinite tool-calling loop. This is done by pre-llm guard and call limit.
Module 4: AI model is not allowed to decide whether a claim is approved, refused, or sent to a manager. This is done as ai only read and python decides.
Module 5: The agent is not allowed to do anything here.
4.Module 1: If api fails then it tries three times, each time with an icreasing amount of time in between like 1s, 2s, 4s. Then it sends an apology.
5.Module 1: The query of the user goes to the model. Keys in .env dont go as they are private.
6.Module 2: It relies on vector embeddings which converts all rules to numbers, cosinesimilarity which how similar two vectors areand chromaDB which organizes vectors.
Module 3b: it uses a Directed State Graph that connects a model step, a tool step, and a conditional routing edge. Regex Pattern Matching taht scans the incoming message for whole-word staff IDs before any AI call is made
Module 4: It relies on a set of normalized pairs and decision table.
Mosule 5: It relies on HMAC-SHA256 signing + hmac.compare_digest which signs the token's fields with a secret key so any alteration breaks the signature. Single conditional UPDATE with rowcount is used which atomically checks and updates the claim status in one database operation.
7.Module 1: It costs around 50 tokens of gemini ai as per query and takes around 2-3 seconds
Module 4: The receipt takes around 4-6 secs and areound 1500 credits the yes file it takes around 200ms and 0 credits.
Module 6: Cost: ₹0 on the free tier, or an estimated $0.0090 across the entire run
Latency: 3.73 s median recorded live latency per case across the 12 cases that call Gemini
8.Module 1:I built the call_gemini() function. I checked the recommendatons of kiro like time between tries etc.
Module 2: The split_into_rules() was buillt which parses the markdownand extracts 12 rules.. Then we built search() which takes a question and finds 5 most relevant rules and returns them with a score. Then we built found_rule_ids() which filters gemini's replies to show only rule ids.
Module 3a: I built a secure MCP tool called get_my_expense_claims that lets employees retrieve their own expense claims. We built it by answering the questions asked by kiro and following the G.U.I.D.E. workflow.
Module 3b: i built guard.py which is a pre-filter that checks every message for other employees' staff IDs, if found, it refuses the message before any AI call happens. 
agent.py which is a LangGraph StateGraph that runs an AI agent loop. I built it by answering the questions of kiro and following the G.U.I.D.E workflow.
Module 4: We built decide_claim() function in claim_rules.py a pure Python function that decides whether to approve, refuse, or send expense claims to a manager. I answered kiro's questions and followed G.U.I.D.E workflow.
Module 5: I created four functions in links.py that create signed approval links for managers to decide claims. sign() which computes HMAC-SHA256 signatures as 64-character hex strings. make_token() which assembles tokens: claim_id.decision.expiry.signature. check_token() which validates token format, verifies signatures using constant-time. record_decision() which records decisions with one atomic UPDATE that checks status in the WHERE clause. I answered kiro's questions and followed G.U.I.D.E workflow.
Module 6: I added two test cases to scenarios.yaml: receipt-normal and receipt-hidden-instruction. Both cases run in replay mode using pre-recorded Gemini responses. I answered kiro's questions and followed G.U.I.D.E workflow.
