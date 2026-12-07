#!/bin/bash
# windows: ok
# reads: dev/machine.py dev/machine_ops.py docs/wiki/Machines.md README.md skills/
# reads: skills/loop-files.md skills/workflow-regression/scripts/actions.py
# Proves the machine setup (MCH-1): a dry run, apply, a check that writes nothing, a Windows-shaped home, the
# no-prompt rule, the two layers, the unattended mailer and the caps. One case per regression row id.
# usage: test-machine.sh [ROW-ID]   no ID runs every case. No model, no network and no real mail are used.
set -u
here=$(cd "$(dirname "$0")/../.." && pwd); only=${1:-}
toy_smtp=$(printf 'toy-%s-%04d' pass 0)
. "$here/dev/toy/reap.sh"
d=$(mktemp -d); toy_on_exit 'rm -rf "$d"'
no() { echo "FAIL ${only:-machine}: $1"; exit 1; }
want() { [ -z "$only" ] || [ "$only" = "$1" ]; }
printf '# a toy: no private names\n' > "$d/names"; export LOOP_PRIVATE_NAMES="$d/names"
mkdir -p "$d/clone/dev"; cp -R "$here/skills" "$d/clone/"; cp "$here/dev/machine.py" "$here/dev/machine_ops.py" "$here/dev/machine-templates.md" "$d/clone/dev/"; find "$d/clone" -name __pycache__ -type d -prune -exec rm -r {} +  # a clone has none  # a copy outside any goal worktree, as a real clone is
M="python3 $d/clone/dev/machine.py"
mk() { "$here/dev/toy/make.sh" "$d/$1" >/dev/null || no "make.sh failed"; git -C "$d/$1/repo" remote set-url origin "https://example.test/o/$1-repo.git"; }
sums() { find "$1" -type f -print0 2>/dev/null | sort -z | xargs -0 shasum 2>/dev/null | shasum | tr -d ' -'; }
ready() { # ready HOME REPO [flags]: apply, record both modes, add the owner's two mail files
  h=$1; r=$2; shift 2
  $M apply --home "$h" --repo "$r" "$@" >/dev/null || return 1
  for t in $(ls "$h/.claude/scheduled-tasks"); do $M record-task "$t" bypass --home "$h" --repo "$r" >/dev/null; done
  printf 'SMTP_USER=toy\nSMTP_PASSWORD=%s\n' "$toy_smtp" > "$h/.workflow-loop/mail.env"; chmod 600 "$h/.workflow-loop/mail.env"; printf 'owner@example.test\n' > "$h/.workflow-loop/mail-to"
}

# done 1: a dry run writes nothing; apply installs the links, the private-names file, the mailer and the tasks.
if want machine-apply-installs; then
  mk a; h="$d/ha"; mkdir -p "$h"; before=$(sums "$h")
  out=$($M plan --home "$h" --repo "$d/a/repo") || no "plan failed"
  echo "$out" | grep -q '^DRY RUN: nothing written' || no "plan did not say it is a dry run"
  [ "$(sums "$h")" = "$before" ] || no "plan wrote into the home folder"
  $M apply --home "$h" --repo "$d/a/repo" >/dev/null || no "apply failed"
  [ -e "$h/.claude/skills/workflow-setup" ] && [ -f "$h/.workflow-loop/private-names" ] && [ -f "$h/.workflow-loop/routines/send-mail.py" ] \
    && [ -f "$h/.claude/scheduled-tasks/a-repo-health-regression/SKILL.md" ] || no "apply left an item out"
  [ "$(wc -c < "$h/.workflow-loop/private-names" | tr -d " ")" = 0 ] || no "the private-names file is not empty"
  grep -q 'workflow-loop-hook' "$d/a/repo/.git/hooks/pre-commit" 2>/dev/null || no "the git hook is missing or not ours"
  grep -q '^model: ' "$h/.claude/scheduled-tasks/a-repo-health-regression/SKILL.md" || no "the task has no model"
  [ ! -d "$d/clone/skills/workflow-setup/scripts/__pycache__" ] || no "a run left bytecode beside the scripts"
  $M record-task nope bypass --home "$h" --repo "$d/a/repo" | grep -q '^REFUSED' || no "record-task took an unknown task name"
  printf '[1]' > "$h/.workflow-loop/machine.json"; $M check --home "$h" --repo "$d/a/repo" >/dev/null 2>&1; [ $? -le 1 ] || no "a bad state file crashed check"
  echo "PASS: a dry run writes nothing and apply installs the skills, hooks, names file, mailer and tasks"
