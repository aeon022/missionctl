#!/bin/sh
# Dependency vulnerability scan of every released tool; part of the audit before a release.
cd "$(dirname "$0")/.." || exit 1
fail=0
for r in mailctl calctl taskctl notectl missionctl budgetctl habctl timectl diaryctl postctl; do
	echo "== $r"
	if out=$(cd "$r" && GOWORK=off go run golang.org/x/vuln/cmd/govulncheck@latest ./... 2>&1); then
		echo "$out" | grep -E "No vulnerabilities|affected by"
	else
		echo "$out" | grep -E "Vulnerability #|Found in|Fixed in|affected by" || echo "$out" | tail -n 5
		fail=1
	fi
done
[ $fail = 0 ] && echo "ALLES SAUBER" || echo "BITTE PRUEFEN"
exit $fail
