#!/usr/bin/env bash
# Eight things that go wrong in every company that uses Kubernetes. Break one, find it with kubectl, repair it.
# The cluster must run with everything deployed (../cluster.sh up, load, deploy).
#
#   ./broken.sh break 3      break something       ./broken.sh break 0    something, and you do not know what
#   ./broken.sh check        what do the customers see?
#   ./broken.sh hint 3       where to look         ./broken.sh answer 3   what it was, and the command that repairs it
#   ./broken.sh repair       put everything back
#
# Three commands find almost everything:   kubectl get pods      kubectl describe pod NAME      kubectl logs NAME --previous
set -euo pipefail
cd "$(dirname "$(readlink -f "$0")")/.."
export KUBECONFIG=${MERIDIAN_KUBECONFIG:-$PWD/.kubeconfig}
url=${URL:-http://127.0.0.1:8088}
k() { kubectl -n meridian "$@"; }

stories=(""
  "You released a new dashboard. The old one still works, but the new one never arrives."
  "Somebody \"only cleaned up\" the settings of the copilot. Now support has no copilot."
  "A new release of the backend does not start. The customers notice nothing. Why not?"
  "The copilot starts and dies, starts and dies."
  "The agent is running and its log looks healthy. But the page says \"no available server\"."
  "The website is down. All containers are green."
  "The backend team asked for a really fast server. Since then the release hangs."
  "The security team tightened a rule on Friday evening. The shop worked all weekend. On Monday a server was restarted ...")
hints=(""
  "kubectl get pods     Look at the column STATUS. Then: kubectl describe pod NAME, and read the last lines, \"Events\"."
  "kubectl describe pod NAME     The container was never created, so there is no log. The events tell you which key is missing."
  "kubectl logs NAME     The program itself tells you what it cannot find. And count the copies: which ones still work?"
  "kubectl describe pod NAME     Look for \"Last State\" and \"Reason\". Exit code 137 = 128 + 9 = somebody killed it."
  "kubectl get pods     READY says 0/1: it runs, but it does not get visitors. Which question does Kubernetes ask, and what is the answer? describe tells you."
  "kubectl get endpointslices     A Service finds its containers by a label. How many did it find for the dashboard?"
  "kubectl describe pod NAME     The events say what no server can offer. Compare: kubectl describe node"
  "kubectl logs NAME     \"timeout\" is something else than \"refused\". Who is allowed to talk to the database? kubectl get networkpolicy, and describe the ones of the api.")
answers=(""
  "ImagePullBackOff: the tag \"devv\" does not exist, somebody made a typo.|The old copies keep working, because of maxUnavailable: 0. That is why nobody called you at night.|Go back to the last version that worked:|kubectl -n meridian rollout undo deployment/dashboard"
  "CreateContainerConfigError: the copilot asks for the key JWT_SECERT of the Secret. The key is called JWT_SECRET.|Look at the names of the keys (not at the values): kubectl -n meridian describe secret meridian|kubectl -n meridian rollout undo deployment/copilot"
  "CrashLoopBackOff: the address of the database is \"dbb\" instead of \"db\". \"BackOff\" means: Kubernetes waits longer and longer before it tries again.|The two old copies still serve all customers, because the new one never became ready.|kubectl -n meridian rollout undo deployment/api"
  "OOMKilled: the program needs about 40 MB, but it may use only 24. The kernel kills it, exit code 137.|Before you raise a limit, look at what it really needs: kubectl -n meridian top pods|kubectl -n meridian set resources deployment/copilot --limits=memory=200Mi --requests=memory=64Mi"
  "The readiness probe asks for /health, but the agent answers at /agent/health. So the answer is 404, and 404 means \"not ready\".|The Ingress has nobody to send you to and answers 503.|kubectl -n meridian rollout undo deployment/agent"
  "The Service looks for the label app=dashbord. No container has it, so the list of addresses is empty.|This is the most annoying fault, because everything is green. No addresses in endpointslices = look at the labels.|kubectl -n meridian patch service dashboard -p '{\"spec\":{\"selector\":{\"app\":\"dashboard\"}}}'"
  "Pending: the copy asks for 64 processors (cpu: 64 instead of 64m). No server has that many, so it waits forever.|requests = what I need for sure, Kubernetes keeps it free for you. limits = what I may use at most.|kubectl -n meridian rollout undo deployment/api"
  "The rule \"from-api\" allows port 5433. PostgreSQL listens on 5432. Connections that were open already kept working, so nobody noticed until the restart.|After every change of a network rule: restart one copy and see if it comes back.|kubectl -n meridian patch networkpolicy from-api --type json -p '[{\"op\":\"replace\",\"path\":\"/spec/egress/0/ports/0/port\",\"value\":5432}]' && kubectl -n meridian delete pod -l app=api")

patch() { k patch "$1" --type json -p "$2" >/dev/null; }
at=/spec/template/spec/containers/0

break_it() {
  local n=$1
  [[ $n == 0 ]] && n=$((RANDOM % 8 + 1)) || [[ $n =~ ^[1-8]$ ]] || { echo "Choose a number from 1 to 8, or 0 for a surprise." >&2; exit 1; }
  case $n in
    1) k set image deployment/dashboard nginx=meridian/dashboard:devv >/dev/null ;;
    2) patch deployment/copilot "[{\"op\":\"replace\",\"path\":\"$at/env/0/valueFrom/secretKeyRef/key\",\"value\":\"JWT_SECERT\"}]" ;;
    3) # shellcheck disable=SC2016  # the $( ) is for Kubernetes here, not for bash
       k set env deployment/api 'MERIDIAN_DATABASE_URL=postgresql+psycopg://meridian:$(POSTGRES_PASSWORD)@dbb/meridian' >/dev/null ;;
    4) k set resources deployment/copilot --limits=memory=24Mi --requests=memory=24Mi >/dev/null ;;
    5) patch deployment/agent "[{\"op\":\"replace\",\"path\":\"$at/readinessProbe/httpGet/path\",\"value\":\"/health\"}]" ;;
    6) k patch service dashboard -p '{"spec":{"selector":{"app":"dashbord"}}}' >/dev/null ;;
    7) k set resources deployment/api --requests=cpu=64,memory=160Mi >/dev/null ;;
    8) patch networkpolicy/from-api '[{"op":"replace","path":"/spec/egress/0/ports/0/port","value":5433}]'; sleep 3; k delete pod -l app=api --wait=false >/dev/null ;;
  esac
  if [[ $1 == 0 ]]; then echo "Something is broken. Good luck."; else echo "$n. ${stories[$n]}"; fi
}

