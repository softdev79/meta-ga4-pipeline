# Stories: two examples

*They show the form. They are not yours: a borrowed story breaks at the second question.*

## They wanted something else than what they needed

- **Situation:** In my capstone a bakery with 12 shops asked for an AI that predicts how much bread they need. They had one week, and the budget was already approved.
- **Task:** I was alone, and I had to show something that helps on Friday.
- **Action:** On Monday evening I went to a shop at nine, because the orders are made then. I saw that they phone them through, and one man types them in. I compared 900 orders with the delivery notes: one in nine was wrong. So I showed the owner that a prediction would learn from wrong numbers. I proposed a small page on which the shops order themselves, and that in three months we look again at the prediction, with clean data.
- **Result:** The owner agreed after ten minutes. In the test on Wednesday there was no wrong order, although with only one shop, so that is no proof yet.
- **Since then** I go and look at the moment when the work is done, and not only into the meeting.

**The second question will be:** "What if he had insisted on the prediction?" **Answer:** "I would have built the smallest one, and measured it against 'as yesterday'. I think that 'as yesterday' would have won, and then he would have seen it himself."

## My own mistake

- **Situation:** In my practice project I had written a script that checks a server.
- **Task:** Others used it to decide whether a server is safe.
- **Action:** I had decided that one exit code was harmless. It was not: the script stopped in the middle, and the report said "no problems". I noticed it because another machine had fewer lines than mine. I told everybody who had used it to run it again, and repaired it.
- **Result:** On one server that had looked clean there were ten problems.
- **Since then** each of my scripts writes a last line, "finished, 24 of 24 checks", and I test my tools on something that I broke on purpose.

**The second question will be:** "How did the others react?" **Answer:** your own.
