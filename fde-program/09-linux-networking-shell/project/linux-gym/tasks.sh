# shellcheck shell=bash disable=SC2012,SC2015,SC2016,SC2034
# The 24 tasks. All paths start in the practice folder. A check returns 0 when the task is solved, otherwise it says what is wrong.
answer() { if [[ -s answers/$1 ]]; then tr -s ' \t\n' ' ' <"answers/$1" | sed 's/^ //; s/ $//'; else echo "(there is no file answers/$1 yet)"; fi; }
same()   { [[ $(answer "$1") == "$2" ]] || { echo "answers/$1 says \"$(answer "$1" | cut -c1-60)\". That is not right."; return 1; }; }
mode()   { stat -c %a "$1"; }

LEVEL[1]="Level 1: find your way"
TITLE[1]="How many files?"
TEXT[1]='How many files (not folders) are there below server/ ?  Write only the number to answers/1'
HINT[1]='find FOLDER -type f lists files. wc -l counts lines. command > file writes the output to a file.'
SOLUTION[1]='find server -type f | wc -l > answers/1'
check_1() { same 1 "$(find server -type f | wc -l)"; }

TITLE[2]="What fills the disk?"
TEXT[2]='The disk is nearly full. Which file below server/ is the biggest? Write its path to answers/2'
HINT[2]='find can print the size: find server -type f -printf "%s %p\n". Then sort -n puts the biggest last. Careful: the name has spaces.'
SOLUTION[2]='find server -type f -printf "%s %p\n" | sort -n | tail -n 1 | cut -d" " -f2- > answers/2'
check_2() { same 2 "server/srv/photos/2025/old camera backup.raw"; }

TITLE[3]="The newest lines"
TEXT[3]='Write the last 20 lines of server/var/log/access.log to answers/3'
HINT[3]='head shows the beginning of a file, tail the end. tail -f keeps watching: very useful on a real server.'
SOLUTION[3]='tail -n 20 server/var/log/access.log > answers/3'
check_3() { cmp -s <(tail -n 20 server/var/log/access.log) answers/3 || { echo "answers/3 does not hold exactly the last 20 lines."; return 1; }; }

TITLE[4]="Copy before you change"
TEXT[4]='Tomorrow you will change settings. Copy the whole folder server/etc to backup/etc. Rights and times of the files must stay the same.'
HINT[4]='cp -r copies folders, but gives new times. Look for the option "archive" in: man cp'
SOLUTION[4]='cp -a server/etc backup/'
check_4() { [[ -f backup/etc/shop/app.conf && $(stat -c %Y backup/etc/shop/app.conf.bak) == "$(stat -c %Y server/etc/shop/app.conf.bak)" ]] || { echo "backup/etc is missing, or the files have new times."; return 1; }; }

TITLE[5]="A link to the newest file"
TEXT[5]='Reports always read server/srv/exports/latest. Make this a symbolic link to the newest export in the same folder.'
HINT[5]='ls -t sorts by time. ln -s TARGET NAME makes the link. The target is relative to the folder of the link, not to you.'
SOLUTION[5]='cd server/srv/exports && ln -s "$(ls -t orders-*.csv | head -n 1)" latest'
check_5() { [[ -L server/srv/exports/latest && $(basename "$(readlink -f server/srv/exports/latest)") == orders-2026-11-14.csv && -e server/srv/exports/latest ]] || { echo "server/srv/exports/latest is not a working link to the newest export."; return 1; }; }

LEVEL[6]="Level 2: read and change text"
TITLE[6]="Count the errors"
TEXT[6]='How many requests in server/var/log/access.log have the status 503? Write the number to answers/6'
HINT[6]='The status is the ninth word of a line. awk can compare it: awk "\$9 == 503". Searching for 503 anywhere also finds file sizes and order numbers.'
SOLUTION[6]='awk "\$9 == 503" server/var/log/access.log | wc -l > answers/6'
check_6() { same 6 "$(awk '$9 == 503' server/var/log/access.log | wc -l)"; }

