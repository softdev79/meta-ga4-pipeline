# Service card: label-printer (example)

| Question | Answer | Becomes |
|---|---|---|
| What does it do, in one sentence? | Takes an order number and returns a parcel label as a PDF | |
| Does it remember something? Where? | No. It reads the order from the backend each time | Deployment |
| How many copies, least and most? Who decides? | 2, fixed. At most 35 labels per second on Black Friday, one copy makes 60 | `replicas: 2` |
| How much memory and processor, **measured**? | 70 MB quiet, 110 MB with 40 labels per second | request 100Mi, limit 220Mi, cpu 50m |
| When is it alive? | If `/healthz` answers | `livenessProbe`, every 10 s |
| When can it serve somebody? | If it has loaded the fonts and reached the backend once | `readinessProbe` `/readyz` |
| How long does it need to start? | 2 seconds | `startupProbe`, up to 30 s |
| How long does it need to finish its work? | A label takes 0.1 s | `preStop` 5 s |
| Who may call it? | Only the front door | rule in: traefik → 8500 |
| Whom does it call? | Only the backend | rule out: api:8000, and in the rule `to-api` |
| Can people outside see it? | Yes, `/labels`, with the login of the packers | Ingress |
| Which secrets? | `JWT_SECRET`, to check the login | Secret `meridian` |
| What happens to the others if it is away? | Packers cannot print. Orders go on. Imran has 200 labels to fill in by hand | runbook, situation 2 |
