# What does it cost? Meridian Retail, 5 October 2027

*Training example. For Daniel Fernandes, CTO.*

## The number

**About 900 dollars per month (81,000 rupees), that is 13 paise per order.** The Black Friday week costs about 1,000 dollars alone, so November is about 1,700.

*Prices of December 2026, region us-east-1. Without tax. In Mumbai about 136 dollars per month more.*

## Where it goes

| Item | Per month | Share |
|---|---|---|
| Database, two copies | 245 USD | 27% |
| Servers | 210 USD | 23% |
| CloudFront, the houses close to the customers | 114 USD | 13% |
| Everything else (support plan, Kubernetes, ways out, cache …) | 337 USD | 37% |

## Decisions

| Decision | Costs per month | You get | Otherwise | I recommend |
|---|---|---|---|---|
| Second copy of the database | 134 USD | It takes over by itself in one to two minutes | Hours of standstill at the worst moment. One minute costs about 207 USD | **Yes** |
| One way out instead of two | saves 33 USD | | If one zone fails, the servers in the other get no updates for some hours | **Yes, save it** |
| Mumbai instead of Virginia | 136 USD | Data in India, shorter ways | Longer ways, and a question from the lawyers | **Ask Meera Nair first.** If the law wants it, there is nothing to calculate |

## Not in this number

People: about 20 hours per month (30,000 rupees) · tax · payment provider · the text messages of SwiftShip

## What we guessed

| Guess | Our value | Who knows it better? | Until when |
|---|---|---|---|
| What stays of an order | 20% | Grace Thomas | 9 October |
| Hours of work per month | 20 | Harish Iyer | 9 October |
| Average order | 6,700 INR, from old test data | Grace Thomas. She says it is much lower | 9 October |

## If it grows

Twice as many orders: about the same, the servers have room · Ten times as many: we calculate again, the database first · This becomes too small when we have more than 2,000 requests per second for several hours
