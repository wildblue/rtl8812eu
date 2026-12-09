include $(TOPDIR)/rules.mk

include $(INCLUDE_DIR)/kernel.mk
include $(INCLUDE_DIR)/package.mk

PKG_NAME:=rtl8812eu
PKG_VERSION:=5.15.0.1
PKG_RELEASE:=1

PKG_SOURCE_PROTO:=git
PKG_SOURCE_URL:=https://github.com/wildblue/rtl8812eu.git
PKG_SOURCE_VERSION:=ee861c39382b800947d7fd818b8b8c7dae813f2f
PKG_SOURCE_SUBDIR:=$(PKG_NAME)-$(PKG_VERSION)
PKG_SOURCE:=$(PKG_SOURCE_SUBDIR).tar.xz

define KernelPackage/rtl8812eu
  SUBMENU:=Wireless Drivers
  TITLE:=Realtek RTL8812EU/RTL8822EU USB wireless driver
  DEPENDS:=@TARGET_ath79 +kmod-usb-core
  FILES:= \
	$(PKG_BUILD_DIR)/compat/compat.ko \
	$(PKG_BUILD_DIR)/net/wireless/cfg80211.ko \
	$(PKG_BUILD_DIR)/8812eu.ko
  AUTOLOAD:=$(call AutoProbe,compat cfg80211 8812eu)
endef

define KernelPackage/rtl8812eu/description
  Out-of-tree Realtek RTL8812EU/RTL8822EU USB WLAN driver.
  Includes the matching cfg80211/compat backport modules built against
  the GL.iNet GL-AR300M NAND kernel.
endef

define Build/Prepare
	mkdir -p "$(PKG_BUILD_DIR)"
	tar -xJf "$(DL_DIR)/$(PKG_SOURCE)" --strip-components=1 -C "$(PKG_BUILD_DIR)"
	# The pinned driver source already selects the 5.15 backports API when
	# RTW_CFG80211_BACKPORT is defined. Verify that source contract; do not
	# apply a duplicate patch which would fail on the already-correct source.
	grep -Fq '|| defined(RTW_CFG80211_BACKPORT)' "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"
	# The vendor 5.10 cfg80211 header predates the backports sync API. The
	# backports Module.symvers exports it, so provide its upstream-compatible
	# prototype when building against the backported implementation.
	python3 - "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c" <<'PY'
	from pathlib import Path
	import sys
	p = Path(sys.argv[1])
	s = p.read_text()
	needle = '#include <drv_types.h>\\n'
	declaration = (needle + '\\n#if defined(RTW_CFG80211_BACKPORT) && LINUX_VERSION_CODE < KERNEL_VERSION(5, 12, 0)\\n'
	               'extern int regulatory_set_wiphy_regd_sync(struct wiphy *wiphy,\\n'
	               '                                               struct ieee80211_regdomain *rd);\\n'
	               '#endif\\n')
	if 'extern int regulatory_set_wiphy_regd_sync(' not in s:
	    if s.count(needle) != 1:
	        raise SystemExit('Could not locate unique drv_types.h include')
	    p.write_text(s.replace(needle, declaration, 1))
	PY
	grep -Fq 'extern int regulatory_set_wiphy_regd_sync(' "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"
	# Linux 5.10 has no <linux/byteorder.h>; use the architecture-specific header.
	# The ath79 MIPS toolchain/kernel here is big-endian, so do not hard-code little-endian.
	sed -i 's|<linux/byteorder.h>|<asm/byteorder.h>|' "$(PKG_BUILD_DIR)/include/rtw_byteorder.h"
	grep -q '<asm/byteorder.h>' "$(PKG_BUILD_DIR)/include/rtw_byteorder.h"
endef

define Build/Compile
	# The backports build is a separate, verified workflow stage. Its real
	# Module.symvers must be supplied to MODPOST; never suppress unresolved symbols.
	test -s "$(LINUX_DIR)/Module.symvers"
	test -s "$(BACKPORTS_SYMVERS)"
	grep -q '[[:space:]]regulatory_set_wiphy_regd_sync[[:space:]]' "$(BACKPORTS_SYMVERS)"
	test -s "$(BACKPORTS_DIR)/compat/compat.ko"
	test -s "$(BACKPORTS_DIR)/net/wireless/cfg80211.ko"
	mkdir -p "$(PKG_BUILD_DIR)/compat"
	cp "$(BACKPORTS_DIR)/compat/compat.ko" "$(PKG_BUILD_DIR)/compat/compat.ko"
	mkdir -p "$(PKG_BUILD_DIR)/net/wireless"
	cp "$(BACKPORTS_DIR)/net/wireless/cfg80211.ko" "$(PKG_BUILD_DIR)/net/wireless/cfg80211.ko"
	$(MAKE) -C "$(LINUX_DIR)" \
		$(KERNEL_MAKE_FLAGS) \
		M="$(PKG_BUILD_DIR)" \
		ARCH="$(LINUX_KARCH)" \
		CROSS_COMPILE="$(TARGET_CROSS)" \
		KBUILD_EXTRA_SYMBOLS="$(BACKPORTS_SYMVERS)" \
		CONFIG_PLATFORM_I386_PC=n \
		CONFIG_RTL8822E=y \
		CONFIG_RTL8822EU=m \
		CONFIG_USB_HCI=y \
		CONFIG_PCI_HCI=n \
		CONFIG_SDIO_HCI=n \
		CONFIG_BT_COEXIST=n \
		USER_EXTRA_CFLAGS="-DCONFIG_BIG_ENDIAN -DCONFIG_IOCTL_CFG80211 -DRTW_USE_CFG80211_STA_EVENT -DRTW_CFG80211_BACKPORT" \
		V=1 \
		modules
endef

$(eval $(call KernelPackage,rtl8812eu))