TITLE[7]="The busiest visitors"
TEXT[7]='Which five addresses sent the most requests (server/var/log/access.log)? Write the count and the address to answers/7, the busiest first.'
HINT[7]='The most useful chain of all: awk "{print \$1}" FILE | sort | uniq -c | sort -rn | head -n 5'
SOLUTION[7]='awk "{print \$1}" server/var/log/access.log | sort | uniq -c | sort -rn | head -n 5 > answers/7'
check_7() { local a; a=$(answer 7); [[ $a == "340 203.0.113.77 243 10.20.8.153 "* && $(wc -l <answers/7) -eq 5 ]] || { echo "Not yet. The first line should start with 340."; return 1; }; }

TITLE[8]="The database has a new name"
TEXT[8]='In all files below server/etc that end with .conf, change old-db.meridian.internal to db.meridian.internal. Do not touch the .bak file.'
HINT[8]='sed -i changes files. find FOLDER -name "*.conf" -exec COMMAND {} + runs a command for all of them.'
SOLUTION[8]='find server/etc -name "*.conf" -exec sed -i "s/old-db\.meridian\.internal/db.meridian.internal/g" {} +'
check_8() {
  if grep -rq --include='*.conf' old-db server/etc; then echo "Still old: $(grep -rl --include='*.conf' old-db server/etc | paste -sd' ')"; return 1; fi
  [[ $(cat server/etc/shop/reports.conf) == *"REPLICA=db.meridian.internal:5433"* ]] || { echo "Look at REPLICA in reports.conf."; return 1; }
  grep -q old-db server/etc/shop/app.conf.bak || { echo "You changed the .bak file as well."; return 1; }
}

TITLE[9]="Sum a column"
TEXT[9]='What is the sum of amount_rupees of all orders of the warehouse BLR in server/srv/orders.csv? Write the number to answers/9'
HINT[9]='awk -F, splits at commas. awk -F, "\$2 == \"BLR\" { sum += \$3 } END { print sum }" FILE'
SOLUTION[9]='awk -F, '"'"'$2 == "BLR" { sum += $3 } END { print sum }'"'"' server/srv/orders.csv > answers/9'
check_9() { same 9 "$(awk -F, '$2 == "BLR" { s += $3 } END { print s }' server/srv/orders.csv)"; }

TITLE[10]="A log made of JSON"
TEXT[10]='Every line in server/var/log/app.log is JSON. Which trace_id had the slowest request (the highest ms)? Write it to answers/10'
HINT[10]='jq reads JSON: jq -r "[.ms, .trace_id] | @tsv" FILE. Then sort -rn. Without jq: python3 can do it in one line, too.'
SOLUTION[10]='jq -r "[.ms, .trace_id] | @tsv" server/var/log/app.log | sort -rn | head -n 1 | cut -f 2 > answers/10'
check_10() { same 10 "$(sed -n 's/.*"ms": 48213, "trace_id": "\([0-9a-f]*\)".*/\1/p' server/var/log/app.log)"; }

TITLE[11]="What did they change?"
TEXT[11]='Compare server/etc/shop/app.conf.bak (old) with server/etc/shop/app.conf (new). Write the differences to answers/11'
HINT[11]='diff OLD NEW. With -u it looks like git.'
SOLUTION[11]='diff -u server/etc/shop/app.conf.bak server/etc/shop/app.conf > answers/11'
check_11() { [[ -s answers/11 ]] && grep -q 'WORKERS=1' answers/11 && grep -q 'WORKERS=2' answers/11 && ! grep -q '^[-+<>].*DB_PORT' answers/11 || { echo "answers/11 should show the line WORKERS in both versions, and no line that is the same in both."; return 1; }; }

