#!/bin/sh
set -e
root=$(git show HEAD:ROOT.sha256 | sha256sum | cut -d" " -f1)
git log -1 --format=%B | grep -q "Anchor-Root-Sha256: $root" || { echo "FAIL $root"; exit 1; }
echo "OK(binding) $root"
git log -1 --format=%B | grep -Eq "^(Reviewed-by: .+scope-covered=.+scope-not-covered=.+hash=[0-9a-f]{64}|Acceptance-by: owner scope-covered=.+scope-not-covered=.+hash=[0-9a-f]{64})" || { echo "FAIL(scope-signature)"; exit 1; }
echo "OK(scope-signature)"
i=1; for f in MANIFEST.sha256 AUDIT-MANIFEST.sha256 ALL-FILES.sha256; do h=$(git show HEAD:$f | sha256sum | cut -d" " -f1); sz=$(git show HEAD:$f | wc -c); line=$(git show HEAD:ROOT.sha256 | sed -n "${i}p"); echo "$f $h $sz ROOT第${i}行"; [ "$line" = "$h  $sz  $f" ] || { echo "FAIL(chain) $f"; exit 1; }; i=$((i+1)); done
echo "OK(chain)"
