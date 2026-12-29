# Your client: Meridian Retail

*Reading: 6 minutes. The company is invented. The problems are not.*

![Meridian](images/meridian.png)

**Meridian Retail** sells things for the kitchen and the home, clothes, toys and electronics. The head office is in Pune. There are 42 stores, an online shop, three warehouses and about 1,100 people.

- **Bengaluru** (BLR) sends nearly half of all parcels
- **Bhiwandi** (BHI), near Mumbai, is the most hectic one
- **Gurugram** (GGN) supplies the north

On a normal day there are 20,000 orders, 12,000 of them online. More than half are paid in cash at the door. On the day of a big sale, fifty times as many people look at the shop.

## The trouble

The orders live in a database from 2014, on a server in a locked room in Pune, called `MRDSQL01`. The admin who built it left in 2024, and since then nobody has dared to touch it. The packers work with a list that somebody exports in the morning. At noon it is already wrong.

Once somebody tried to repair it. In 2019 they put a cache in front, and it went on showing old data, because nobody knew how to empty it. Since then, the word "cache" makes the room go quiet.

## The people

| | Who | What they want | What you should know |
|---|---|---|---|
| **Priya Raman** | Vice President Operations, your sponsor | "Late orders have to stop" | Thinks in numbers. Has promised the board something |
| **Daniel Fernandes** | CTO | No surprises, and an answer to "what does it cost?" | Gives you ten minutes. Always |
| **Harish Iyer** | Head of Infrastructure, has the key to the locked room | That nobody calls him at night | Does not trust consultants. Has his reasons |
| **Arjun Mehta** | Warehouse operations manager | A screen that he can trust | Knows how it *really* works |
| **Sofia Khan** | Leads customer support | Her team should not have to search in five places | Asks the best questions |
| **Meera Nair** | Information security | To be able to sign without lying | Has a green pen, and uses it rarely |
| **Grace Thomas** | Finance controller | That every rupee is where it belongs | Finds the one wrong number |

And the people who will use it: **Imran**, who packs in Bhiwandi and cannot tell red from green. **Asif**, who scans faster than the system. **Kavya** in Sofia's team, whom everybody asks.

## The story in 13 steps

| | What happens | You learn |
|---|---|---|
| **1** | Priya wants a dashboard. Harish does not want to let anybody in | Discovery, SQL, a key that opens one door |
| **2** | The data has to come out every night, also when the power fails | Python pipelines |
| **3** | Meridian gets its own platform for orders and payments | Backend, queues, real-time |
| **4** | Arjun gets his screen | React, TypeScript |
| **5** | "Now everybody has a chatbot. We, too!" | RAG that can say "I do not know" |
| **6** | It should not only answer, it should also act. With money | Agents, a person says yes |
| **7** | Black Friday is coming: fifty times the traffic | System design, load tests |
| **8** | The AI bill is 1,840 dollars, and a model is being switched off | A gateway, new models without fear |
| **9** | A server, a name, and nobody who knows it | Linux, networks, shell |
| **10** | "It works on my machine" | Docker, Kubernetes |
| **11** | It moves to the cloud, and has to be repeatable | Terraform, a release robot |
| **12** | What happens if a data centre burns? | Reliability, backups that were tried |
| **13** | 06:25 on a Friday. Somebody has a key | Security, incident response |

And then, in Module 14, the phone rings. It is somebody else.

## Why always the same client?

Because a real job is like this. The mistake that you make in Module 2 comes back in Module 7. The decision that you did not write down in Module 3 is asked about in Module 11. In fourteen separate exercises you would never feel that.

Names, numbers and events are invented. If a company with this name exists somewhere, it has nothing to do with this.

Next: [Your plan for 17 months](08-study-plan.md)