LEVEL[12]="Level 3: rights"
TITLE[12]="Lock the secret"
TEXT[12]='server/etc/shop/secret.env holds a password, and everybody can read it. Only the owner may read and write it.'
HINT[12]='read = 4, write = 2, execute = 1. Three digits: owner, group, everybody else.'
SOLUTION[12]='chmod 600 server/etc/shop/secret.env'
check_12() { [[ $(mode server/etc/shop/secret.env) == 600 ]] || { echo "The rights are $(mode server/etc/shop/secret.env)."; return 1; }; }

TITLE[13]="Make it a program"
TEXT[13]='server/srv/tools/report.sh does not start. The owner may do everything, the group may read and start it, others may do nothing.'
HINT[13]='7 = 4+2+1. What is read and execute?'
SOLUTION[13]='chmod 750 server/srv/tools/report.sh'
check_13() { [[ $(mode server/srv/tools/report.sh) == 750 ]] || { echo "The rights are $(mode server/srv/tools/report.sh)."; return 1; }; }

TITLE[14]="A folder for the team"
TEXT[14]='In server/srv/team the group should be able to create files, and new files must belong to the group of the folder, no matter who made them.'
HINT[14]='Two rights for the group: write (w), and the special right s on the folder: chmod g+ws'
SOLUTION[14]='chmod g+ws server/srv/team'
check_14() { [[ $(stat -c %A server/srv/team) == d???rws* ]] || { echo "ls -ld shows $(stat -c %A server/srv/team). The group part should be rws."; return 1; }; }

TITLE[15]="Who left the door open?"
TEXT[15]='Some files below server/ can be changed by everybody. Find them, and take only this one right away.'
HINT[15]='find server -type f -perm -0002 finds them. chmod o-w takes the right away.'
SOLUTION[15]='find server -type f -perm -0002 -exec chmod o-w {} +'
check_15() {
  [[ -z $(find server -type f -perm -0002) ]] || { echo "Still open: $(find server -type f -perm -0002 | head -n 1)"; return 1; }
  [[ $(mode server/home/arjun/shared\ list.txt) == 664 ]] || { echo "You took away more than the right to write for others."; return 1; }
}

LEVEL[16]="Level 4: running programs"
TITLE[16]="The computer is slow"
TEXT[16]='A program with the name cruncher keeps the processor busy. Find it, and end it.'
HINT[16]='top shows the busiest programs (leave it with q). pgrep -af cruncher shows the number of the program. kill NUMBER ends it.'
SOLUTION[16]='pkill -f "^cruncher"'
setup_16() { nice -n 19 bash -c 'exec -a cruncher timeout 1800 bash -c "exec -a cruncher-loop bash -c \"while :; do :; done\""' >/dev/null 2>&1 & }
check_16() { if pgrep -f '^cruncher' >/dev/null; then echo "It is still running."; return 1; fi; }

TITLE[17]="Who listens there?"
TEXT[17]='A program listens on port 9417. Write its process number (PID) to answers/17'
HINT[17]='ss -tlnp shows ports that listen, with the program. Without ss: lsof -i :9417'
SOLUTION[17]='ss -tlnp "sport = :9417" | grep -oP "pid=\K[0-9]+" > answers/17'
setup_17() { timeout 1800 python3 -m http.server 9417 --bind 127.0.0.1 --directory answers >/dev/null 2>&1 & }
check_17() { local pid; pid=$(answer 17); [[ $pid =~ ^[0-9]+$ && $(tr '\0' ' ' <"/proc/$pid/cmdline" 2>/dev/null) == python3*9417* ]] || { echo "\"$pid\" is not the program on port 9417."; return 1; }; }

