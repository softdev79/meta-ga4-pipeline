![Linux, networking and shell](images/cover.jpg)

# Module 9: Prepping the Ground

**Linux, networking and shell: what lies under everything else** · 4 weeks · about 45 hours · AWS cost: less than 0.10 USD from your credits

Harish puts a yellow note on your desk. On it stands `shop-1` and an address. "The person who set it up left in 2024. It works. Mostly."

Next month you put Meridian into containers, and then on AWS. Under each container lies Linux, under each cloud lies a network, and between them all stand small scripts. When something breaks at night, it breaks here. After this module you are the person who is not afraid of it.

## After this module you can

- understand an unknown server in ten minutes, without changing anything
- answer questions with a line of `grep`, `sort` and `awk`
- read rights and give exactly the ones that are needed
- turn a program into a service that starts again after a crash
- read addresses, routes, names and NAT, and find a broken place in a fixed order
- close a server without locking yourself out
- write scripts that can run at night without you
- make backups that prove themselves, and alarms that somebody hears

## Your plan

| Week | Read | Do |
|---|---|---|
| 1 | [9.1 The server that nobody knows](lessons/01-the-server-that-nobody-knows.md) · [9.2 Text is everything](lessons/02-text-is-everything.md) · [9.3 Who may what?](lessons/03-who-may-what.md) | [Lab 9.1: The Linux gym](labs/lab-9-1-the-linux-gym.md) |
| 2 | [9.4 A program that stays alive](lessons/04-a-program-that-stays-alive.md) · [9.7 Closing the doors](lessons/07-closing-the-doors.md) | [Lab 9.2: The yellow note](labs/lab-9-2-the-yellow-note.md) |
| 3 | [9.5 Addresses and ways](lessons/05-addresses-and-ways.md) · [9.6 Where does it break?](lessons/06-where-does-it-break.md) | [Lab 9.3: Eight tickets](labs/lab-9-3-eight-tickets.md) |
| 4 | [9.8 Scripts for the night](lessons/08-scripts-for-the-night.md) · [9.9 The clock and the copy](lessons/09-the-clock-and-the-copy.md) · [Quiz](quiz.md) | [Lab 9.4: Twenty past one](labs/lab-9-4-twenty-past-one.md), [Lab 9.5: A real network](labs/lab-9-5-a-real-network.md), [Project: The keys, please](project/README.md) |

## What is in this folder

| | |
|---|---|
| [lessons/](lessons/) | Nine lessons of about ten minutes |
| [labs/](labs/) | Five labs with every command and the result you should see |
| [project/](project/README.md) | The project, the Linux gym, the practice server, the network lab, the tool box and the tests |
| [templates/](templates/) | [Server page](templates/server-page.md), [runbook](templates/runbook.md), [network plan](templates/network-plan.md) |
| [quiz.md](quiz.md) | 20 questions with answers |
| [slides/](slides/) | A slide deck for teachers and for a quick look back |
| [handbook/](handbook/) | Everything as one PDF, to print or to read offline |

## What does it cost?

| Lab | AWS services | Free plan | Cost if you delete it the same day |
|---|---|---|---|
| 9.1 to 9.4 | none | | 0 |
| 9.5 | VPC, 2 × t3.micro, S3, SNS, logs | yes | about 0.03 USD per hour |

You need Linux for the labs. On Windows this is WSL2, on a Mac the practice server in Docker. The [first steps](../00-start-here/01-toolchain.md) show how to set it up.

Next module: [Module 10, Docker and Kubernetes](../10-docker-kubernetes/README.md)
