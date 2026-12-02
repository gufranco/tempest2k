#!/usr/bin/env bats

setup() {
    export HOME="$BATS_TEST_TMPDIR/home"
    export T2K_STUB_LOG="$BATS_TEST_TMPDIR/docker.log"
    export T2K_STUB_ENGINE=up
    export T2K_STUB_IMAGE=present
    export PATH="$BATS_TEST_DIRNAME/stubs:$PATH"
    CHECKOUT="$BATS_RUN_TMPDIR/checkout"
    rm -rf -- "${CHECKOUT:?}"
    mkdir -p "$HOME" "$CHECKOUT/docker" "$CHECKOUT/tools"
    cp "$BATS_TEST_DIRNAME/../t2k" "$CHECKOUT/t2k"
    printf 'FROM scratch\n' >"$CHECKOUT/docker/Dockerfile"
    printf '*\n' >"$CHECKOUT/.dockerignore"
    : >"$CHECKOUT/tools/pyproject.toml"
    : >"$CHECKOUT/tools/uv.lock"
    : >"$T2K_STUB_LOG"
    git -C "$CHECKOUT" init -q
}

run_prefix() {
    printf 'run --rm -i --user %s:%s -v %s:/work -w /work t2k-toolchain:' "$(id -u)" "$(id -g)" "$CHECKOUT"
}

@test "no arguments prints usage and exits 2" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k

    # Assert
    [ "$status" -eq 2 ]
    [ "${lines[0]}" = "usage: ./t2k <command> [args]" ]
}

@test "an unknown subcommand prints usage and exits 2" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k frobnicate

    # Assert
    [ "$status" -eq 2 ]
    [ "${lines[0]}" = "usage: ./t2k <command> [args]" ]
}

@test "help prints usage and exits 0" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k help

    # Assert
    [ "$status" -eq 0 ]
    [ "${lines[0]}" = "usage: ./t2k <command> [args]" ]
}

@test "a stopped engine names the context and suggests colima without running it" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    T2K_STUB_ENGINE=down run ./t2k build

    # Assert
    [ "$status" -eq 1 ]
    [[ "$output" == *"no Docker engine answers on context 'colima'"* ]]
    [[ "$output" == *"Cannot connect to the Docker daemon"* ]]
    [[ "$output" == *"colima start --profile tempest2k --cpu 2 --memory 2"* ]]
    [ "$(grep -cE '^(colima|build|run) ' "$T2K_STUB_LOG")" -eq 0 ]
}

@test "a refused socket quotes the daemon permission error" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    T2K_STUB_ENGINE=denied run ./t2k build

    # Assert
    [ "$status" -eq 1 ]
    [ "$output" = "t2k: Docker on context 'colima' refused access: permission denied while trying to connect to the Docker daemon socket at unix:///var/run/docker.sock" ]
}

@test "build creates a missing image before running make" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    T2K_STUB_IMAGE=absent run ./t2k build

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^build --no-cache -t t2k-toolchain:[0-9a-f]{12} -f $CHECKOUT/docker/Dockerfile $CHECKOUT\$" "$T2K_STUB_LOG"
    grep -qE "^$(run_prefix)[0-9a-f]{12} timeout 60 make\$" "$T2K_STUB_LOG"
}

@test "build with an existing image runs the named target without rebuilding" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k build abs

    # Assert
    [ "$status" -eq 0 ]
    [ "$(grep -c '^build ' "$T2K_STUB_LOG")" -eq 0 ]
    grep -qE "^$(run_prefix)[0-9a-f]{12} timeout 60 make abs\$" "$T2K_STUB_LOG"
}

@test "build returns the status of the container" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    T2K_STUB_RUN_STATUS=3 run ./t2k build

    # Assert
    [ "$status" -eq 3 ]
}

@test "verify runs make verify" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k verify

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^$(run_prefix)[0-9a-f]{12} timeout 60 make verify\$" "$T2K_STUB_LOG"
}

@test "diff runs make diff" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k diff

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^$(run_prefix)[0-9a-f]{12} timeout 60 make diff\$" "$T2K_STUB_LOG"
}

@test "ci runs make ci" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k ci

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^$(run_prefix)[0-9a-f]{12} timeout 60 make ci\$" "$T2K_STUB_LOG"
}

@test "shell without a terminal passes stdin to bash without a tty" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k shell </dev/null

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^$(run_prefix)[0-9a-f]{12} bash\$" "$T2K_STUB_LOG"
}

@test "shell on a terminal asks docker for a tty" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run script -qec './t2k shell' /dev/null

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^run --rm -i -t --user " "$T2K_STUB_LOG"
}

@test "image rebuilds without cache" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k image

    # Assert
    [ "$status" -eq 0 ]
    grep -qE "^build --no-cache -t t2k-toolchain:[0-9a-f]{12} " "$T2K_STUB_LOG"
}

@test "a directory git does not recognize refuses to run" {
    # Arrange
    missing="$BATS_TEST_TMPDIR/no-repository"
    cd "$CHECKOUT"

    # Act
    GIT_DIR=$missing run ./t2k build

    # Assert
    [ "$status" -eq 1 ]
    [ "$output" = "t2k: $CHECKOUT is not a git checkout; clone the repository with git" ]
}

@test "clean removes build outputs only and needs no engine" {
    # Arrange
    mkdir -p "$CHECKOUT/build" "$CHECKOUT/src/bin"
    : >"$CHECKOUT/build/t2k.rom"
    : >"$CHECKOUT/src/bin/yak.cof"
    : >"$CHECKOUT/src/yak.s"
    cd "$CHECKOUT"

    # Act
    T2K_STUB_ENGINE=down run ./t2k clean

    # Assert
    [ "$status" -eq 0 ]
    [ ! -e "$CHECKOUT/build" ]
    [ ! -e "$CHECKOUT/src/bin" ]
    [ -f "$CHECKOUT/src/yak.s" ]
    [ ! -s "$T2K_STUB_LOG" ]
}

@test "doctor reports context, engine and image, then the toolchain" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    run ./t2k doctor

    # Assert
    [ "$status" -eq 0 ]
    [ "${lines[0]}" = "context   colima" ]
    [ "${lines[1]}" = "engine    linux/arm64 28.5.1" ]
    [[ "${lines[2]}" =~ ^image\ \ \ \ \ t2k-toolchain:[0-9a-f]{12}\ present$ ]]
    grep -qE "^$(run_prefix)[0-9a-f]{12} make --no-print-directory doctor\$" "$T2K_STUB_LOG"
}

@test "doctor names a missing image and exits 1 without building it" {
    # Arrange
    cd "$CHECKOUT"

    # Act
    T2K_STUB_IMAGE=absent run ./t2k doctor

    # Assert
    [ "$status" -eq 1 ]
    [[ "${lines[2]}" =~ ^image\ \ \ \ \ t2k-toolchain:[0-9a-f]{12}\ absent,\ run\ ./t2k\ image$ ]]
    [ "$(grep -cE '^(build|run) ' "$T2K_STUB_LOG")" -eq 0 ]
}
