# Full OpenWrt run #73 log review and next ABI probe — 2026-12-08

## Run and steps

Run [48035792185](https://github.com/wildblue/rtl8812eu/actions/runs/48035792185), commit `b4f3e81a29488462d3d85814731b4b763c960fd8`, had one job. All preparation, source configuration, cache restore, host/toolchain build, diagnostics upload, cache save and notification steps completed successfully. The only terminal step was **Compile the matching OpenWrt kernel**, which intentionally failed at the ABI gate. Driver compile, package verification and package upload were skipped.

The complete job log was fetched (27,150,530 bytes; 97,010 lines). It includes non-terminal build noise: recursive package metadata dependency diagnostics, several optional download 404/503 responses, autoconf version failures in optional packages, and compiler/header warnings. The workflow continued through host tools and kernel compilation. None of those messages superseded the terminal strict ABI mismatch.

Terminal result:
`expected bcd3946ab03a646ea54610bdb622252d, got 9d1155fa43593e4e80624b5d3e9933b3`.

## CI ABI input independently rechecked

Artifact [16160716416](https://github.com/wildblue/rtl8812eu/actions/runs/48035792185/artifacts/16160716416) contains the actual `.config.set`. Recomputed from sorted active `=y/m` entries:
- 2,019 active entries;
- MD5 `9d1155fa43593e4e80624b5d3e9933b3`.

This confirms the workflow's reported hash is reproducible from the archived input. The final normalized `.config` is not the ABI source.

## Additional high-value ABI investigation

The pinned vendor SDK 4.3.6 archive has a verified checksum and is already downloaded in the independent vendor build workflow. Its release manifest is known to advertise the same kernel package ABI as the target router. The next low-cost inspection should extract and compare, if present:
- `build_dir/.../linux-5.10.176/.vermagic`;
- `build_dir/.../linux-5.10.176/.config.set`;
- `.config.target` and `.config.override`;
- the SDK's `Module.symvers` and `include/config/kernel.release`.

If its `.vermagic` equals `bcd3946ab03a646ea54610bdb622252d`, that corroborates the SDK's kernel build identity. If the SDK also preserves `.config.set`, it may provide the missing exact ABI input or a source for reconstructing the original release build. If the file is absent, do not synthesize it from the final `.config`.

Capture these files and their SHA-256 values as a separate diagnostic artifact before making another full OpenWrt build change. This can proceed independently of the active cfg80211 provider build.