TITLE[18]="It does not listen to you"
TEXT[18]='A program with the name stubborn should stop, but it ignores a normal kill. End it anyway.'
HINT[18]='kill asks politely (signal TERM), so a program can save its data first. kill -9 does not ask. Always try the polite way first.'
SOLUTION[18]='pkill -f "^stubborn"; sleep 0.3; pkill -9 -f "^stubborn"'
setup_18() { bash -c 'exec -a stubborn bash -c "trap \"\" TERM INT; for i in {1..1800}; do sleep 1; done"' >/dev/null 2>&1 & }
check_18() { if pgrep -f '^stubborn' >/dev/null; then echo "It is still running."; return 1; fi; }

TITLE[19]="The shop does not start"
TEXT[19]='Run server/srv/tools/start-shop.sh and read what it says. Repair the settings in server/etc/shop/app.conf until the shop starts. Do not change the script. The data is in server/srv'
HINT[19]='There are two problems. A good error message names the first one, you repair it, and then you see the second one.'
SOLUTION[19]='sed -i "s/^PORT=.*/PORT=8000/; s#^DATA_DIR=.*#DATA_DIR=server/srv#" server/etc/shop/app.conf'
check_19() { local out; out=$(server/srv/tools/start-shop.sh 2>&1) || { echo "It says: $out"; return 1; }; [[ $(sha256sum <server/srv/tools/start-shop.sh) == "$(cat .start-shop.sum)" ]] || { echo "Please do not change the script."; return 1; }; }

TITLE[20]="Two kinds of output"
TEXT[20]='Run server/srv/tools/noisy.sh. Send the normal output to answers/20.out and the error messages to answers/20.err'
HINT[20]='> is the normal output, 2> is the error output. In a scheduled job you need both.'
SOLUTION[20]='server/srv/tools/noisy.sh > answers/20.out 2> answers/20.err'
check_20() { [[ $(cat answers/20.out 2>/dev/null) == *packed*shipped* && $(cat answers/20.err 2>/dev/null) == "printer 3 has no paper" ]] || { echo "The two files do not hold the right lines yet."; return 1; }; }

LEVEL[21]="Level 5: your own scripts"
TITLE[21]="A script that counts"
TEXT[21]='Write my/count.sh FILE STATUS. It prints how many requests in a web log have this status. If the file does not exist, it writes a message to the error output and ends with code 2. It must also work when the file name has spaces.'
HINT[21]='Start with: #!/usr/bin/env bash   and   set -euo pipefail. Always write "$1" with quotes. awk -v s="$2" gives awk your variable.'
SOLUTION[21]='cat > my/count.sh <<"END"
#!/usr/bin/env bash
set -euo pipefail
[[ -f $1 ]] || { echo "There is no file $1" >&2; exit 2; }
awk -v s="$2" "\$9 == s { n++ } END { print n + 0 }" "$1"
END
chmod +x my/count.sh'
check_21() {
  [[ -x my/count.sh ]] || { echo "my/count.sh does not exist, or it is not a program (chmod +x)."; return 1; }
  cp server/var/log/access.log "my/log with spaces.txt"
  [[ $(my/count.sh "my/log with spaces.txt" 401 2>&1) == "$(awk '$9 == 401' server/var/log/access.log | wc -l)" ]] || { echo "Wrong number, or a problem with spaces in the name."; return 1; }
  [[ $(my/count.sh server/var/log/access.log 418 2>&1) == 0 ]] || { echo "For a status that never happens it should print 0."; return 1; }
  local code=0 text; text=$(my/count.sh nothing.log 200 2>/dev/null) || code=$?
  [[ $code == 2 && -z $text ]] || { echo "For a missing file: code 2, and the message on the error output (you: code $code)."; return 1; }
}