see() {   # see NAME PATH EXPECTED-CODE
  local code
  code=$(curl -s -o /dev/null -m 5 -w '%{http_code}' "$url$2" || true)
  if [[ $code == "$3" ]]; then printf 'PASS  %-42s\n' "$1"; else printf 'FAIL  %-42s the answer was %s instead of %s\n' "$1" "$code" "$3"; problems=$((problems + 1)); fi
}

check() {
  problems=0
  see "The website opens" / 200
  see "The backend answers" /api/auth/me 401                 # 401: "who are you?" That is the right answer for a visitor without a ticket.
  see "The copilot answers" /copilot/health 200
  see "The agent answers" /agent/health 200
  local name want have new
  while read -r name want have new; do
    if [[ $want == "$have" && $want == "$new" ]]; then printf 'PASS  %-42s\n' "All copies of $name are up to date"; else
      printf 'FAIL  %-42s wanted %s, ready %s, new version %s\n' "$name" "$want" "${have/<none>/0}" "${new/<none>/0}"; problems=$((problems + 1)); fi
  done < <(k get deployments -o custom-columns='N:.metadata.name,W:.spec.replicas,A:.status.availableReplicas,U:.status.updatedReplicas' --no-headers)
  echo "$problems problems"
  [[ $problems -eq 0 ]]
}

repair() {
  kubectl apply -k "k8s/overlays/${OVERLAY:-local}" >/dev/null 2>&1 || { k delete job prepare --ignore-not-found >/dev/null; kubectl apply -k "k8s/overlays/${OVERLAY:-local}" >/dev/null; }
  for d in api dashboard copilot agent partners gateway; do k rollout status "deployment/$d" --timeout=120s >/dev/null; done
  echo "Everything is as it was."
}

case ${1:-} in
  break) break_it "${2:?Which number?}" ;;
  check) check ;;
  hint) echo "${hints[${2:?Which number?}]}" ;;
  answer) tr '|' '\n' <<<"${answers[${2:?Which number?}]}" | sed '2,$s/^/  /' ;;
  repair) repair ;;
  *) sed -n '2,11s/^# \{0,1\}//p' "$0"; exit 1 ;;
esac