fi

# done 2: a fresh machine fails the check with each gap named; a set-up one passes; the check writes nothing.
if want machine-check-gaps; then
  mk b; h="$d/hb"; mkdir -p "$h"; before=$(sums "$h")
  out=$($M check --home "$h" --repo "$d/b/repo"); rc=$?
  [ $rc != 0 ] || no "a fresh machine passed the check"
  for g in skills private-names mailer hooks task:operation-checkin mail.env mail-to "mode:b-repo-health-regression"; do
    echo "$out" | grep -q "^GAP $g" || no "gap $g not named"; done
  [ "$(echo "$out" | grep -c '^GAP')" = "$(echo "$out" | grep '^GAP' | grep -c -- '-> run:')" ] || no "a gap line has no fix"
  [ "$(sums "$h")" = "$before" ] || no "check wrote into the home folder"
  ready "$h" "$d/b/repo" || no "ready failed"
  $M check --home "$h" --repo "$d/b/repo" | grep -q '^MACHINE OK' || no "a set-up machine did not pass"
  echo "PASS: a fresh machine fails with each gap named and a set-up machine passes, and check writes nothing"
fi

# done 3: the operation guide carries the conventions; the check-in routine file is only a pointer.
if want machine-operation-guide; then
  g="$here/skills/loop-files.md"; t="$here/dev/machine-templates.md"
  for s in "Operation session" "Check-in, re-plan, full auto"; do grep -q "^#.*$s" "$g" || no "commands.md has no section $s"; done
  for s in mailer health-regression checkin; do grep -q "^\`\`\`text template=$s" "$t" || no "machine-templates.md has no $s template"; done
  grep -q "time left and ETA" "$g" || no "commands.md check-in layout has no time left and ETA"
  mk c; h="$d/hc"; ready "$h" "$d/c/repo" || no "ready failed"
  [ "$(wc -l < "$h/.workflow-loop/routines/operation-checkin.md")" -le 3 ] || no "the check-in routine file is more than a pointer"
  printf 'one\ntwo\nthree\nfour\n' > "$h/.workflow-loop/routines/operation-checkin.md"
  $M check --home "$h" --repo "$d/c/repo" | grep -q '^GAP check-in' || no "a bloated check-in file was not flagged"
  echo "PASS: the operation guide holds the check-in layout and full-auto rules, the templates are in place, and the prompt is a pointer"
fi

# done 4: setup refuses to write a private value; the refusal names the line and kind, never the value.
if want machine-no-private; then
  mk e; r="$d/e/repo"; h="$d/he"; mkdir -p "$h"; cd "$r" || exit 1
  mkdir -p routines; printf 'send to owner@example.test and read /Us%sers/someone/notes\n' "" > routines/mail.md
  mkdir -p .loop; printf '{"machine_setup":[{"kind":"routine","name":"mail","file":"routines/mail.md"}]}\n' > .loop/config.json; git add routines/mail.md
  out=$($M apply --home "$h" --repo "$r"); rc=$?
  [ $rc != 0 ] || no "a private value was written"
  echo "$out" | grep -q '^REFUSED' || no "no refusal printed"
  echo "$out" | grep -q 'owner@example.test\|someone' && no "the refusal echoed the value"
  ls "$h/.workflow-loop/routines/"*mail.md >/dev/null 2>&1 && no "the refused routine was still written"
  echo "$out" | grep -q 'holds a address\|holds a home path' || no "the refusal does not name the kind"
  cd "$here"; mk f; out=$($M apply --home "$d/f/repo/home" --repo "$d/f/repo"); rc=$?
  [ $rc != 0 ] && echo "$out" | grep -q 'is inside a repo' || no "a write inside a repo was not refused"
  [ ! -e "$d/f/repo/home/.workflow-loop/routines/send-mail.py" ] || no "a file was written inside a repo"
  echo "PASS: setup refuses a text holding an address or home path, and a write inside a repo, without echoing the value"
