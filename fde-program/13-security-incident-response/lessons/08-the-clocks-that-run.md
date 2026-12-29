# Lesson 13.8: The clocks that run

*Reading: 9 minutes. You need: lesson 13.7.*

> [!IMPORTANT]
> This lesson shows an engineer what to expect. It is **not legal advice**. Rules change, and there are details for banks, hospitals and telecoms. At the client, a lawyer and somebody like Meera decide. Your job is to know that a clock is running, and to deliver the facts.

At 06:25 the phone rang. At 07:10 you know: a file with the names, phone numbers and e-mail addresses of customers was copied. Now it is no longer only a technical problem. In India two clocks have started.

![Two clocks](../images/clocks.png)

## The first clock: six hours

CERT-In is the Indian authority for security incidents. Since 2022 companies have to report certain incidents, for example data breaches and break-ins into servers, **within six hours of noticing them** ([announcement of the government](https://pib.gov.in/PressReleasePage.aspx?PRID=1820904)).

Not six hours after you understood everything. Six hours after you *noticed*. Our phone rang at 06:25, so the report has to be there at 12:25. You will not know everything by then. That is expected. You report what you know, and add the rest.

The same directions ask for the logs of your systems to be kept for **180 days, within India**. Think back to lesson 13.6: the 90 days of the console are not enough. And a client in India who works in us-east-1 has a question for the lawyer.

## The second clock: without delay, and 72 hours

India's law for personal data is called the DPDP Act. Its rules were published in November 2025, and most of the duties begin 18 months later, about **13 May 2027** ([overview of the government](https://pib.gov.in/PressReleasePage.aspx?PRID=2190655)). Our story plays in December 2027, so they are valid.

When personal data gets into the wrong hands, the company has to tell

- the **Data Protection Board**: at once, a first message; within **72 hours** the details
- **each person concerned**: without delay, in simple words

There is no "only small ones". In Europe the GDPR has a similar rule, also with 72 hours. If Meridian has a customer in Paris, that clock may run, too.

## What you deliver

You do not write the report. You deliver what stands in it. Five things, each with "certain" or "we think":

1. What happened, and when? Beginning, noticed, closed.
2. Which data, and of how many people?
3. What could happen to them?
4. What have we done, what are we doing?
5. Whom can they ask?

There is a [template](../templates/incident-report.md) and a [filled-in example](../templates/examples/incident-report-example.md) of a different incident. (The one in the lab you write yourself.)

## The letter to the customers

This is the hardest text of the whole program. Compare:

> *We take the security of your data very seriously. An unauthorised party may potentially have accessed certain information.*

> *On 16 December strangers copied a list of customers from 2023. Your name, your phone number and your e-mail address are in it. No passwords and no payment data. Somebody could now call you and pretend to be Meridian. We never ask for a password or an OTP on the phone. If you are not sure, call us: …*

The second one is honest, and it *helps*. It says what was taken, what was not, what may happen, and what to do. Sofia's team must have it before the customers do, because the phones will ring.

## The best protection: not having it

Why was there a list of customers from 2023 at all? Nobody needed it. An old script had made it "in case somebody asks".

The DPDP law contains an old and simple idea: take only what you need, for a purpose that you name, and delete it when the purpose is over. What you do not have cannot be stolen. So ask for each table and each bucket with personal data:

- What do we need it for? (No answer: delete it.)
- Until when? (Then let a program do it: S3 lifecycle rules, a nightly job.)
- Who has to see the full number? (`98******21` is enough for most screens.)
- Where are the copies? Backups, exports, logs, the inbox of a colleague, the search index of the copilot.

The last question is the interesting one for us. If a customer says "delete my data", they mean the copilot, too.

You find the questions as a [one-page sheet](../templates/personal-data.md).

## Try it

Take the tables of Module 3. Which columns are personal data? For each one: what for, until when, and which of our programs has a copy?

## What goes wrong

- **Waiting until everything is clear.** Then the six hours are over.
- **"May potentially".** People feel it when somebody hides behind words.
- **The report from the engineer's private mail.** Meera sends it. You deliver the facts.

## Remember

- The clock starts when you notice, not when you understand.
- A good letter says what was taken, what was not, and what to do.
- Data that you do not have cannot be stolen.

## Check yourself

**1. At 12:00 you know the time and the key, but not the number of customers. Do you wait with the report to CERT-In?**

<details>
<summary>Answer</summary>

No. Give Meera what you know, and "the number is still being counted". The details follow.

</details>

**2. The stolen file contains only e-mail addresses. Is that personal data?**

<details>
<summary>Answer</summary>

Yes, an address belongs to a person. How bad it is, and what follows from it, is for Meera and the lawyer. But do not decide alone that it does not count.

</details>

**3. A customer asks for their data to be deleted. The orders have to be kept for the tax office. And now?**

<details>
<summary>Answer</summary>

A legal duty to keep something is a purpose. Keep the invoice, delete the rest: marketing, chats with the copilot, saved addresses. And tell the customer exactly that.

</details>

Next: [Lesson 13.9, The signature](09-the-signature.md)
