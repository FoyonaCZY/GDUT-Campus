#!/usr/bin/env bash
# Run only from the protected production job after tests on main.
set -euo pipefail
[[ "$GITHUB_REF" == refs/heads/main && "$GITHUB_REPOSITORY" == FoyonaCZY/GDUT-Campus ]]
[[ "$GITHUB_SHA" =~ ^[a-f0-9]{40}$ ]]
[[ "$GITHUB_RUN_NUMBER" =~ ^[1-9][0-9]*$ && "$GITHUB_RUN_ATTEMPT" =~ ^[1-9][0-9]*$ ]]
umask 077
dir="$(mktemp -d)"
trap 'rm -f -- "$dir/key" "$dir/hosts" && rmdir -- "$dir"' EXIT
printf '%s\n' "$GDUT_DEPLOY_KEY" >"$dir/key"
printf '%s\n' "$GDUT_DEPLOY_KNOWN_HOSTS" >"$dir/hosts"
unset GDUT_DEPLOY_KEY GDUT_DEPLOY_KNOWN_HOSTS
conn=(ssh -T -oBatchMode=yes -oIdentitiesOnly=yes -oStrictHostKeyChecking=yes
      -oUserKnownHostsFile="$dir/hosts" -oConnectTimeout=20 -oServerAliveInterval=15
      -oLogLevel=ERROR -oConnectionAttempts=3 -i "$dir/key" "gdut-publish@$GDUT_DEPLOY_HOST")
if [[ "$1" == rollback ]]; then
    [[ "$2" =~ ^[0-9a-f]{40}$ ]]
    "${conn[@]}" "rollback $2"
    exit
fi
test "$1" = deploy
digest="$(sha256sum release/campus.tar | cut -d' ' -f1)"
expected="$(python3 -c "import json; print(json.load(open('release/release.json'))['archive'])")"
test "$digest" = "$expected"
"${conn[@]}" "status"
"${conn[@]}" "publish $GITHUB_RUN_NUMBER $GITHUB_RUN_ATTEMPT $GITHUB_SHA $digest" <release/campus.tar
