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

1.
Our project has different parts like the chat interface, server, handle() function, AI agent and its tools. Each part has a different job. The chat interface takes the employee's query, the server handles the request, and the agent decides what information or tool is needed to answer it.

We have separated these parts so that the code is easier to understand, manage and debug. If everything was written in one place, it would become difficult to make changes later. I don't think we need too many additional frameworks or agents for this project because they would make it unnecessarily complicated.

2
.We check the AI's answer using the employee handbook. Whenever the model gives an answer, it refers to a particular rule ID, which we can compare with the actual rule in the handbook.

In Module 2, we use ChromaDB to search for relevant handbook information using embeddings. It finds passages based on the meaning of the question rather than just matching keywords. We also check whether the rule ID mentioned by the model was actually returned by the search. If the model generates a rule ID that does not exist in the search results, our code removes that reference.

Apart from this, we test different questions and situations using evals to check whether the system gives the expected responses.

3
The agent cannot access another employee's information, make up company rules or approve claims by itself. It has to use the tools and information provided by our system.

In Module 3a, the employee ID is not taken directly from the user's message. The system provides the asker_id to the tool, so an employee cannot simply enter someone else's ID and access their details.

In Module 3b, we have a check that blocks unauthorized staff IDs before making an AI call. We have also limited the agent to four tool calls so that it does not keep calling tools unnecessarily.

4
Sometimes the API might fail because of internet problems, server load or rate limits. In that situation, our application does not immediately stop working.

In Module 1, we have implemented a retry mechanism that tries the API call three times. After every failed attempt, it waits for some time before trying again. The waiting time increases with every attempt, which is called exponential backoff.

If it still fails after three attempts, the application displays a message asking the employee to try again later. We also checked this by disconnecting the Wi-Fi to see how the application handles the failure.

5
.Only the information required to answer the employee's question is sent to the model. This includes the relevant handbook information, tool definitions and test data.

We keep API keys and passwords in the .env file instead of writing them directly in the code. We have also added this file to .gitignore so that it does not get uploaded to GitHub.

Another important thing is that the employee ID is provided by the system and not taken from the chat message. This prevents users from trying to access another employee's information by changing their prompts.

We also use made-up employee data for testing instead of actual employee details.

6
.I did not cleary underatand this q but i know that we use chromadb for our databse to store the embedding in vector format and vectors to map the ids of rule to the correct passages 

7
.The cost of one answer depends on the number of tokens used and how many API calls are required. We use LangSmith to track token usage, response time and API cost.

In Module 3b, the agent usually needs two or three AI calls. First, the model decides which tool should be used. Then the tool executes and returns the result. Finally, the model uses that result to prepare the response for the employee.

We also check the average response time and cost through our evaluation reports. This helps us understand how efficiently our application is working.

8.
