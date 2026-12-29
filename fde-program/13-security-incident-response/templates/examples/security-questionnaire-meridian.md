# Security questionnaire: Meridian order platform (example)

*Model answers. Invented: they describe Meridian a year after the go-live, when the open points are done. Your own system will have more "not yet". Look for the sentences that say "no" or "not yet".*

**Answered by:** FDE team, checked by Meera Nair · **Date:** 6 December 2027

1. **Login and rights.** People log in with name and password and get a token that ends by itself. The server checks the right at each request. The browser only hides buttons. Automatic tests ask with several roles, and must be refused. There is no second factor yet for the dashboard; planned with the company login in March 2028.
2. **Encryption.** From the browser to our edge with TLS 1.2 or newer. Disks, database and buckets are encrypted. One exception: between the CDN and our server the data runs unencrypted. Accepted by Daniel Fernandes until 30 June 2028, then a load balancer with a certificate comes.
3. **Secrets.** In the parameter store of AWS, encrypted, never in the code. Each commit is scanned. Servers and pipelines have no fixed keys, they get short-lived ones. The database password was last changed on 4 November 2027, without an interruption.
4. **Access.** Four people, by name, with a second factor and rights that end after some hours. No SSH from the internet. Each session is recorded. When somebody leaves, HR informs Harish Iyer, and access ends the same day.
5. **Holes in other people's software.** Each night a scanner checks all images and packages. Critical ones that can be reached from outside: repaired within three days. Others: within 30 days. Accepted ones are in a file with a reason and an end date (nine at the moment).
6. **Changes.** Only through pull requests, with automatic tests and a second person. The pipeline builds, and a person releases. Going back takes a few minutes. We practised it.
7. **Backups.** The database: continuously, for seven days, plus a daily copy in a second region. Last restored on 15 October 2027 in 41 minutes.
8. **Noticing.** Alarms on errors, speed, money and new keys. Traces of all AWS calls are kept for 180 days in a separate account. We have no team that watches around the clock. At night, an alarm calls one of two people.
9. **Incidents.** There is a runbook, last practised on 2 December 2027. We tell you by phone within four hours after we have noticed that your data is concerned, also when we do not know everything yet.
10. **Personal data.** Name, address, phone number, orders, chats with support. In the AWS region us-east-1. Chats are deleted after 90 days. Invoices are kept as long as the tax law demands. We store no card data: the payment partner does.
11. **AI.** The copilot answers questions of the support team and names its sources. The agent prepares refunds, a person decides about each one. The models run in our own AWS account through Bedrock. There is a register of all AI uses. Responsible: Sofia Khan.
12. **Others.** AWS (hosting), PaySwift (payments), the parcel service (name, address, phone). The list is complete. We tell you 30 days before we add somebody.
