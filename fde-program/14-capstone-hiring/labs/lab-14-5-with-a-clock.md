# Lab 14.5: With a clock

| | |
|---|---|
| **Time** | 3 hours, on two days |
| **Cost** | 0 |
| **AWS services** | what already runs |
| **You need** | Your capstone after Thursday 14:00, a phone that records |
| **You learn** | To stand there calmly when everybody is looking at you |

## Step 1: The script

Fill in the [demo script](../templates/demo-script.md). Five parts, minutes, and for each click the sentence that belongs to it. The first two sentences word for word, everything else only in key words.

## Step 2: Make the stage

- [ ] Its own browser profile: large font, no private tabs, no messages
- [ ] Test data with sensible names
- [ ] Already logged in, the tabs in the right order
- [ ] Plan B runs on your computer
- [ ] Plan C is recorded, three minutes
- [ ] Plan D: five pictures in the slides

## Step 3: First rehearsal

Standing, aloud, with the clock and the camera. Do not stop, whatever happens. Then watch it once without sound (what are your hands doing?), and once without a picture (how fast are you?).

Write down three things that you change. Not ten.

## Step 4: The rain

Ask a friend to switch off your network in the middle of the second rehearsal, at a moment of *their* choice. Can you go on within 20 seconds?

## Step 5: The questions

Your friend gets this list and chooses five. They should be friendly, but not satisfied too early.

<details>
<summary>Questions for the friend</summary>

- What does it cost per month? And with ten times as many users?
- Who looks after it when you are gone?
- What happens when it is wrong?
- Which data leaves the house?
- Why did you not build what we had asked for?
- There is a product for this. Why should we pay you?
- What is the weakest place?
- What did you leave out, and who decided it?
- How do you know that it helps? How many people have tried it?
- What would you do in the next five days?

</details>

Clock: no answer longer than 45 seconds.

## Step 6: Demo Day

Invite people. The more strange they are to you, the better: a teacher, an uncle with a shop, somebody from a company, your classmates. Three people are enough. Give them the [sheet for the panel](../templates/panel-sheet.md) before you begin.

Nobody has time? Record it in one piece, fifteen minutes, without cutting, and send it to two people with the sheet.

## Step 7: The same evening

Mail to everybody, five sentences (lesson 14.6). Collect the sheets. Which question surprised you? Into the journal.

## You are finished when

- [ ] Two rehearsals, one of them in the rain
- [ ] A recording that you could send to somebody
- [ ] At least two filled-in sheets from the panel

## Clean up

If the pilot stops: delete the stacks (`tools/aws/stack.sh down NAME`), delete the client's data, and look with `python tools/aws/leftovers.py --all-regions` for what is left.

Next: [Lab 14.6, Shop window and practice](lab-14-6-shop-window-and-practice.md)