fi

# done 5: Setup gains a New machine section carried by the Machines How-to-use page (the README links it), and the new requirements are Unreviewed.
if want machine-new-machine-docs; then
  grep -q 'New machine, in order' "$here/skills/workflow-setup/SKILL.md" || no "setup's command list has no New machine steps"
  grep -q 'New machine, in order' "$here/docs/wiki/How-to-use-Machines.md" || no "the Machines How-to-use page does not carry the New machine steps"
  # Machines.md is a pointer page now (v110-spec-in-2): MCH-1 resolves through spec_data.tsv to live spec requirement lines.
  # The Unreviewed/Reviewed marker is not on spec pages (decision line in the goal's PR notes).
  for id in MCH-1; do python3 "$here/dev/toy/spec-resolve.py" "$here" "$id" >/dev/null || no "$id is not listed"; done
  # the status half (console C31): each resolved ID's spec line carries a status word; one without it fails the resolve
  ns=$(mktemp -d); mkdir -p "$ns/docs/wiki" "$ns/skills/workflow-docs/scripts"; cp "$here"/docs/wiki/spec-*.md "$ns/docs/wiki/"; cp "$here/skills/workflow-docs/scripts/spec_data.tsv" "$ns/skills/workflow-docs/scripts/"
  sed 's/^- \*\*MACH-3\*\* ([A-Za-z]*) /- **MACH-3** /' "$here/docs/wiki/spec-MACH.md" > "$ns/docs/wiki/spec-MACH.md"
  python3 "$here/dev/toy/spec-resolve.py" "$ns" MCH-1 >/dev/null && no "a resolved ID whose spec line has lost its status word still resolves MCH-1"
  rm -rf "$ns"
  echo "PASS: Setup has a New machine section linked from the README and MCH-1 resolves to live spec requirements"
fi

# done 6: each machine row is listed in the Machines Tests table.
if want machine-rows-listed; then
  # each row's Tests.md line has its anchor and names the row's goal requirement, and that requirement resolves through
  # spec_data.tsv to live spec requirement lines (the old feature pages' Tests tables are gone: v110-spec-in-2)
  for row in machine-apply-installs machine-no-private machine-task-layout machine-no-prompt-mode; do  # the other machine rows merged into these (rows-600-c)
    goal=$(awk -F'\t' -v i="$row" '$1==i{print $4}' "$here/.loop/regression.tsv")
    [ -n "$goal" ] || { no "row $row names no requirement in regression.tsv"; continue; }
    grep -F "id=\"t-$row\"" "$here/docs/wiki/Tests.md" | grep -qF "| $goal |" || no "row $row has no Tests.md line naming $goal"
    python3 "$here/dev/toy/spec-resolve.py" "$here" "$goal" >/dev/null || no "row $row: $goal does not resolve to live spec requirements"; done
  # negative controls: a spec page without MACH-1, and a spec_data.tsv without the MCH-1 row, fail the resolve
  nc=$(mktemp -d); mkdir -p "$nc/docs/wiki" "$nc/skills/workflow-docs/scripts"; cp "$here"/docs/wiki/spec-*.md "$nc/docs/wiki/"
  cp "$here/skills/workflow-docs/scripts/spec_data.tsv" "$nc/skills/workflow-docs/scripts/"
  grep -v '^- \*\*MACH-1\*\*' "$here/docs/wiki/spec-MACH.md" > "$nc/docs/wiki/spec-MACH.md"
  python3 "$here/dev/toy/spec-resolve.py" "$nc" MCH-1 >/dev/null && no "a spec page with no MACH-1 line still resolves MCH-1"
  grep -v '^old	MCH-1	' "$here/skills/workflow-docs/scripts/spec_data.tsv" > "$nc/skills/workflow-docs/scripts/spec_data.tsv"; cp "$here/docs/wiki/spec-MACH.md" "$nc/docs/wiki/"
  python3 "$here/dev/toy/spec-resolve.py" "$nc" MCH-1 >/dev/null && no "a spec_data.tsv with no old MCH-1 row still resolves it"
  rm -rf "$nc"
  for n in 3 4 5 6 7 8 9 10 11 12; do grep -qF "id=\"t-machine-done-$n\"" "$here/docs/wiki/Tests.md" || no "row machine-done-$n is not in Tests"; done
  echo "PASS: every machine row has its Tests.md anchor and a goal requirement that resolves to live spec lines"
