# Service card: NAME

*Fill this in before you write YAML. The YAML then writes itself.*

| Question | Answer | Becomes |
|---|---|---|
| What does it do, in one sentence? | | |
| Does it remember something? Where? | | Deployment or StatefulSet, volume, `replicas`, `strategy` |
| How many copies, least and most? Who decides? | | `replicas` **or** autoscaler |
| How much memory and processor, **measured**? | | `requests`, `limits` |
| When is it alive? | | `livenessProbe`: only about itself |
| When can it serve somebody? | | `readinessProbe` |
| How long does it need to start? | | `startupProbe` |
| How long does it need to finish its work? | | `preStop`, `terminationGracePeriodSeconds` |
| Who may call it? | | NetworkPolicy, in |
| Whom does it call? | | NetworkPolicy, out |
| Can people outside see it? | | Ingress |
| Which secrets? | | Secret, and who may read it |
| What happens to the others if it is away? | | runbook |
