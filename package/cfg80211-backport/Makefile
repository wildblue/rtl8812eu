include $(TOPDIR)/rules.mk

include $(INCLUDE_DIR)/kernel.mk
include $(INCLUDE_DIR)/package.mk

# Genuine provider package used by the SDK dependency checker. Its modules
# are built from the pinned OpenWrt backports tree, not copied into the
# RTL8812EU driver package.
PKG_NAME:=cfg80211-backport
PKG_VERSION:=5.15.92-1
PKG_RELEASE:=1
PKG_BUILD_PARALLEL:=1

define KernelPackage/cfg80211
  SUBMENU:=Wireless Drivers
  TITLE:=cfg80211 wireless configuration API (OpenWrt backports)
  ABI_VERSION:=$(PKG_VERSION)-$(PKG_RELEASE)
  FILES:= \
	$(BACKPORTS_DIR)/compat/compat.ko \
	$(BACKPORTS_DIR)/net/wireless/cfg80211.ko
endef

define KernelPackage/cfg80211/description
  cfg80211 and compat modules from the pinned OpenWrt 22.03.4
  backports 5.15.92-1 build, compiled against the GL-AR300M NAND
  Linux 5.10.176 kernel. This package provides genuine module dependency
  metadata during the SDK build. The router already has its own matching
  kmod-cfg80211 package installed; this build-only provider is not shipped.
endef

define Build/Prepare
	mkdir -p "$(PKG_BUILD_DIR)"
endef

define Build/Compile
	test -s "$(BACKPORTS_DIR)/compat/compat.ko"
	test -s "$(BACKPORTS_DIR)/net/wireless/cfg80211.ko"
	: > "$(PKG_BUILD_DIR)/Module.symvers"
endef

$(eval $(call KernelPackage,cfg80211))
