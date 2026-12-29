# Lab 11.6: The robot

| | |
|---|---|
| **Time** | 2 hours |
| **Cost** | about 0.12 USD per hour while Meridian is running. GitHub Actions is free for public repositories |
| **AWS services** | IAM (OIDC), and all from lab 11.4 |
| **You need** | Meridian from lab 11.4, a repository of your own on GitHub, lesson 11.7 |
| **You learn** | A release by commit, with an approval, without any key |

> [!NOTE]
> The parts are tested: the rights of the robot, the release script, the exam. The workflow as a whole was not run by us on GitHub.

## Step 1: Who are you?

```bash
curl -s https://api.github.com/repos/YOUR-NAME/YOUR-REPO | grep -E '^  "id"|^    "id"'
```

The first number is the repository, the second one its owner. In `live/terraform.tfvars`:

```hcl
github = { owner = "YOUR-NAME", repository = "YOUR-REPO", owner_id = 456, repository_id = 123 }
```

Plan, apply. Find in the plan the line with `:sub`. Read it aloud. Who is let in, and who is not?

## Step 2: An environment with a guard

On GitHub: **Settings → Environments → New environment**, name `live`.

- **Required reviewers**: you. (For a client: somebody else.)
- **Deployment branches**: only `main`.
- **Environment variables**: `REGISTRY`, `BUCKET`, `DOCUMENT`, `SERVER`, `ROLE`, `REGION`. The values: `terraform -chdir=live output release`.

These are *variables*, not *secrets*. They are addresses. Search the list for a key. There is none.

## Step 3: The workflows

```bash
cd "$(git rev-parse --show-toplevel)"
mkdir -p .github/workflows
P=$(dirname "$(git ls-files '*11-aws-terraform/project/release.sh')")
cp "$P/ci/check.yml" .github/workflows/check.yml
cp "$P/ci/release.yml" .github/workflows/release-to-aws.yml
git add .github && git commit -m "The robot" && git push
```

**Actions** on GitHub. The tests run, then the exam of the copilot, and then: *Waiting for review*. Say yes. Then watch how your commit gets to AWS.

## Step 4: Three attacks

Try to break in. Each one must fail, and you should be able to say **who** says no.

1. Open a pull request with one of the mistakes from lab 11.2. Who stops it?
2. Remove `environment: live` from the workflow in another branch, and start it. What does AWS say?
3. Start the workflow by hand, with the release number `x; echo hello`. Who stops it, and how many walls would there have been behind it?

<details>
<summary>Answers</summary>

1. `check.yml`, with a sentence that says what is wrong. Make this check a condition for merging (**Settings → Rules**).
2. `Not authorized to perform sts:AssumeRoleWithWebIdentity`. The letter now has another `sub`.
3. `release.sh`: "cannot be the number of a release". Behind it: the pattern of the AWS document, and the quotes in the command. Three walls.

</details>

## Step 5: The exam stops a release

In `05-production-rag/project`, make the copilot worse: set `COPILOT_MIN_EVIDENCE` to `0.60` in the step "The exam of the copilot" of the workflow. (With `env:`.) Push. The run becomes red before anybody is asked.

This is what you promised Sofia in Module 5: no version that knows less than the one before.

## Step 6: Back, with a click

**Actions → Release to AWS → Run workflow**, with an old number. Now also Harish can do it, at night, on his phone.

## You are finished when

- [ ] A commit became a release, and somebody had to say yes
- [ ] There is no AWS key in GitHub, on your laptop, or anywhere
- [ ] The three attacks failed, and you know at which wall
- [ ] A worse copilot was stopped

## If something does not work

| What you see | What to do |
|---|---|
| `Not authorized to perform sts:AssumeRoleWithWebIdentity` | The numbers are swapped, or the environment is not called `live` |
| `Credentials could not be loaded` | `id-token: write` is missing, or the variable `ROLE` is empty |
| The release waits for ever | The server is asleep. Start it, then run it again |
| Nothing runs | Workflows must lie in `.github/workflows` of the repository, not in a folder below |

## Clean up

As in lab 11.5. Delete the two workflows if you do not go on. Otherwise you will get a red mail for each push.

Next: [Lab 11.7, Ten minutes with the CTO](lab-11-7-ten-minutes-with-the-cto.md)
