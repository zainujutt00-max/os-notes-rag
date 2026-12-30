#!/usr/bin/env bash
# Run a published image and check it. Usage: deploy.sh IMAGE TAG
# The container lives inside the workflow job, which stands in for a server.
set -euo pipefail

image=$1
tag=$2
name=os-notes-rag

docker pull "$image:$tag"
docker run --detach --name "$name" --publish 8000:8000 "$image:$tag"
trap 'docker logs "$name"; docker rm --force "$name" > /dev/null' EXIT

health=$(curl --silent --show-error --fail --max-time 5 \
  --retry 10 --retry-delay 1 --retry-all-errors http://localhost:8000/health)
echo "health: $health"
if ! grep --quiet --fixed-strings "\"version\": \"$tag\"" <<< "$health"; then
  echo "The container does not report version $tag" >&2
  exit 1
fi

reply=$(curl --silent --show-error --fail --max-time 5 --get http://localhost:8000/ask \
  --data-urlencode "q=What information is stored in a PCB?")
echo "answer: $reply"
if ! grep --quiet --fixed-strings "Process Control Block" <<< "$reply"; then
  echo "The known answer is missing" >&2
  exit 1
fi
echo "Smoke test passed for $image:$tag"
