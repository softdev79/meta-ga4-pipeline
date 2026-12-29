# Your AWS account

*About one hour, once. You need: an e-mail address, a phone, a payment card (or UPI in India).*

You rent computers by the hour from Amazon. That is the whole idea of the cloud. This page makes an account that is safe, and that tells you *before* it gets expensive.

![Four locks](images/account.png)

## First: when do you open it?

**Not today.** Read this, because it saves you money.

A new account has two plans ([AWS explains them here](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html)):

| | Free plan | Paid plan |
|---|---|---|
| Credits at the start | 100 USD, and up to 100 more for five small tasks | the same |
| How long? | **6 months**, or until the credits are used up. Then it closes, unless you change to the Paid plan | without an end. Credits are used first |
| Can you get a bill? | no | yes |

But this program takes 17 months. So choose:

**A. Nothing out of your own pocket (we recommend this).** Do Modules 1 to 10 on your computer. *All* of it works there. You leave out one lab per module, the last one: 1.4, 2.4, 3.4, 4.4, 5.5, 6.5, 7.5, 8.5, 9.5, 10.6. Open the account when you begin Module 11, do those ten labs in the first two weeks, and then Modules 11 to 14. That takes about five months and fits into the Free plan.

**B. AWS from the beginning.** Open the account in week 5, for lab 1.4. After six months you change to the Paid plan. What is left of the credits stays valid for some time ([look at the date in your console](https://console.aws.amazon.com/billing/home#/credits)), after that you pay yourself. All labs together cost about 3 to 5 USD, [if you clean up](05-free-tier-ledger.md).

**C. You already have an old account.** Then there are no new credits. It costs the same 3 to 5 USD.

> [!NOTE]
> We checked prices and rules in December 2026. AWS changes them. If this page and AWS disagree, AWS is right.

## Step 1: Sign up

Go to [aws.amazon.com/free](https://aws.amazon.com/free) and choose *Create a free account*. You need an e-mail address, a phone and a payment method. AWS also asks for it on the Free plan, to check who you are. In India it charges 2 rupees and gives them back, and [UPI AutoPay works, too](https://aws.amazon.com/about-aws/whats-new/2025/11/india-upi-sign-up-automate-monthly-payments). Choose the **Free plan**.

## Step 2: Lock the root user

What you have now is the **root user**. It may do everything, even close the account. It gets a strong lock, and then it goes into the drawer.

1. At the top right click your name → **Security credentials**
2. **Multi-factor authentication → Assign MFA device →** an app on your phone (Google Authenticator, Aegis, …) or a passkey
3. Under **Access keys** there must be *nothing*. Never make a key for root

Still as root, one more thing: your name → **Account →** *IAM user and role access to Billing information* **→ Edit → Activate**. Otherwise your daily user cannot see what it costs.

## Step 3: A user for every day

1. Search for **IAM** in the bar at the top → **Users → Create user**
2. Name: `yourname-admin`. Tick *Provide user access to the AWS Management Console*, choose *I want to create an IAM user*
3. Permissions: *Add user to group* → new group `admins` with the policy `AdministratorAccess`
4. Create it. Write down the sign-in address (`https://123456789012.signin.aws.amazon.com/console`)
5. Sign out. Sign in with the new user. Give this one an MFA device, too

From today, you use only this user.

> [!WARNING]
> Many guides tell you to switch on **IAM Identity Center** or **AWS Organizations**. In a company that is right. On the Free plan do **not** do it: according to the [Free Tier terms](https://aws.amazon.com/free/terms), an account that joins Organizations is moved to the Paid plan and loses its free credits.

## Step 4: The alarm

Search for **Billing and Cost Management → Budgets → Create budget**:

1. *Customize*, then *Cost budget*, monthly, 5 USD
2. Look for the settings of the scope or advanced options, and **take the tick away from credits**. Otherwise the budget sees only zeros while your credits quietly disappear
3. Alerts at 50% and 100% to your e-mail

An alarm does not stop anything. It only wakes you. What stops costs is *you*, at the end of a lab.

(Setting a budget is also one of the five tasks that bring 20 USD of credits. The others are shown in the widget *Explore AWS* on the first page of the console. The labs do most of them anyway.)

## Step 5: The first terminal in the cloud

Choose the region **N. Virginia (us-east-1)** at the top right. Then click on `>_` in the bar at the top. That is **CloudShell**: a small Linux, already signed in as you.

```bash
git clone --depth 1 https://github.com/YOUR-NAME/YOUR-REPO.git code
cd code/fde-program/tools/aws
python3 -m pip install --user --quiet boto3
python3 doctor.py
```

```text
Region: us-east-1
[ok  ] Signed in to account ending 9012 as user/yourname-admin
[ok  ] Free plan, active, 100.00 USD of credits left, ends 14 Jun 2027
[ok  ] 1 budget(s) watching your spending
[ok  ] Default network found
```

`YOUR-NAME/YOUR-REPO` is [your own copy](01-toolchain.md#your-own-copy). Everything `ok`? Then you are ready. The doctor only reads, it changes nothing.

### Why N. Virginia and not Mumbai?

Because every service is there first, and many things cost less. For learning, the longer way does not matter. For Meridian it does: in Module 11 you calculate what Mumbai costs, and what speaks for it. If you want to take Mumbai: `export AWS_REGION=ap-south-1` before each lab.

## Step 6: From your own computer (from Module 11)

No access keys! They are long, they never expire, and they end up on GitHub. In Module 13 you see what happens then. Use this instead:

```bash
aws --version          # 2.32 or newer
aws login              # opens the browser, you sign in as always
aws sts get-caller-identity
```

No browser on this computer? `aws login --remote`. The rights last for some hours, then you sign in again. If a Python tool does not find them: `pip install "boto3[crt]"`.

## After every lab: two commands

```bash
./stack.sh down NAME-OF-THE-STACK
python3 leftovers.py
```

`leftovers.py` shows what still costs something, how much, and how to remove it. Make it a habit, like switching off the light.

## If something does not work

| What you see | What to do |
|---|---|
| The account is not active after 24 hours | Look into your mail. In India, [this page](https://repost.aws/knowledge-center/aws-india-complete-registration) helps |
| `AccessDenied` | Are you signed in with the admin user? Is it in the group `admins`? |
| "You need permissions" in Billing | The last part of step 2, as root |
| `InvalidParameterCombination … not eligible for Free Tier` | The Free plan allows only a few server types. The labs use exactly these: t3.micro, t3.small, m7i-flex.large. Did you change one? |
| Something in a lab is not possible on the Free plan | It says so in the lab. Nothing later depends on it |
| CloudShell is full | It has 1 GB. `rm -rf ~/code` and clone again |
| The phone with the MFA app is gone | For your user: sign in as root and remove the device. For root: the sign-in page has a way with mail and phone. That is why both belong up to date |

Next: [The first module](../01-fde-launchpad/README.md) · for small computers: [the workbench](04-workbench.md)
