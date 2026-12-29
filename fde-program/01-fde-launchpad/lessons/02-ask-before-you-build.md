# Lesson 1.2: Ask before you build

*Reading: 12 minutes. You need: lesson 1.1.*

The director of a school says: "We need an app for the parents."

You could start tomorrow. Login, news, calendar, push messages: eight months of work, and everybody would be happy with the plan. Or you could ask one question first.

"What happens on a normal morning?"

"Oh, the telephone. Two hundred parents call the office between seven and eight."

"Tell me about the last call."

"A mother. She asked if the bus is late."

"Who knows the answer before the parents do?"

"The driver, of course."

![The ask behind the ask](../images/ask-behind-the-ask.png)

One text message from the driver to the parents of his bus. Two weeks of work. The telephone is quiet.

## People ask for solutions

When people come to you, they have thought about their problem for months. So they do not tell you the problem. They tell you the solution that they imagined: an app, a screen, a chatbot, "something with AI". They mean it well. But they do not know what is possible, and you do not know yet what is wrong.

Your job in the first days is to walk back from the solution to the problem.

## Good questions are about yesterday

Bad questions ask for opinions or for the future. People are polite, so they say yes. Good questions ask for things that have happened. Nobody can be polite about facts.

| Weak question | Better question |
|---|---|
| Would a dashboard help you? | How did you find out about the last late order? |
| Is the data good? | Show me an order with a mistake. What did you do with it? |
| Is this important? | What did it cost you last month? |
| What do you want? | What is the first thing you do in the morning? What do you do when it goes wrong? |
| Do you need this fast? | What happens on the day when it is not ready? |

Five questions work in every project. Learn them by heart:

1. **Tell me about the last time this happened.**
2. **What did you do then? Can you show me?**
3. **What does it cost?** In money, hours or customers.
4. **Who has to say yes?** Not only who wants it.
5. **What else should I have asked you?** Ask this at the end, always. The best answers of the week come here.

And one rule: after a good question, be quiet. Count to five. People fill the silence with the truth.

## Do not only talk. Look

"Can you show me?" is stronger than any question. Sit next to the person for an hour. You will see the yellow notes on the screen, the Excel list that nobody mentioned, the telephone number on the wall. That list is often the real system. Everything that you build has to be better than that list, or people go back to it.

## Two people, two truths

The head of infrastructure tells you that the data is clean. The man in the warehouse laughs. Who is right?

Do not decide, and do not ask who is lying. Both tell you what they see from their desk. **Look into the data yourself.** After that you can say: "I found 238 orders with a problem, here they are." Now nobody has to lose.

Contradictions are a present. They show you where nobody has looked for a long time.

## The site survey

While you ask, you fill one page. We call it the **site survey**, like the people who measure a piece of land before somebody builds on it. It has seven boxes:

| Box | What you write |
|---|---|
| People | who sponsors, who owns the systems, who uses them, who can say no |
| Systems | what runs, which version, who repairs it, what depends on it |
| Data | where it is born, how much, how clean (counted, not believed) |
| Access | how you may reach it, and what is forbidden |
| Quiet hours | when you may read, when nobody may change anything |
| Rules | private data, countries, how long you may keep it |
| Dates | what happens when, for example a sale or an audit |

Take the empty one from [templates/site-survey.md](../templates/site-survey.md). A finished example is in [templates/examples](../templates/examples/site-survey-meridian.md), but do the exercise below first.

## One sentence for the problem

At the end of the discovery you must be able to write one sentence:

> **Who** has **which problem**, **how often**, **what does it cost**, and **why** does it happen?

For the school: *Every morning about 200 parents call the office because the bus may be late and nobody tells them. Two people answer the telephone for an hour and do nothing else.*

Read this sentence to the customer. When they say "Yes, exactly", you are ready to design. When they say "Well, it is more that...", you have just saved some weeks.

## Try it: your first day at Meridian

The FDE Lab in this program plays the people for you. It works without the internet and without AI. You get twenty-odd minutes with each person, and they answer only what you ask.

```bash
cd fde-program/fde-lab
python -m fdelab play meridian-legacy
```

Take 60 minutes and a sheet of paper. At the end you get points for your questions, your problem sentence, your design and your defence. Play it again next week: most people start with about 50 points and reach 80.

## What goes wrong

- **You talk too much.** If you have spoken more than one third of the time, you did a presentation and not a discovery.
- **You stop at the sponsor.** Priya pays. Arjun has the problem. Harish has the key. Meera can stop everything. You need all four in the first week.
- **You ask "why" like a policeman.** "Why do you do that?" sounds like blame. "How did this begin?" gets the same answer, and a smile.

## Remember

- People ask for solutions. Walk back to the problem.
- Ask about the last time, not about the future.
- When two people disagree, look into the data.
- One sentence: who, what, how often, how much, why.

## Check yourself

**1. A manager says: "We need a chatbot on our website by June." Which three questions do you ask first?**

<details>
<summary>Answer</summary>

For example: What happened that made you think of it? Can we listen to the last ten customers who called? What happens in June? You want to know the problem, the number and the reason for the date.

</details>

**2. Why is "Would you use this?" a weak question?**

<details>
<summary>Answer</summary>

It is about the future, and people are polite. Nearly everybody says yes. Ask what they did last time, that is a fact.

</details>

**3. Who can stop your project, although they never came to a meeting?**

<details>
<summary>Answer</summary>

Mostly the owner of the old system and the person for security and data protection. Find them in the first week and ask what they need from you.

</details>

Next: [Lesson 1.3, Four papers of one page](03-four-papers.md)
