#!/usr/bin/env bash
# alert.sh UNIT     systemd starts this when a job failed. Sends the last log lines to the SNS topic in ALERT_TOPIC, if there is one.
source "$(dirname "$(readlink -f "$0")")/lib.sh"
unit=${1:?Which unit failed?}
text="$unit failed on $(hostname).

$(journalctl -u "$unit" -n 15 --no-pager -o cat 2>/dev/null || echo 'no log lines')

Look at it:  systemctl status $unit"
printf '%s\n' "$text" | logger -t meridian-alert -p user.err
if [[ -n ${ALERT_TOPIC:-} ]]; then
  need aws
  retry 4 aws sns publish --topic-arn "$ALERT_TOPIC" --subject "$unit failed on $(hostname -s)" --message "$text" --query MessageId --output text
fi
