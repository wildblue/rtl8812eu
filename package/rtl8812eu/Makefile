include $(TOPDIR)/rules.mk

include $(INCLUDE_DIR)/kernel.mk
include $(INCLUDE_DIR)/package.mk

PKG_NAME:=rtl8812eu
PKG_VERSION:=5.15.0.1
PKG_RELEASE:=1

# Build cfg80211/backports first so its Module.symvers is collected and passed
# to this external module through OpenWrt's KERNEL_MAKE_FLAGS.
PKG_BUILD_DEPENDS:=mac80211

PKG_SOURCE_PROTO:=git
PKG_SOURCE_URL:=https://github.com/wildblue/rtl8812eu.git
PKG_SOURCE_VERSION:=28078dffec12d709906b0ea14108545287530ab4
PKG_SOURCE_SUBDIR:=$(PKG_NAME)-$(PKG_VERSION)
PKG_SOURCE:=$(PKG_SOURCE_SUBDIR).tar.xz

define KernelPackage/rtl8812eu
  SUBMENU:=Wireless Drivers
  TITLE:=Realtek RTL8812EU/RTL8822EU USB wireless driver
  DEPENDS:=@TARGET_ath79 +kmod-usb-core +kmod-cfg80211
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

endef

define Build/Compile
	# Build against the exact vendor 5.10.176 kernel tree and the pinned cfg80211
	# backports exports collected by the OpenWrt mac80211 build dependency.
	test -s "$(LINUX_DIR)/Module.symvers"
	test -s "$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers"
	for symbol in cfg80211_external_auth_request cfg80211_rx_mgmt_khz cfg80211_mgmt_tx_status wiphy_new_nm wiphy_register wiphy_unregister; do \
		grep -qw "$symbol" "$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers" || { echo "Required cfg80211 export missing: $symbol" >&2; exit 1; }; \
	done
	$(MAKE) -C "$(LINUX_DIR)" \
		$(KERNEL_MAKE_FLAGS) \
		M="$(PKG_BUILD_DIR)" \
		ARCH="$(LINUX_KARCH)" \
		CROSS_COMPILE="$(TARGET_CROSS)" \
		CONFIG_PLATFORM_I386_PC=n \
		CONFIG_RTL8822E=y \
		CONFIG_RTL8822EU=m \
		CONFIG_USB_HCI=y \
		CONFIG_PCI_HCI=n \
		CONFIG_SDIO_HCI=n \
		CONFIG_BT_COEXIST=n \
		USER_EXTRA_CFLAGS="-DCONFIG_BIG_ENDIAN -DCONFIG_IOCTL_CFG80211 -DRTW_USE_CFG80211_STA_EVENT" \
		modules
endef

$(eval $(call KernelPackage,rtl8812eu))
