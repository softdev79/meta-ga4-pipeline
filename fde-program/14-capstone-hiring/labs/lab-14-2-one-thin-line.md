# Lab 14.2: One thin line

| | |
|---|---|
| **Time** | 4 hours |
| **Cost** | less than 0.01 USD |
| **AWS services** | Lambda with a function URL, DynamoDB |
| **You need** | Lab 14.1, your account or only your computer |
| **You learn** | To have something on the internet on the first day of building |

This is the Tuesday of your capstone. In the evening, one click travels through everything.

## Step 1: One sentence

Complete it, and stick it to your screen:

> With this, **NAME** can **DO ONE THING**, and we see that it helps because **NUMBER** goes from … to … .

If you need an "and" in it, it is two things. Cross one out.

## Step 2: Draw the line

Four boxes on paper: *page → program → data → what the person sees*. Write on each arrow what travels there. That is your architecture. For five days, it has to be so small.

## Step 3: What do you take?

| You need | Take it from |
|---|---|
| A small service with an address in the internet | `06-agents-integration/project/aws` (Lambda and DynamoDB), or `08-…/project/aws` |
| A page | `04-ops-dashboard/project`, thrown out until only one page is left |
| A page without React | One HTML file that the Lambda function itself sends. Completely enough |
| Login and roles | `03-platform-backend/project` |
| Search in documents with sources | `05-production-rag/project` |
| Reading a text or a photo | `06-…`, `08-…`, with limits and a person |
| Without AWS | the same on your computer, with SQLite |

Copy only what you use. Each file that you take, you must be able to explain.

## Step 4: Build it, ugly

The order: a page with one button that calls the program. The program answers with "hello". It writes one line into the table. It reads it back. **Then bring it out.** Only after that comes the real logic.

Look at the clock. If the thin line is not on the internet after three hours, make it thinner.

## Step 5: With real data

Put twenty lines of the client's data into it. Not invented ones. What breaks? (Something does.)

## Step 6: Three lines

What did I decide, why, what surprised me? Into the journal. Commit.

## You are finished when

- [ ] One click travels through everything, on an address that your friend can open
- [ ] It works with twenty real lines
- [ ] Your sentence has no "and"
- [ ] The budget alarm of your account is on

## If something does not work

| What happens | What to do |
|---|---|
| You are stuck on the deployment | Clock on 45 minutes. Then take the smaller way: one Lambda function that sends the page, too |
| "I need a queue, a cache and Kubernetes" | For whom, on Friday? |
| The data is wrong | Good that you know it on Tuesday. Clean the twenty lines by hand, and write down what you did |

## Clean up

Not today: it runs until Friday. It costs less than a cent. On Friday evening: `tools/aws/stack.sh down NAME`, then `python tools/aws/leftovers.py`.

Next: [Lab 14.3, Hands off](lab-14-3-hands-off.md)
