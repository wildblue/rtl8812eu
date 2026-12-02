include $(TOPDIR)/rules.mk

include $(INCLUDE_DIR)/kernel.mk
include $(INCLUDE_DIR)/package.mk

PKG_NAME:=rtl8812eu
PKG_VERSION:=5.15.0.1
PKG_RELEASE:=1

PKG_SOURCE_PROTO:=git
PKG_SOURCE_URL:=https://github.com/wildblue/rtl8812eu.git
PKG_SOURCE_VERSION:=28078dffec12d709906b0ea14108545287530ab4
PKG_SOURCE_SUBDIR:=$(PKG_NAME)-$(PKG_VERSION)
PKG_SOURCE:=$(PKG_SOURCE_SUBDIR).tar.xz

define KernelPackage/rtl8812eu
  SUBMENU:=Wireless Drivers
  TITLE:=Realtek RTL8812EU/RTL8822EU USB wireless driver
  DEPENDS:=@TARGET_ath79 +kmod-cfg80211 +kmod-usb-core
  FILES:=$(PKG_BUILD_DIR)/8812eu.ko
  AUTOLOAD:=$(call AutoProbe,8812eu)
endef

define KernelPackage/rtl8812eu/description
  Out-of-tree Realtek RTL8812EU/RTL8822EU USB WLAN driver.
  Built for the GL.iNet GL-AR300M NAND kernel.
endef

define Build/Prepare
	mkdir -p "$(PKG_BUILD_DIR)"
	tar -xJf "$(DL_DIR)/$(PKG_SOURCE)" --strip-components=1 -C "$(PKG_BUILD_DIR)"
	# Linux 5.10 has no <linux/byteorder.h>; use the architecture-specific header.
	# The ath79 MIPS toolchain/kernel here is big-endian, so do not hard-code little-endian.
	sed -i 's|<linux/byteorder.h>|<asm/byteorder.h>|' "$(PKG_BUILD_DIR)/include/rtw_byteorder.h"
	grep -q '<asm/byteorder.h>' "$(PKG_BUILD_DIR)/include/rtw_byteorder.h"
	# The target kernel is 5.10.176, but OpenWrt 22.03 supplies cfg80211 5.15.92
	# through mac80211 backports. Use its staged header/autoconf for this external module.
	test -s "$(STAGING_DIR)/usr/include/mac80211/net/cfg80211.h"
	test -s "$(STAGING_DIR)/usr/include/mac80211-backport/backport/autoconf.h"
	# Use the backports 5.15 synchronous API while preserving RTNL + wiphy locking.
	python3 -c 'import pathlib; p=pathlib.Path("$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"); s=p.read_text(); old="\t#if (LINUX_VERSION_CODE >= KERNEL_VERSION(5, 12, 0))\n\tret = regulatory_set_wiphy_regd_sync(wiphy, regd);\n\t#else\n\tret = regulatory_set_wiphy_regd_sync_rtnl(wiphy, regd);\n\t#endif"; new="\twiphy_lock(wiphy);\n\tret = regulatory_set_wiphy_regd_sync(wiphy, regd);\n\twiphy_unlock(wiphy);"; assert s.count(old) == 1, f"expected one vendor cfg80211 version block, found {s.count(old)}"; p.write_text(s.replace(old,new,1))'
	grep -q 'regulatory_set_wiphy_regd_sync(wiphy, regd)' "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"
	grep -q 'wiphy_lock(wiphy)' "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"
endef

define Build/Compile
	# OpenWrt moves the merged cfg80211/mac80211 backports Module.symvers here after MODPOST.
	test -s "$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers"
	# The 5.15 backports API exports the non-RTNL sync helper; the 5.10 base-kernel
	# helper is not present in the backports symbol table.
	grep -E 'regulatory_set_wiphy_regd' "$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers"
	grep -Eq '[[:space:]]regulatory_set_wiphy_regd_sync[[:space:]]' "$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers"
	$(MAKE) -C "$(LINUX_DIR)" \
		$(KERNEL_MAKE_FLAGS) \
		M="$(PKG_BUILD_DIR)" \
		ARCH="$(LINUX_KARCH)" \
		CROSS_COMPILE="$(TARGET_CROSS)" \
		KBUILD_EXTRA_SYMBOLS="$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers" \
		CONFIG_PLATFORM_I386_PC=n \
		CONFIG_RTL8822E=y \
		CONFIG_RTL8822EU=m \
		CONFIG_USB_HCI=y \
		CONFIG_PCI_HCI=n \
		CONFIG_SDIO_HCI=n \
		CONFIG_BT_COEXIST=n \
		USER_EXTRA_CFLAGS="-I$(STAGING_DIR)/usr/include/mac80211-backport -I$(STAGING_DIR)/usr/include/mac80211 -include $(STAGING_DIR)/usr/include/mac80211-backport/backport/autoconf.h -include $(STAGING_DIR)/usr/include/mac80211/net/cfg80211.h -DCONFIG_BIG_ENDIAN -DCONFIG_IOCTL_CFG80211 -DRTW_USE_CFG80211_STA_EVENT" \
		modules
endef

$(eval $(call KernelPackage,rtl8812eu))
