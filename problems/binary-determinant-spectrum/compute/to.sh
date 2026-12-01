#!/bin/sh
# usage: to.sh SECONDS cmd args...   (portable timeout via perl alarm)
s=$1; shift
exec perl -e 'alarm shift; exec @ARGV or die "exec failed"' "$s" "$@"
