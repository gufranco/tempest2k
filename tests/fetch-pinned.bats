#!/usr/bin/env bats

setup() {
    export HOME="$BATS_TEST_TMPDIR/home"
    export GIT_AUTHOR_NAME=octocat GIT_AUTHOR_EMAIL=octocat@example.invalid
    export GIT_COMMITTER_NAME=octocat GIT_COMMITTER_EMAIL=octocat@example.invalid
    FETCH="$BATS_TEST_DIRNAME/../docker/fetch-pinned.sh"
    ORIGIN="$BATS_TEST_TMPDIR/origin"
    LOCK="$BATS_TEST_TMPDIR/toolchain.lock"
    mkdir -p "$HOME" "$ORIGIN"
    git -C "$ORIGIN" init -q
    printf 'first\n' >"$ORIGIN/README"
    git -C "$ORIGIN" add README
    git -C "$ORIGIN" commit -q -m first
    PINNED=$(git -C "$ORIGIN" rev-parse HEAD)
    printf 'second\n' >"$ORIGIN/README"
    git -C "$ORIGIN" commit -q -am second
}

write_lock() {
    printf 'rmac file://%s %s\n' "$ORIGIN" "$1" >"$LOCK"
}

@test "checks out the pinned commit and prints the lock line" {
    # Arrange
    write_lock "$PINNED"

    # Act
    run "$FETCH" "$LOCK" rmac "$BATS_TEST_TMPDIR/rmac"

    # Assert
    [ "$status" -eq 0 ]
    [ "$output" = "rmac file://$ORIGIN $PINNED" ]
    [ "$(git -C "$BATS_TEST_TMPDIR/rmac" rev-parse HEAD)" = "$PINNED" ]
}

@test "rejects an abbreviated pin before cloning" {
    # Arrange
    write_lock "${PINNED:0:7}"

    # Act
    run "$FETCH" "$LOCK" rmac "$BATS_TEST_TMPDIR/rmac"

    # Assert
    [ "$status" -eq 1 ]
    [ "$output" = "fetch-pinned: pin for rmac must be a full 40-hex commit, got '${PINNED:0:7}'" ]
    [ ! -e "$BATS_TEST_TMPDIR/rmac" ]
}

@test "fails when the remote does not hold the pinned commit" {
    # Arrange
    missing=0123456789abcdef0123456789abcdef01234567
    write_lock "$missing"

    # Act
    run "$FETCH" "$LOCK" rmac "$BATS_TEST_TMPDIR/rmac"

    # Assert
    [ "$status" -eq 1 ]
    [ "${lines[-1]}" = "fetch-pinned: commit $missing for rmac not found at file://$ORIGIN" ]
}

@test "fails when the remote cannot be cloned" {
    # Arrange
    printf 'rmac file://%s/absent %s\n' "$BATS_TEST_TMPDIR" "$PINNED" >"$LOCK"

    # Act
    run "$FETCH" "$LOCK" rmac "$BATS_TEST_TMPDIR/rmac"

    # Assert
    [ "$status" -eq 1 ]
    [ "${lines[-1]}" = "fetch-pinned: could not clone rmac from file://$BATS_TEST_TMPDIR/absent" ]
}

@test "names a lock entry that does not exist" {
    # Arrange
    write_lock "$PINNED"

    # Act
    run "$FETCH" "$LOCK" rln "$BATS_TEST_TMPDIR/rln"

    # Assert
    [ "$status" -eq 1 ]
    [ "$output" = "fetch-pinned: no entry named 'rln' in $LOCK" ]
}

@test "prints usage when an argument is missing" {
    # Arrange
    write_lock "$PINNED"

    # Act
    run "$FETCH" "$LOCK" rmac

    # Assert
    [ "$status" -eq 1 ]
    [ "$output" = "fetch-pinned: usage: fetch-pinned <lock file> <name> <destination>" ]
}
