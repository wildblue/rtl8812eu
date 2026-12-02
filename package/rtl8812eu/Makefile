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
	# OpenWrt 22.03 uses cfg80211 backports 5.15.92 while the base kernel is 5.10.176.
	# Match the vendor driver's version-gated block without depending on its indentation.
	python3 - <<'PY'
from pathlib import Path
import re

path = Path("$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c")
source = path.read_text()
pattern = re.compile(
    r"(?m)^[ \\t]*#if \\(LINUX_VERSION_CODE >= KERNEL_VERSION\\(5, 12, 0\\)\\)[ \\t]*\\n"
    r"[ \\t]*ret = regulatory_set_wiphy_regd_sync\\(wiphy, regd\\);[ \\t]*\\n"
    r"[ \\t]*#else[ \\t]*\\n"
    r"[ \\t]*ret = regulatory_set_wiphy_regd_sync_rtnl\\(wiphy, regd\\);[ \\t]*\\n"
    r"[ \\t]*#endif"
)
replacement = """#if 1 /* OpenWrt 22.03 cfg80211 backports 5.15 API */
	wiphy_lock(wiphy);
	ret = regulatory_set_wiphy_regd_sync(wiphy, regd);
	wiphy_unlock(wiphy);
#else
	ret = regulatory_set_wiphy_regd_sync_rtnl(wiphy, regd);
#endif"""
source, count = pattern.subn(replacement, source, count=1)
if count != 1:
    raise SystemExit(f"expected exactly one cfg80211 compatibility block, found {count}")
path.write_text(source)
PY
	grep -q 'regulatory_set_wiphy_regd_sync(wiphy, regd)' "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"
	grep -q 'wiphy_lock(wiphy)' "$(PKG_BUILD_DIR)/os_dep/linux/wifi_regd.c"
endef

define Build/Compile
	$(MAKE) -C "$(LINUX_DIR)" \\
		$(KERNEL_MAKE_FLAGS) \\
		M="$(PKG_BUILD_DIR)" \\
		ARCH="$(LINUX_KARCH)" \\
		CROSS_COMPILE="$(TARGET_CROSS)" \\
		CONFIG_PLATFORM_I386_PC=n \\
		CONFIG_RTL8822E=y \\
		CONFIG_RTL8822EU=m \\
		CONFIG_USB_HCI=y \\
		CONFIG_PCI_HCI=n \\
		CONFIG_SDIO_HCI=n \\
		CONFIG_BT_COEXIST=n \\
		USER_EXTRA_CFLAGS="-DCONFIG_BIG_ENDIAN -DCONFIG_IOCTL_CFG80211 -DRTW_USE_CFG80211_STA_EVENT" \\
		modules
endef

$(eval $(call KernelPackage,rtl8812eu))