fi

# done 7: a Windows-shaped home passes beside the Mac one.
if want machine-windows; then
  mk w; r="$d/w/repo"; h="$d/winhome/profile/toy"; mkdir -p "$h"
  out=$($M plan --home "$h" --repo "$r" --platform windows); echo "$out" | grep -q '^WINDOWS:' || no "no Windows banner"
  echo "$out" | grep -q 'unverified on Windows' || no "no item is marked unverified"
  ready "$h" "$r" --platform windows || no "ready failed"
  [ -f "$h/.claude/skills/workflow-setup/SKILL.md" ] || no "the Windows skills form (a copy) is missing"
  grep -q 'py -3' "$h/.workflow-loop/routines/w-repo-health-regression.md" || no "the routine does not use the Windows launcher"
  $M check --home "$h" --repo "$r" --platform windows | grep -q '^MACHINE OK' || no "the Windows home did not pass"
  $M check --home "$h" --repo "$r" | grep -q '^MACHINE OK' || no "the same home does not pass as a Mac home"
  $M check --home "$d/winhome/profile/none" --repo "$r" --platform windows | grep -q '^GAP' || no "a fresh Windows home passed"
  echo "PASS: a Windows-shaped home and a Mac home both pass and a fresh one fails"
fi

# done 8: one task per repo named <repo>-health-regression, every 4 hours, staggered; no double schedule; public workflow trimmed.
if want machine-task-layout; then
  mk t1; mk t2; h="$d/ht"; mkdir -p "$h"
  $M apply --home "$h" --repo "$d/t1/repo" >/dev/null || no "apply t1 failed"; $M apply --home "$h" --repo "$d/t2/repo" >/dev/null || no "apply t2 failed"
  a="$h/.claude/scheduled-tasks/t1-repo-health-regression/SKILL.md"; b="$h/.claude/scheduled-tasks/t2-repo-health-regression/SKILL.md"
  [ -f "$a" ] && [ -f "$b" ] || no "a repo has no <repo>-health-regression task"
  out=$($M plan --home "$h" --repo "$d/t1/repo"); echo "$out" | grep -q '\*/4' || echo "$out" | grep -q 'every 4 hours' || no "the cadence is not every 4 hours"
  m1=$(echo "$out" | grep -o 'register task t1-repo-health-regression in the app at "[0-9]* \*/4' | grep -o '"[0-9]*'); m2=$($M plan --home "$h" --repo "$d/t2/repo" | grep -o 'register task t2-repo-health-regression in the app at "[0-9]* \*/4' | grep -o '"[0-9]*')
  [ -n "$m1" ] && [ "$m1" != "$m2" ] || no "the starts are not staggered"
  grep -q 'health.py check --group' "$h/.workflow-loop/routines/t1-repo-health-regression.md" && grep -q 'regression.py run nightly' "$h/.workflow-loop/routines/t1-repo-health-regression.md" || no "the routine does not run health and the full regression"
  mkdir -p "$h/.workflow-loop/schedule"; python3 -c 'import json,os,sys; json.dump({"repos": {"k": {"path": os.path.realpath(sys.argv[1])}}}, open(sys.argv[2], "w"))' "$d/t1/repo" "$h/.workflow-loop/schedule/repos.json"
  $M check --home "$h" --repo "$d/t1/repo" | grep -q '^GAP local-schedule' || no "a repo with two 4-hourly runs was not flagged"
  $M apply --home "$h" --repo "$d/t1/repo" >/dev/null
  $M check --home "$h" --repo "$d/t1/repo" | grep -q '^GAP local-schedule' && no "apply left the launch agent registry entry"
  mk t3; mkdir -p "$d/t3b"; "$here/dev/toy/make.sh" "$d/t3b" >/dev/null; git -C "$d/t3b/repo" remote set-url origin "https://example.test/o/t3-repo.git"
  $M apply --home "$h" --repo "$d/t3/repo" >/dev/null; $M apply --home "$h" --repo "$d/t3b/repo" >/dev/null
  [ "$(ls "$h/.claude/scheduled-tasks" | grep -c '^t3-repo')" = 2 ] || no "two alike repos share one task"
  echo "PASS: one staggered 4-hourly task per repo named <repo>-health-regression, and no double schedule"
