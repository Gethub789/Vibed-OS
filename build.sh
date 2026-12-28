#!/usr/bin/env bash
set -euo pipefail

# Vibed OS — Single entry-point ISO builder
# Rebuilds the bootable amd64 hybrid ISO from scratch on a clean Debian 13 (trixie) environment.

VIBED_VERSION="${VIBED_VERSION:-0.1.0}"
ARCH="amd64"
DIST="trixie"
BUILD_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RELEASE_DIR="${BUILD_DIR}/releases"
ISO_NAME="${RELEASE_DIR}/vibed-os-${VIBED_VERSION}-${ARCH}.hybrid.iso"
LOG_FILE="${TMPDIR:-/tmp}/vibed-os-build-${VIBED_VERSION}-$$.log"
STAGE_DIR="${BUILD_DIR}/config/includes.chroot/opt/vibed-src"

die() {
    echo "[ERROR] $*" >&2
    exit 1
}

check_host() {
    local os_release="/etc/os-release"
    if [[ ! -r "${os_release}" ]] || ! grep -Eq '^ID=debian$' "${os_release}" || \
       ! grep -Eq '^VERSION_CODENAME=trixie$' "${os_release}"; then
        die "build.sh must be run inside Debian 13 (trixie), not the current host."
    fi
    local missing=()
    local cmd
    for cmd in lb debootstrap mksquashfs xorriso apt-ftparchive grub-mkimage isohybrid; do
        command -v "$cmd" >/dev/null 2>&1 || missing+=("$cmd")
    done
    local pkg
    for pkg in apt-utils syslinux-common syslinux-utils isolinux; do
        dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q 'install ok installed' || missing+=("$pkg")
    done
    if ((${#missing[@]})); then
        apt-get update
        apt-get install -y --no-install-recommends \
            live-build debootstrap apt-utils cpio bzip2 file rsync wget xz-utils fdisk e2fsprogs \
            squashfs-tools xorriso dosfstools mtools syslinux syslinux-common syslinux-utils \
            isolinux grub-pc-bin grub-efi-amd64-bin shim-signed grub-efi-amd64-signed ca-certificates
    fi
}

sync_auto_config() {
    mkdir -p "${BUILD_DIR}/auto"
    if [[ -f "${BUILD_DIR}/config/auto/config" ]]; then
        cp -f "${BUILD_DIR}/config/auto/config" "${BUILD_DIR}/auto/config"
    else
        cat > "${BUILD_DIR}/auto/config" <<'EOF'
#!/usr/bin/sh
set -e

lb config noauto \
    --mode debian \
    --system live \
    --distribution trixie \
    --architectures amd64 \
    --linux-flavours amd64 \
    --archive-areas "main contrib non-free non-free-firmware" \
    --security true \
    --updates true \
    --apt-recommends false \
    --binary-images iso-hybrid \
    --bootloaders "syslinux,grub-efi" \
    --uefi-secure-boot auto \
    --bootappend-live "boot=live components quiet splash loglevel=3 rd.systemd.show_status=0 hostname=vibed username=vibe locales=en_US.UTF-8 keyboard-layouts=us" \
    --iso-application "Vibed OS" \
    --iso-preparer "Vibed OS Builder" \
    --iso-publisher "Vibed OS Project" \
    --iso-volume "VIBED_OS" \
    --debian-installer false \
    --firmware-binary true \
    --firmware-chroot true \
    --checksums sha256 \
    --zsync false \
    "${@}"
EOF
    fi
    if [[ -f "${BUILD_DIR}/config/auto/build" ]]; then
        cp -f "${BUILD_DIR}/config/auto/build" "${BUILD_DIR}/auto/build"
    else
        cat > "${BUILD_DIR}/auto/build" <<'EOF'
#!/usr/bin/sh
set -e

lb build noauto "${@}" 2>&1
EOF
    fi
    if [[ -f "${BUILD_DIR}/config/auto/clean" ]]; then
        cp -f "${BUILD_DIR}/config/auto/clean" "${BUILD_DIR}/auto/clean"
    else
        cat > "${BUILD_DIR}/auto/clean" <<'EOF'
#!/usr/bin/sh
set -e

lb clean noauto "${@}"
rm -f config/binary config/bootstrap config/chroot config/common config/source
EOF
    fi
    chmod +x "${BUILD_DIR}/auto/config" "${BUILD_DIR}/auto/build" "${BUILD_DIR}/auto/clean"
    for hook in "${BUILD_DIR}/config/hooks/normal/"*.hook.chroot; do
        if [[ -f "${hook}" ]]; then
            chmod +x "${hook}"
        fi
    done
    chmod +x "${BUILD_DIR}/config/includes.chroot/usr/local/bin/"* || true
}

stage_custom_sources() {
    rm -rf "${STAGE_DIR}"
    mkdir -p "${STAGE_DIR}"
    cp -r "${BUILD_DIR}/custom/"* "${STAGE_DIR}/"
}

cleanup_stage() {
    rm -rf "${STAGE_DIR}"
}

cleanup_on_exit() {
    local status=$?
    cleanup_stage
    if [[ "${status}" -ne 0 ]]; then
        if command -v lb >/dev/null 2>&1; then
            lb clean --purge >/dev/null 2>&1 || true
        fi
        rm -f -- "${ISO_NAME}" "${RELEASE_DIR}/SHA256SUMS"
    fi
}

main() {
    if [[ "$(id -u)" -ne 0 ]]; then
        if command -v sudo >/dev/null 2>&1; then
            if [[ -n "${SUDO_ASKPASS:-}" ]]; then
                exec sudo -A "${BASH_SOURCE[0]}" "$@"
            fi
            exec sudo "${BASH_SOURCE[0]}" "$@"
        fi
        die "Root privileges are required; install sudo or run this script as root."
    fi
    check_host
    mkdir -p "${RELEASE_DIR}"
    echo "=== Building Vibed OS ${VIBED_VERSION} (${DIST}/${ARCH}) ===" | tee "${LOG_FILE}"

    trap cleanup_on_exit EXIT
    sync_auto_config
    stage_custom_sources

    echo "[1/4] Cleaning previous build artifacts..." | tee -a "${LOG_FILE}"
    lb clean --purge 2>&1 | tee -a "${LOG_FILE}"

    echo "[2/4] Configuring live-build..." | tee -a "${LOG_FILE}"
    lb config 2>&1 | tee -a "${LOG_FILE}"

    echo "[3/4] Running lb build (this may take a while)..." | tee -a "${LOG_FILE}"
    lb build 2>&1 | tee -a "${LOG_FILE}"

    local raw_iso="live-image-${ARCH}.hybrid.iso"
    if [[ ! -f "${raw_iso}" ]]; then
        die "Expected ISO '${raw_iso}' not found. Check ${LOG_FILE}."
    fi

    mv -f "${raw_iso}" "${ISO_NAME}"
    (
        cd "${RELEASE_DIR}"
        sha256sum "$(basename "${ISO_NAME}")" > SHA256SUMS
    )

    echo "[4/4] Build complete!" | tee -a "${LOG_FILE}"
    ls -lh "${ISO_NAME}" "${RELEASE_DIR}/SHA256SUMS" | tee -a "${LOG_FILE}"
    cat "${RELEASE_DIR}/SHA256SUMS" | tee -a "${LOG_FILE}"
}

main "$@"
