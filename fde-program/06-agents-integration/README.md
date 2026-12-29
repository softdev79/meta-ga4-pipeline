![Agents and integration](images/cover.jpg)

# Module 6: From Answering to Acting

**An agent that finds the facts, prepares the refund, and waits for a person** · 5 weeks · about 50 hours · AWS cost: less than 1 USD from your credits

"It tells me that a late parcel gives 10 percent back," says Kavya. "But is *this* parcel late?" The copilot knows the rules. It cannot look anything up, and it cannot do anything. For one small refund Kavya still opens five windows.

Now the machine gets hands. It looks up orders, asks the courier, reads the CRM and prepares the refund. And because hands can break things, most of this module is about limits: who may do what, what happens when a partner does not answer, who signs, and what a stranger's note in the CRM can do.

## After this module you can

- build an agent by hand, and say when you do not need one
- write tools that a model understands and cannot misuse
- connect other companies' systems, with a time limit, retries and a fuse
- put a person into the loop so that they really decide
- build a workflow that waits for days and survives a crash
- limit the damage of prompt injection, also through data
- share tools with other programs through MCP
- test what an agent does, and not only what it says

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [6.1 Hands for the machine](lessons/01-hands-for-the-machine.md) · [6.2 A tool is a small contract](lessons/02-a-tool-is-a-contract.md) | [Lab 6.1: An agent in twenty lines](labs/lab-6-1-twenty-lines.md) |
| 2 | [6.3 Whose hands are these?](lessons/03-whose-hands.md) · [6.4 Partners have bad days](lessons/04-partners-have-bad-days.md) · [6.5 A person decides](lessons/05-a-person-decides.md) | [Lab 6.2: A refund with a person](labs/lab-6-2-a-refund-with-a-person.md) |
| 3 | [6.6 When the power goes out](lessons/06-when-the-power-goes-out.md) · [6.7 Notes from strangers](lessons/07-notes-from-strangers.md) | [Lab 6.3: A bad day](labs/lab-6-3-a-bad-day.md) |
| 4 | [6.8 One plug for everybody](lessons/08-one-plug-for-everybody.md) · [6.9 Does it behave?](lessons/09-does-it-behave.md) | [Lab 6.4: Plug it in, and attack it](labs/lab-6-4-plug-and-attack.md), [Lab 6.5: On AWS](labs/lab-6-5-on-aws.md) |
| 5 | [Quiz](quiz.md) | [Project: The return desk](project/README.md) |

**It works without any AI account.** A small offline brain plays the model, so you can learn everything around it for free. Then you switch to a real one with one variable.

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about eleven minutes |
| [labs/](labs/) | Five labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, the complete agent, two pretend partners and the tests |
| [templates/](templates/) | [Tool card](templates/tool-card.md), [approval matrix](templates/approval-matrix.md), [integration runbook](templates/integration-runbook.md), with a [finished example](templates/examples/integration-runbook-swiftship.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 6.1 to 6.4 | none | | 0 |
| 6.5 | Lambda, DynamoDB, EventBridge Scheduler, SNS, SSM, Bedrock, CloudWatch | yes, or without a model | a few cents, plus about 0.02 USD per hour for the server of Module 3 |

Next module: [Module 7, System design](../07-system-design/README.md)
