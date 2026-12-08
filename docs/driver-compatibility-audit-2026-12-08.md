# RTL8812EU Linux 5.10 / MIPS compatibility audit — 2026-12-08

## Evidence

Vendor SDK build run [#18](https://github.com/wildblue/rtl8812eu/actions/runs/48037834111), commit `a6e28e3f379c6bcc81b093d09b41a91c99899501`, compiled the driver translation units and linked `8812eu.o` with the GL-AR300M SDK's MIPS toolchain and Linux 5.10.176 headers. The first failure occurred at MODPOST on the unresolved cfg80211 symbol `regulatory_set_wiphy_regd_sync_rtnl`. No C compiler diagnostic or architecture relocation error preceded it.

This is evidence that the current source selection is substantially Linux 5.10/MIPS-compilable. It is not proof of a loadable module: MODPOST did not complete and no verified `.ko` or IPK was produced.

## Package recipe review

Current recipe: `package/rtl8812eu/Makefile`.

- Kernel package target is restricted to `@TARGET_ath79` and depends on `kmod-usb-core`.
- Source is pinned to commit `28078dffec12d709906b0ea14108545287530ab4`.
- Driver source version is `5.15.0.1`.
- Build preparation replaces `<linux/byteorder.h>` with `<asm/byteorder.h>`; the recipe explicitly notes that the ath79 target is big-endian and must not be forced little-endian.
- Build flags select USB HCI, disable PCI/SDIO, select RTL8822E/RTL8822EU, and define big-endian plus cfg80211 support.
- The recipe currently tests only that the kernel tree's top-level `Module.symvers` is nonempty. That is insufficient when the required cfg80211 symbol comes from the separately built backports package.

## Compatibility conclusions

1. MIPS big-endian source compilation and object linking succeeded in the vendor SDK run. Keep this as a proven checkpoint.
2. MODPOST failure is a provider/symbol-version integration problem, not a demonstrated C-source compatibility failure.
3. The recipe's byteorder substitution is architecture-aware and should remain until verified against the exact upstream headers; do not replace it with a hard-coded little-endian include.
4. No source-level API compatibility patch is justified by the present build. Do not rename or stub the missing cfg80211 API.
5. The module has not yet passed MODPOST, final link, ELF inspection, vermagic validation, or packaging.

## Further audit items

- Check all RTL8812EU and RTL8822EU USB ID tables against the actual adapter IDs before runtime qualification.
- Review Linux 5.10 compatibility guards around cfg80211/regulatory APIs and compare them with the exact OpenWrt backports headers used by the target.
- Confirm `CONFIG_RTL8822E=y` and `CONFIG_RTL8822EU=m` are the intended chipset/interface selection in the source Makefile and external build variables.
- Revisit `CONFIG_MP_INCLUDED=y`: it compiles manufacturing/test paths and may enlarge the module; disable only after confirming no required symbols or functionality depend on it.
- Revisit the default source `CONFIG_PLATFORM_I386_PC=y` versus the external make command's `CONFIG_PLATFORM_I386_PC=n`; command-line make variables should override ordinary Makefile assignments, but capture the effective compile defines to prove the MIPS build profile.
- After MODPOST succeeds, inspect the actual module with `readelf -h`, `modinfo -F vermagic`, and `modinfo -F depends`; then test module load and USB enumeration only on a controlled device after owner approval.

## Acceptance boundary

Do not claim compatibility complete until a real MIPS big-endian ELF32 module has passed MODPOST against the exact target provider symvers, has the required 5.10.176 vermagic and exact kernel ABI package dependency, and has been installed/tested on the intended firmware with explicit owner approval.
