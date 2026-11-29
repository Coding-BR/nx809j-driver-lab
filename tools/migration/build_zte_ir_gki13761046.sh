#!/bin/bash
set -euo pipefail

common=/pilot/common
out=/pilot/kout-sysroot
module=/pilot/module
tc=/tc/clang-r536225
rust=/tc/rust-1.82.0
test "$(git -C "$common" rev-parse HEAD)" = f1bdb13583da85a47fcf1632a78ef52d6e6da651
test -z "$(git -C "$common" status --porcelain --untracked-files=no)"
test "$(sha256sum /ci/kernel_aarch64_dot_config | cut -d ' ' -f1)" = be5ff2bf6ef47c79a6288e0d6c2191949a867c031171aece6cc9cb3a3e0c3b0a
test "$(sha256sum /ci/kernel_aarch64_Module.symvers | cut -d ' ' -f1)" = f14c17901de899939c53745b7618dc3f73fdf0e93f5440e85d0c4fc216d83c1c
test "$(sha256sum "$tc/bin/clang" | cut -d ' ' -f1)" = 2603435cc1f030ded14648f6ad19c70fa640c9f4b53aad73a83321753571a4b5
test "$(sha256sum /official-tools/bindgen | cut -d ' ' -f1)" = 80cd7d3962a33094cba36b507e420b069a972fa6b32030520357a7327e30f349
test "$(sha256sum /official-tools/pahole | cut -d ' ' -f1)" = 03785239d7f5d4f65ef849da5b7369e40850434acad7b64127d68d25ff8e2a13
test -f "$module/exact_stock_sections/stock_rodata_str.bin"
test ! -e "$module/zte_ir.ko"

export PATH="$tc/bin:$rust/bin:/official-tools:$PATH"
export LIBCLANG_PATH="$tc/lib"
export LD_LIBRARY_PATH="$tc/lib"
export ARCH=arm64 LLVM="$tc/bin/" RUSTC="$rust/bin/rustc" BINDGEN=/official-tools/bindgen PAHOLE=/official-tools/pahole
export CROSS_COMPILE=aarch64-linux-gnu-
export USERLDFLAGS=-fuse-ld=lld
"$common/scripts/cc-can-link.sh" "$tc/bin/clang" --target=aarch64-linux-gnu -fuse-ld=lld
"$common/scripts/cc-can-link.sh" "$tc/bin/clang" --target=aarch64-linux-gnu -fuse-ld=lld -static
printf 'AArch64 dynamic and static toolchain link probes passed\n'

mkdir -p "$out"
cp /ci/kernel_aarch64_dot_config "$out/.config"
if ! make -C "$common" O="$out" -j4 olddefconfig >"$out/olddefconfig.log" 2>&1; then
  tail -40 "$out/olddefconfig.log"
  exit 40
fi

python - <<'PY'
from pathlib import Path
import re
def options(path):
    text=Path(path).read_text()
    return dict(re.findall(r"(?m)^(CONFIG_\w+)=(.*)$", text)) | dict.fromkeys(re.findall(r"(?m)^# (CONFIG_\w+) is not set$",text),"n")
ci=options("/ci/kernel_aarch64_dot_config")
new=options("/pilot/kout-sysroot/.config")
diff=[(k,ci.get(k),new.get(k)) for k in sorted(ci.keys()|new.keys()) if ci.get(k)!=new.get(k)]
print(f"CONFIG_OPTIONS={len(ci)} CHANGED={len(diff)}")
for entry in diff[:18]:
    print(entry)
if diff:
    raise SystemExit(41)
PY

python - <<'PY'
from pathlib import Path
import runpy
definitions=runpy.run_path("/pilot/common/modules.bzl")
modules=definitions["get_gki_protected_modules_list"]("arm64")
assert modules and all(m.endswith(".ko") for m in modules)
p=Path("/pilot/kout-sysroot/protected_module_names_list")
lines="".join(m.removesuffix(".ko")+"\n" for m in modules)
if p.exists():
    assert p.read_text() == lines
else:
    p.write_text(lines)
print(f"OFFICIAL_PROTECTED_MODULES={len(modules)}")
PY
sha256sum "$out/protected_module_names_list"
if ! make -C "$common" O="$out" -j4 modules_prepare >"$out/modules-prepare.log" 2>&1; then
  tail -42 "$out/modules-prepare.log"
  exit 42
fi
cp /ci/kernel_aarch64_Module.symvers "$out/Module.symvers"
printf 'PREPARED_RELEASE='
cat "$out/include/config/kernel.release"

(cd "$module"; LC_ALL=C find . -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum) >"$out/module-inputs.sha256"
if ! make -C "$common" O="$out" M="$module" -j4 modules >"$out/zte-ir-build.log" 2>&1; then
  tail -55 "$out/zte-ir-build.log"
  exit 43
fi
tail -20 "$out/zte-ir-build.log"
test -f "$module/zte_ir.ko"
sha256sum "$module/zte_ir.ko"
file "$module/zte_ir.ko"
test ! -e /export/zte_ir.ko
cp "$module/zte_ir.ko" "$out/module-inputs.sha256" "$out/zte-ir-build.log" "$out/modules-prepare.log" /export/
