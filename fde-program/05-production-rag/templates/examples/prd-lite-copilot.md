# PRD-lite: Support copilot

*1 March 2027. Agreed with Sofia Khan (support) and Daniel Fernandes (technology). Read by Meera Nair and Grace Thomas.*

## The problem

Almost half of all support tickets (48% of 900) are about refunds and returns, and each takes 15 minutes in the middle, because the rules are spread over ten documents and a WhatsApp group. So people guess. Wrong promises cost Meridian about ₹180,000 in the last quarter.

## Who uses it, and in which moment

Kavya, five months in the team. A customer is on the phone and wants to return an opened speaker. She has about 20 seconds before the silence becomes unpleasant.

## Version 1

| It does | It does not (yet) |
|---|---|
| find the rule and show the sentence with its source | talk to customers |
| say "I do not know" and note the question | look up an order (next project) |
| work inside the dashboard, with the same login | promise, approve or pay anything. A person signs, always (Grace) |
| understand English | answer in Hindi, Marathi or Kannada. **63% of the tickets are not in English**, so this is the first thing to test after version 1 |

## Good enough means

| What | Today | Goal | How we measure |
|---|---|---|---|
| Cost of wrong promises | ₹180,000 per quarter | below ₹60,000 | Grace's list |
| Time for a refund ticket | 15 minutes | 9 minutes | ticket system, median |
| Right answer with the right source, new questions | no copilot | at least 75% | 74 golden questions, a half of them never looked at |
| Shows an internal rule to the wrong role | | 0 | tests, before every release |

## Data

Eleven valid documents, each with an owner. The refund limits and warning signs are for support and managers only. The question may go to a model in our own AWS account, the customer may not: names in forms, phone numbers, addresses and card numbers are removed before (Meera). Questions are stored for 90 days without names.

## When it does not know, and when it is broken

It says that it does not know, and Kavya asks a colleague as today. If the model is away, she sees the clause itself. If everything is away, the rest of the dashboard goes on.

## Cost

Less than one paisa per answer, below ₹100 per month for 600 questions a day. Alarm at 0.50 USD per day. Daniel's limit is ₹40,000 per month.

## The first four weeks

Five people, two of them doubters. We sit next to them on the first day. Every Friday three bad answers. On 9 April Sofia decides: go on, change, or stop.

## Open questions

| Question | Who knows it | Until |
|---|---|---|
| Is there a student discount? Two customers have asked | Priya | 8 March |
| Who changes the documents when Sofia is on holiday? | Sofia | before the start |
| What does the team want to hear about their jobs, and from whom? | Sofia and Priya | before the start |
