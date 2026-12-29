# What we promise: the shop of Meridian

*Agreed with: Priya Raman, Daniel Fernandes and Sofia Khan on 11 October 2027. We look at it again in January.*

| | Orders | Copilot | Dashboard for managers |
|---|---|---|---|
| **What does the person want to do?** | place an order, look at an order | answer a customer on the phone | see the numbers of the day |
| **What is a good answer?** | 2xx within 1 second | an answer with a source within 8 seconds | the page within 3 seconds |
| **Where do we measure?** | at CloudFront | at CloudFront | not at all, somebody will tell us |
| **Goal in 30 days** | 99.9% | 99% | working days, 9 to 19 |
| **That may go wrong** | 43 minutes, or 103,680 requests | 7 hours | one day a month |
| **Back after a catastrophe (RTO)** | 30 minutes | 4 hours | 2 days |
| **Data that may be lost (RPO)** | 0 if the server dies, 5 minutes after a mistake, 24 hours if the region dies | nothing to lose, documents are read in again | nothing to lose |
| **What do people do in the meantime?** | Bhiwandi and Bengaluru pack what is printed. New orders by phone on paper, 40 per hour | the manual, and Sofia | wait |
| **What does an hour of standstill cost?** | on a normal day 500 orders arrive later or never. In the busiest hour about 12,000 USD | calls take two minutes longer | nothing |
| **Who said yes?** | Priya, Daniel | Sofia | Priya |

## The budget of errors

- Budget left at the end of September: 71%
- If less than a quarter is left, we bring out only repairs
- If it is empty, we stop new features until the budget is at 25% again
- Only Daniel may decide about an exception, in writing

## Parts that we have to wait for

| Part | What does it promise itself? | What do we do when it is away? |
|---|---|---|
| CloudFront | 99.9% | nothing. This is why we do not promise more than 99.9% |
| Database (one copy) | 99.5% | wait, or restore. **Weaker than our promise!** From 1 November two copies: 99.95% |
| PaySwift | 99.5% | we do not wait. Only cash on delivery, 58% of customers notice nothing |
| Shipping partner | none | orders go into the queue |

*Note for Daniel: without the second copy of the database, 99.9% is only a wish. It costs 134 dollars a month.*

---

*An example for learning. All numbers are invented or come from our own drills. Read the promises of the providers in their current contracts.*