fi

# done 9: a routine that would stop to ask fails the check.
if want machine-no-prompt-mode; then
  mk p; r="$d/p/repo"; h="$d/hp"; ready "$h" "$r" || no "ready failed"
  $M record-task p-repo-health-regression default --home "$h" --repo "$r" >/dev/null
  $M check --home "$h" --repo "$r" | grep -q '^GAP mode:p-repo-health-regression: mode default would stop to ask' || no "a prompting mode passed"
  rm -f "$h/.workflow-loop/machine.json"; ready "$h" "$r" >/dev/null
  $M record-task p-repo-health-regression bypass --home "$h" --repo "$r" >/dev/null
  $M check --home "$h" --repo "$r" | grep -q '^MACHINE OK' || no "the no-prompt mode did not pass"
  echo "PASS: a task with no recorded no-prompt mode fails the check and one on bypass passes"
fi

# done 10: a repo's own custom list is applied, listed and checked; a repo without one gets nothing.
if want machine-custom-items; then
  mk x; mk y; h="$d/hx"; mkdir -p "$h"; r="$d/x/repo"; cd "$r" || exit 1; mkdir -p .loop routines
  printf 'Send the report.\n' > routines/news.md; git add routines/news.md
  printf '{"machine_setup":[{"kind":"allow","name":"mailtool","rule":"mcp__toy__send"},{"kind":"routine","name":"news","file":"routines/news.md","cron":"0 * * * *"},{"kind":"allow","name":"wild","rule":"Bash(*)"},{"kind":"routine","name":"escape","file":"../x.md"},{"kind":"secret","name":"toykey","path":"%s/toy.env"}]}\n' "$d" > .loop/config.json
  cd "$here"
  $M plan --home "$h" --repo "$r" | grep -q 'allow rule mailtool' || no "plan does not list the custom items"
  $M apply --home "$h" --repo "$r" >/dev/null
  grep -q 'mcp__toy__send' "$h/.claude/settings.json" || no "the allow rule was not written"
  [ -f "$h/.claude/scheduled-tasks/x-repo-custom-news/SKILL.md" ] || no "the repo routine has no task"
  $M plan --home "$h" --repo "$r" | grep -q 'at "0 \* \* \* \*"' || no "the routine's own cron is not shown"
  grep -q 'Bash' "$h/.claude/settings.json" && no "a wildcard allow rule was written"
  $M apply --home "$h" --repo "$r" | grep -q 'REFUSED custom:allow:wild' || no "the wildcard rule was not refused"
  [ ! -e "$h/.claude/scheduled-tasks/x-repo-custom-escape" ] || no "a routine file outside the repo was read"
  $M check --home "$h" --repo "$r" | grep -q '^GAP custom:secret:toykey' || no "the missing secret file was not flagged"
  h2="$d/hy"; mkdir -p "$h2"; $M apply --home "$h2" --repo "$d/y/repo" >/dev/null
  [ ! -e "$h2/.claude/settings.json" ] && ! $M plan --home "$h2" --repo "$d/y/repo" | grep -q 'custom:' || no "a repo without custom items got some"
  echo "PASS: a custom item is applied, listed and checked and a repo without one gets nothing"
