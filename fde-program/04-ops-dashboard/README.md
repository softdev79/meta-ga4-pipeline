![The Ops Dashboard](images/cover.jpg)

# Module 4: The Ops Dashboard

**A live screen that people trust, built with React and TypeScript** · 4 weeks · about 40 hours · AWS cost: less than 1 USD from your credits

Your backend is correct, fast and well tested. And nobody at Meridian can see it. Arjun still opens Excel in the morning, because there is no other screen.

You sit next to him for an hour, and then you build one: what is late, where it is stuck, what has just happened. Live, without F5. It tells the truth when the line is broken, and it stays polite when two people press the same button.

## After this module you can

- watch a person at work and turn that into a page with five numbers instead of fifty
- write TypeScript that finds mistakes before a customer does
- build pages with React and know where each piece of data belongs
- show live updates that survive a broken line and a very busy minute
- handle "somebody else was faster" so that people understand it
- make a page work without a mouse and without colours
- publish it with S3 and CloudFront behind one HTTPS address

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [4.1 Five seconds](lessons/01-five-seconds.md) · [4.2 Mistakes before the start](lessons/02-mistakes-before-the-start.md) · [4.3 A page is a function](lessons/03-a-page-is-a-function.md) | [Lab 4.1: Make it yours](labs/lab-4-1-make-it-yours.md) |
| 2 | [4.4 A copy that knows its age](lessons/04-a-copy-that-knows-its-age.md) · [4.5 Live, but calm](lessons/05-live-but-calm.md) · [4.6 Two people, one button](lessons/06-two-people-one-button.md) | [Lab 4.2: When the line breaks](labs/lab-4-2-when-the-line-breaks.md) |
| 3 | [4.7 A screen for everybody](lessons/07-a-screen-for-everybody.md) · [4.8 A robot that clicks](lessons/08-a-robot-that-clicks.md) · [4.9 Out into the world](lessons/09-out-into-the-world.md) | [Lab 4.3: A small box, done properly](labs/lab-4-3-a-small-box.md) and [Lab 4.4: An address for Bhiwandi](labs/lab-4-4-an-address.md) on AWS |
| 4 | [Quiz](quiz.md) | [Project: The screen on the wall](project/README.md) |

You need the backend from [Module 3](../03-platform-backend/README.md) and Node.js 22 or newer. You do not need to know JavaScript. If the first week feels fast, take two days more for lesson 4.2 and type every example.

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about eleven minutes |
| [labs/](labs/) | Four labs with every command and the result you should see |
| [project/](project/README.md) | The project of this module, the complete dashboard and its tests |
| [templates/](templates/) | Screen brief and accessibility check, with a [finished example](templates/examples/) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 4.1, 4.2, 4.3 | none | | 0 |
| 4.4 | S3, CloudFront, and the EC2 server from Module 3 | yes | about 0.02 USD per hour for the server, the website 0 |

Next module: [Module 5, Production RAG](../05-production-rag/README.md)
