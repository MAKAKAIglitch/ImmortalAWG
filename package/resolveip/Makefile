# Copyright (C) 2011-2012 OpenWrt.org
# SPDX-License-Identifier: GPL-2.0-only

include $(TOPDIR)/rules.mk

PKG_NAME:=resolveip
PKG_VERSION:=1
PKG_RELEASE:=2
PKG_LICENSE:=GPL-2.0-only
PKG_BUILD_DIR:=$(BUILD_DIR)/$(PKG_NAME)

include $(INCLUDE_DIR)/package.mk

define Package/resolveip
  SECTION:=utils
  CATEGORY:=Base system
  TITLE:=Simple DNS resolver with configurable timeout
  MAINTAINER:=Jo-Philipp Wich <jo@mein.io>
endef

define Package/resolveip/description
 Small DNS resolver which turns host names into numeric IPv4/IPv6 addresses.
 Supports a configurable timeout.
endef

define Build/Prepare
	mkdir -p $(PKG_BUILD_DIR)
	$(CP) $(CURDIR)/src/resolveip.c $(PKG_BUILD_DIR)/
endef

define Build/Compile
	$(TARGET_CC) $(TARGET_CPPFLAGS) $(TARGET_CFLAGS) $(TARGET_LDFLAGS) -Wall \\
		-o $(PKG_BUILD_DIR)/resolveip $(PKG_BUILD_DIR)/resolveip.c
endef

define Package/resolveip/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) $(PKG_BUILD_DIR)/resolveip $(1)/usr/bin/
endef

$(eval $(call BuildPackage,resolveip))