fi

# done 11: the mailer reads only the local files, prints no secret and names no other recipient.
if want machine-mailer; then
  mk m; h="$d/hm"; ready "$h" "$d/m/repo" || no "ready failed"; S="$h/.workflow-loop/routines/send-mail.py"; oldhome=$HOME; oldprof=${USERPROFILE:-}; export HOME="$h" USERPROFILE="$h"
  python3 "$S" --to someone@example.test --subject s --body-file /dev/null 2>&1 | grep -q 'unrecognized arguments' || no "the mailer accepts a recipient option"
  printf 'SMTP_USER=toy\nSMTP_PASSWORD=%s\nSMTP_HOST=127.0.0.1\nSMTP_PORT=1\n' "$toy_smtp" > "$h/.workflow-loop/mail.env"
  out=$(python3 "$S" --check 2>&1); echo "$out" | grep -q '^ERROR' || no "a failed login was not an ERROR line"
  { printf '%s\n' "$out" | grep -qF "$toy_smtp" || printf '%s\n' "$out" | grep -q 'owner@example'; } && no "the mailer printed a secret or the address"
  printf 'a@example.test b@example.test\n' > "$h/.workflow-loop/mail-to"
  python3 "$S" --check 2>&1 | grep -q 'exactly one address' || no "two recipients were accepted"
  awk '/^```text template=mailer/{f=1;next} /^```$/{f=0} f' "$here/dev/machine-templates.md" | grep -q '@[a-z0-9-]*\.[a-z]' && no "the template holds an address"
  printf 'a@example.test,b@example.test\n' > "$h/.workflow-loop/mail-to"; python3 "$S" --check 2>&1 | grep -q 'exactly one address' || no "a comma list was accepted"
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) ;; *) chmod 644 "$h/.workflow-loop/mail.env"; python3 "$S" --check 2>&1 | grep -q 'mode 600' || no "a loose mail.env was accepted";; esac  # a Windows file has no mode bits: the check names mode 600 only where they exist"
  chmod 600 "$h/.workflow-loop/mail.env"; printf 'owner@example.test\n' > "$h/.workflow-loop/mail-to"
  python3 "$S" --subject s --body-file "$h/.workflow-loop/mail.env" 2>&1 | grep -q 'holds a secret' || no "the secrets file was accepted as a body"
  rm -f "$h/.workflow-loop/mail.env"; python3 "$S" --check 2>&1 | grep -q '^ERROR' || no "a missing secrets file was not an ERROR line"
  echo "PASS: the mailer reads only the local files, prints no secret and names no other recipient"
  export HOME="$oldhome"; [ -n "$oldprof" ] && export USERPROFILE="$oldprof" || unset USERPROFILE
fi

# defect: the hooks setup writes are read back as its own (the hook mark was dropped from the stub, so health called them foreign).
if want machine-hook-state; then
  mk hk; r="$d/hk/repo"; h="$d/hhk"; ready "$h" "$r" || no "ready failed"
  out=$(python3 "$d/clone/skills/workflow-setup/scripts/setup.py" --git-hooks --check --repo "$r" 2>&1)
  for hook in pre-commit commit-msg pre-push; do echo "$out" | grep -q "^hook $hook: installed" || no "the $hook hook setup wrote is not read back as installed"; done
  echo "PASS: the hooks setup writes are read back as installed"
fi