TITLE[22]="Keep the newest three"
TEXT[22]='Write my/keep.sh FOLDER N. It deletes files called backup-* in the folder until only the newest N (by name) are left. All other files stay.'
HINT[22]='The names hold the date, so sort is enough. sort -r | tail -n +4 leaves out the first three. Test with echo before you use rm!'
SOLUTION[22]='cat > my/keep.sh <<"END"
#!/usr/bin/env bash
set -euo pipefail
find "$1" -maxdepth 1 -type f -name "backup-*" | sort -r | tail -n +$(($2 + 1)) | while IFS= read -r file; do rm -- "$file"; done
END
chmod +x my/keep.sh'
check_22() {
  [[ -x my/keep.sh ]] || { echo "my/keep.sh does not exist, or it is not a program (chmod +x)."; return 1; }
  local d="my/try folder"; rm -rf "$d"; mkdir "$d"
  touch "$d"/backup-2026-11-0{1..7}.gz "$d/notes.txt" "$d/old backup-list.txt"
  my/keep.sh "$d" 3 >/dev/null 2>&1 || { echo "Your script ended with an error."; return 1; }
  [[ $(ls "$d" | paste -sd' ') == "backup-2026-11-05.gz backup-2026-11-06.gz backup-2026-11-07.gz notes.txt old backup-list.txt" ]] || { echo "Left over: $(ls "$d" | paste -sd' ')"; return 1; }
  my/keep.sh "$d" 9 >/dev/null 2>&1 || { echo "With fewer files than N it should do nothing, without an error."; return 1; }
}

TITLE[23]="Which doors are open?"
TEXT[23]='Write my/ports.sh PORT... For every port of this computer it prints "9417 open" or "9418 closed". The exit code is 0 when all are open, otherwise 1.'
HINT[23]='bash can knock at a port: (exec 3<>/dev/tcp/127.0.0.1/9417) 2>/dev/null   "$@" holds all the words after the name of the script.'
SOLUTION[23]='cat > my/ports.sh <<"END"
#!/usr/bin/env bash
code=0
for port in "$@"; do
  if (exec 3<>"/dev/tcp/127.0.0.1/$port") 2>/dev/null; then echo "$port open"; else echo "$port closed"; code=1; fi
done
exit "$code"
END
chmod +x my/ports.sh'
check_23() {
  [[ -x my/ports.sh ]] || { echo "my/ports.sh does not exist, or it is not a program (chmod +x)."; return 1; }
  if ! (exec 3<>/dev/tcp/127.0.0.1/9417) 2>/dev/null; then setup_17; sleep 1; fi
  local out code=0; out=$(my/ports.sh 9417 9418 2>&1) || code=$?
  [[ $out == $'9417 open\n9418 closed' && $code == 1 ]] || { echo "my/ports.sh 9417 9418 printed \"${out//$'\n'/, }\" with code $code."; return 1; }
  my/ports.sh 9417 >/dev/null 2>&1 || { echo "When all are open, the code should be 0."; return 1; }
}

TITLE[24]="Repair a script"
TEXT[24]='my/collect.sh FROM TO should copy all .txt files into another folder and print how many. It fails with names that have spaces, and when the target folder already exists. Repair it.'
HINT[24]='shellcheck my/collect.sh names most problems. Quotes around every variable, mkdir -p, and find ... -exec cp -t "$to" {} + instead of a loop.'
SOLUTION[24]='cat > my/collect.sh <<"END"
#!/usr/bin/env bash
# Copies all .txt files below a folder into another folder, and prints how many it copied.   collect.sh FROM TO
set -euo pipefail
from=$1
to=$2
mkdir -p "$to"
find "$from" -type f -name "*.txt" -exec cp -t "$to" {} +
find "$to" -type f -name "*.txt" | wc -l
END'
check_24() {
  local out to="my/all texts"
  rm -rf "$to" my/all texts; mkdir "$to"          # the broken script makes the folders "my/all" and "texts"
  out=$(my/collect.sh server "$to" 2>&1) || { echo "It ended with an error: ${out:0:100}"; return 1; }
  [[ $out == 3 && -f "$to/shared list.txt" && ! -e my/all ]] || { echo "It printed \"${out:0:60}\". There are 3 .txt files below server/."; return 1; }
}
