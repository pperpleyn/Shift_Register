#!/bin/sh
# Creates a .env file with random secrets in the CURRENT folder, unless one already exists.
# Used by setup.sh and by the offline package's start.sh, so nobody has to edit .env by hand.

if [ -f .env ]; then
  echo "Keeping your existing .env"
  exit 0
fi

rand() {  # rand <length> <allowed characters>
  LC_ALL=C tr -dc "$2" < /dev/urandom 2>/dev/null | head -c "$1"
}

SECRET=$(rand 48 'A-Za-z0-9')
DBPASS=$(rand 24 'A-Za-z0-9')
ROOTPASS=$(rand 24 'A-Za-z0-9')
TEACHER=$(rand 8 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789')

if [ -z "$SECRET" ] || [ -z "$DBPASS" ] || [ -z "$ROOTPASS" ] || [ -z "$TEACHER" ]; then
  echo "Could not generate random passwords. Copy .env.example to .env and fill it in by hand."
  exit 1
fi

umask 077
cat > .env <<ENVFILE
CAI_SECRET_KEY=$SECRET
CAI_DB_PASSWORD=$DBPASS
CAI_DB_ROOT_PASSWORD=$ROOTPASS
CAI_TEACHER_CODE=$TEACHER
ENVFILE

echo "Created .env with random passwords"