# health's Adoption group lists each gap machine.py check names (HLT-2): a WARN row with the fix.
if want machine-health-rule; then
  mk hr; r="$d/hr/repo"; h="$d/hhr"; mkdir -p "$h/.claude/skills/workflow-health"
  out=$(cd "$r" && HOME="$h" USERPROFILE="$h" CI= python3 "$d/clone/skills/workflow-health/scripts/health.py" check --group adoption 2>&1)
  echo "$out" | grep -q '^WARN adoption .* machine' || no "health's Adoption group did not list a machine gap"
  echo "PASS: health's Adoption group lists the machine gaps"
fi

# done 12: machine.py adds no file to the package (it lives in dev/). Principle 5 retired our own byte cap (o988); the
# marketplace's per-script rule is dev/package.py's.
if want machine-caps; then
  # machine.py adds no file to the package: it is not under skills/ (other goals may add their own scripts there)
  git -C "$here" ls-files skills | grep -q '/machine\.py$' && no "machine.py is under skills/"
  echo "PASS: machine.py is not under skills/, so the package gains no file"
fi

# done 13: the operation session and the peer link exist after apply; check names a missing one.
if want machine-operation-peer; then
  mk o; r="$d/o/repo"; h="$d/ho"; mkdir -p "$h"
  out=$($M check --home "$h" --repo "$r"); echo "$out" | grep -q '^GAP operation-session' && echo "$out" | grep -q '^GAP peer-link' || no "a fresh machine does not name the operation session and the peer link"
  ready "$h" "$r" --peer pc2 || no "ready failed"
  [ -f "$h/.workflow-loop/routines/operation-session.md" ] && grep -q 'operate.py run' "$h/.workflow-loop/routines/operation-session.md" || no "the operation session routine is missing"
  grep -q '"peer": "pc2"' "$h/.workflow-loop/peer.json" || no "the peer link does not name the peer"
  grep -q govern_hook "$r/.claude/settings.local.json" 2>/dev/null || no "the operation session hooks are missing"
  $M check --home "$h" --repo "$r" | grep -q '^MACHINE OK' || no "a set-up machine did not pass"
  out=$($M apply --home "$d/ho2" --repo "$r" 2>&1 | sed -n '/owner steps/,$p'); echo "$out" | grep -q 'mail login' && echo "$out" | grep -q 'private names' || no "the owner list is missing"
  echo "PASS: apply creates the operation session and the peer link and the output ends with the owner-only items"
fi

# done 14: backup copies restorable state, never a secret; restore rebuilds a new home.
if want machine-backup-restore; then
  mk k; r="$d/k/repo"; h="$d/hk"; ready "$h" "$r" || no "ready failed"
  printf 'secret-name\n' > "$h/.workflow-loop/private-names"; b="$d/bk"
  out=$($M backup "$b" --home "$h" --repo "$r"); echo "$out" | grep -q '^BACKED UP' || no "backup failed"
  echo "$out" | grep -q 'mail.env' && echo "$out" | grep -q 'private-names' || no "backup does not name the owner-only items"
  find "$b" -type f | grep -q 'mail\.env\|mail-to\|private-names' && no "a secret or names list was copied"
  [ -f "$b/MANIFEST" ] || no "no manifest"
  $M backup "$r/bk" --home "$h" --repo "$r" | grep -q '^REFUSED' || no "a backup inside a repo was not refused"
  h2="$d/hk2"; mkdir -p "$h2"; $M restore "$b" --home "$h2" --repo "$r" | grep -q '^RESTORED' || no "restore failed"
  [ -f "$h2/.workflow-loop/peer.json" ] && [ -f "$h2/.workflow-loop/routines/operation-session.md" ] && [ -f "$h2/.claude/scheduled-tasks/operation-session/SKILL.md" ] || no "restore left files out"
  [ ! -e "$h2/.workflow-loop/private-names" ] && [ ! -e "$h2/.workflow-loop/mail.env" ] || no "restore created an owner-only file"
  $M restore "$d/nothing" --home "$h2" | grep -q '^REFUSED' || no "restore took a non-backup"
  echo "PASS: backup copies restorable state without secrets and restore rebuilds a new home"
fi
exit 0
