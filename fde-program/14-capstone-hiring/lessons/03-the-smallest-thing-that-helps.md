# Lesson 14.3: The smallest thing that helps

*Reading: 9 minutes. You need: Monday behind you.*

Monday evening. Your notebook has 23 good ideas. You have three days to build. A beginner asks: "How do I manage as many as possible?" An engineer asks: "Which one?"

## Three questions for each idea

Take an example from a client who is not in the Lab: Annapurna, a bakery with 12 shops. "We want an AI that predicts how much bread we need." On Monday you learned that the shops order by phone at 21:00, one tired person types it in, and one order in nine is wrong.

![Which idea?](../images/ideas.png)

For each idea, ask:

1. **Whom does it help, on Friday, by name?** If the answer is "the company", it helps nobody.
2. **How would we notice?** A number that can move within two weeks.
3. **What is the thing that we are least sure about?** Build that first.

For Annapurna:

- *The prediction*: helps the bakery, perhaps, in half a year. The data is wrong in one line of nine. It would predict nonsense very precisely.
- *A small page where the shops type the order themselves*: helps Mr Shinde, who types 12 orders each evening. Fewer wrong orders from the first night. And it produces clean data, for a prediction that makes sense later.

The second one sounds boring. It is the right one. **The best solution is often so simple that the client is a little disappointed for ten seconds.** Then they see the number.

## Is AI needed at all?

You have learned RAG and agents, and you want to show them. The question is not "can I use it?" but "what would be worse without it?"

- Is there a rule that you can write down? Then write it down. A rule is free, fast, and always the same.
- Is it language, a photo, a mess of texts? Then AI is probably right.
- Can a mistake hurt somebody? Then a person decides, and the AI prepares.

If your solution contains no AI, although the client asked for it: say so, and say why. If it does, bring the twenty questions with answers. Both are strong. Weak is only "we added AI".

## No, with a door

The client wanted a prediction. You bring something else. How do you say that?

Not: "That is not a good idea." But in three steps:

1. **Their goal, in their words.** "You want less bread in the bin."
2. **What you have seen.** "I looked at 900 orders. One in nine is typed in wrongly in the evening. A prediction would learn from the wrong numbers, and be wrong very precisely."
3. **What you propose, and what becomes of their idea.** "I propose that the shops type the order themselves, from next week. After three months we have clean numbers. If there is still bread in the bin, we build the prediction, and then it will be right."

You did not say "no" to them. You said yes to the goal.

## Fake what is not the point

In a demo of five days, you may leave things out, *if you say it*. A good demo has one part that is real to the bone, and the rest is made of paper:

- Real: the thing that you were least sure about, with the client's real data
- Paper: the login with two test users, the e-mail that only appears in a list, one language

On the slide there is a small line: "Real today: … · Not yet: …" The word for this is honesty, and the panel respects it. The word for the other thing is fraud.

## What it costs

Before you build, calculate for one minute: what does a month cost, on the free account and later at the client? Your tools of Module 11 can do it. In the capstone, everything has to fit into the free account. A Lambda function, a DynamoDB table and a page on CloudFront cost nearly nothing at this size. For five days you need no Kubernetes. If you want to show it, do so because the client needs it, not because you can.

## Try it

Write your ideas on small papers. One idea on each. Then throw away one after the other until a single one is left. The last three that you threw away are the slide "What comes next".

## What goes wrong

- **Two half things.** The panel remembers what did not work.
- **A platform.** "With this we could later do everything." Later. On Friday you need one thing.
- **The risk is left for the end.** "I still have to check if the data can do that" on Thursday.

## Remember

- By name, with a number, the uncertain part first.
- Boring and useful beats clever and half finished.
- Say yes to the goal, and bring a better way.

## Check yourself

**1. The client asks for a prediction. You find out that one entry in nine is wrong. What do you build?**

<details>
<summary>Answer</summary>

First something that makes the entries right, and helps somebody at once. The prediction is on the slide "What comes next", with the reason.

</details>

**2. In your demo the e-mails are not really sent. Do you have to mention it?**

<details>
<summary>Answer</summary>

Yes, one line is enough: "The mail is only shown here." If somebody from the panel finds it out, they will ask what else is not real.

</details>

**3. How do you know that your idea is small enough?**

<details>
<summary>Answer</summary>

You can say it in one sentence with a name and a number, and the thin line through everything works on Tuesday evening.

</details>

Next: [Lesson 14.4, Friendly enemies](04-friendly-enemies.md)
