# Runbook: somebody uses one of our keys

*For the first hour. Read each step aloud. Write down the time at each one.*

**Call first:** ____ (second pair of eyes) · **Then:** ____ (security) · **Phone, not chat.**

1. **Is it real?** CloudTrail → Event history → filter by user or key. One user at two addresses at the same time? → go on.
2. **Message:** "I believe that somebody is using one of our keys. I am working on it. Next message at ____."
3. **Who else uses this key?** ____ will stop working. Tell ____.
4. **Close:**

   ```bash
   cd fde-program/13-security-incident-response/project/ir-drill
   python contain.py user NAME              # read it
   python contain.py user NAME --really     # do it
   ```

   A role instead of a user: close the hole first, then `contain.py role NAME`.
5. **Strange servers?** Not "terminate". `contain.py server ID --region REGION`, for each one.
6. **What did they leave behind?** All regions: `aws_audit.py --all-regions`. In CloudTrail, everything that begins with Create, Put, Attach, since the first call.
7. **What did they take?** Which files, which tables, how many people.
8. **Stop the money:** new budget alarm. Servers in other regions?
9. **Hand over:** five sentences. The report template. When does the six-hour clock end? ____

**Please do not:** delete keys, servers or logs. Restart "to be safe". Say "it is over" today.

Last tried on: ____ by ____, it took ____ minutes.
