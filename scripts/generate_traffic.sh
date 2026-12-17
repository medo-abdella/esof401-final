#!/usr/bin/env bash
# Sends normal requests, errors and slow requests to the app.
BASE="${1:-http://localhost:5000}"
for i in $(seq 1 30); do
  curl -s -o /dev/null -X POST "$BASE/todos" -H 'Content-Type: application/json' -d "{\"title\":\"task $i\"}"
  curl -s -o /dev/null "$BASE/todos"
  curl -s -o /dev/null "$BASE/health"
  [ $((i % 5)) -eq 0 ] && curl -s -o /dev/null "$BASE/error"
  [ $((i % 7)) -eq 0 ] && curl -s -o /dev/null "$BASE/slow"
  [ $((i % 9)) -eq 0 ] && curl -s -o /dev/null -X POST "$BASE/todos" -H 'Content-Type: application/json' -d '{}'
  sleep 0.5
done
echo "traffic generated"
