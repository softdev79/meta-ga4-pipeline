# Your computer

*About one hour, and mostly waiting. You need: a computer with 8 GB of memory (16 is better), 20 GB of free disk, the internet.*

You do not have to install everything today. **For the first weeks, Python and Git are enough.** This table says when you need what:

| Tool | What it is for | From Module |
|---|---|---|
| Python 3.11 or newer | nearly everything | 1 |
| Git and a GitHub account | keep your work, and show it | 1 |
| VS Code (or another editor) | write code | 1 |
| Docker | run a database or a whole system in boxes | 1 (lab 1.3), then 10 |
| Node.js 22 or newer | the dashboard | 4 |
| jq, openssl | small helpers of the terminal | 9 |
| kubectl | talk to Kubernetes | 10 |
| Terraform 1.15, AWS CLI 2.32 (or newer) | build in AWS from your own computer | 11 |

The AWS labs of Modules 1 to 8 run in **CloudShell**, a terminal in your browser. For them you install nothing.

## Windows

The labs speak Linux. Windows can do that, too: with **WSL2** you get a real Ubuntu in a window.

1. Click on Start, type `PowerShell`, right click, *Run as administrator*. Then:

   ```powershell
   wsl --install -d Ubuntu-24.04
   ```

2. Restart the computer. Ubuntu asks for a user name and a password. You see nothing while you type the password. That is normal.
3. From now on, open **Ubuntu** from the Start menu, and type all commands of this program there. Not in PowerShell.
4. Now follow *Ubuntu* below.

> [!TIP]
> Keep your work inside Ubuntu (`~/code`), not under `/mnt/c/…`. There it is many times slower. In the Windows Explorer you find it under `\\wsl$`.

The computer says that virtualization is switched off? Look on the page of its maker for "enable virtualization in BIOS". It is allowed to take a detour: until then, use the [workbench](04-workbench.md).

## Ubuntu, and Ubuntu in Windows

Get your own copy of this repository first (see below), then:

```bash
cd fde-program/tools/setup
less ubuntu.sh        # read before you run. Leave with q
./ubuntu.sh base      # Python, Git, jq, Docker, Node. Enough until Module 9
./ubuntu.sh           # everything
```

Close the terminal and open it again. Another Linux? Install the same tools with its own package manager.

## Mac

Install [Homebrew](https://brew.sh), then:

```bash
brew install python@3.13 git node@22 jq openssl@3 kubectl awscli shellcheck
brew install hashicorp/tap/terraform
```

For Docker, install [Docker Desktop](https://docs.docker.com/desktop/setup/install/mac-install/) (free for learning) or [OrbStack](https://orbstack.dev). Two differences to know:

- In Module 9 the Mac is not Linux. You work in the practice server, a box with a real Linux. Lab 9.1 shows it
- A Mac with an M processor starts SQL Server (lab 1.3) only through a translation, and slowly. The lab says what to do

## Is it enough?

```bash
cd fde-program/tools/setup && ./check.sh
```

```text
ok    Python      3.12.3
ok    Git         2.43.0
ok    Docker      29.1.3
...
FIX   Terraform   not found, needed from Module 11
...
1 to repair. On the first day you need only Python and Git.
```

## Your own copy

You will change files, and some labs load the code from GitHub. So you need your own copy.

1. Make an account at [github.com](https://github.com) (free). Choose a name that you can put into your CV
2. Open the page of this repository, click **Fork → Create fork**
3. On your computer:

   ```bash
   mkdir -p ~/code && cd ~/code
   git clone https://github.com/YOUR-NAME/YOUR-REPO.git
   cd YOUR-REPO/fde-program
   ```

There is no folder `fde-program`? Then it is on another branch. `git branch -r` shows all of them, and `git switch NAME` brings you there. In the AWS labs, add `-b NAME` to `git clone`.

In every lab, `YOUR-NAME/YOUR-REPO` means this copy. It has to be **public** for labs 3.4, 9.5 and 10.6, because there a server in AWS loads it. That is no problem as long as you follow the one rule: **no password and no key ever goes into Git.**

## The editor

[VS Code](https://code.visualstudio.com) is free. On Windows, add the extension **WSL**, then type `code .` in Ubuntu. Three more extensions are enough: *Python*, *Docker*, *HashiCorp Terraform*.

## If something does not work

| What you see | What to do |
|---|---|
| `python: command not found` | On Ubuntu and Mac it is called `python3`. Inside a virtual environment, `python` works, too |
| `externally-managed-environment` when you use pip | You are not in a virtual environment. `python3 -m venv .venv && source .venv/bin/activate`, then again |
| `permission denied … docker.sock` | Close the terminal and open it again. If it still says so: `sudo usermod -aG docker $USER`, and restart |
| `Cannot connect to the Docker daemon` | Docker is not running. Start Docker Desktop, or `sudo service docker start` |
| `port is already allocated` | Another program uses it. `docker ps` shows whether it is one of yours |
| The company does not let you install anything | [The workbench](04-workbench.md): a Linux computer in your AWS account |

Next: [The primer](02-primer.md) if you have never programmed, otherwise [your AWS account](03-aws-account.md)
