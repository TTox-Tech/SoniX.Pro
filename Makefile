CXX ?= c++
CC ?= cc
BUNDLE = build/lv2/sonix.lv2
.PHONY: all run
all: build/session.so $(BUNDLE)/stereo.so $(BUNDLE)/manifest.ttl $(BUNDLE)/stereo.ttl
build/session.so: native/session.c
	mkdir -p build
	$(CC) -O2 -Wall -fPIC -shared $< -o $@ $(shell pkg-config --cflags --libs libpipewire-0.3)
$(BUNDLE)/stereo.so: native/processor.cpp
	mkdir -p $(BUNDLE)
	$(CXX) -std=c++17 -O2 -Wall -fPIC -shared $< -o $@ $(shell pkg-config --cflags lv2)
$(BUNDLE)/manifest.ttl $(BUNDLE)/stereo.ttl &: native/metadata.py sonix/profiles.py
	mkdir -p $(BUNDLE)
	PYTHONPATH=. python3 native/metadata.py $(BUNDLE)
run: all
	python3 -m sonix studio

PREFIX ?= $(HOME)/.local
APPDIR = $(DESTDIR)$(PREFIX)/lib/sonix-pro
ICONDIR = $(DESTDIR)$(PREFIX)/share/icons/hicolor/scalable/apps
.PHONY: install uninstall
install: all
	install -d "$(APPDIR)/sonix" "$(APPDIR)/data/icons" "$(APPDIR)/build/lv2/sonix.lv2" "$(DESTDIR)$(PREFIX)/bin" "$(DESTDIR)$(PREFIX)/share/applications" "$(ICONDIR)"
	install -m 644 sonix/*.py "$(APPDIR)/sonix"
	install -m 644 data/icons/*.svg "$(APPDIR)/data/icons"
	install -m 755 build/session.so "$(APPDIR)/build"
	install -m 755 $(BUNDLE)/stereo.so "$(APPDIR)/build/lv2/sonix.lv2"
	install -m 644 $(BUNDLE)/*.ttl "$(APPDIR)/build/lv2/sonix.lv2"
	install -m 755 desktop/sonix-pro "$(DESTDIR)$(PREFIX)/bin"
	install -m 644 desktop/tech.ttox.SoniXPro.desktop "$(DESTDIR)$(PREFIX)/share/applications"
	install -m 644 desktop/tech.ttox.SoniXPro.svg "$(ICONDIR)"
	-[ -n "$(DESTDIR)" ] || gtk4-update-icon-cache -q -t -f "$(PREFIX)/share/icons/hicolor" 2>/dev/null
	-[ -n "$(DESTDIR)" ] || update-desktop-database -q "$(PREFIX)/share/applications" 2>/dev/null
uninstall:
	rm -rf "$(APPDIR)"
	rm -f "$(DESTDIR)$(PREFIX)/bin/sonix-pro" "$(DESTDIR)$(PREFIX)/share/applications/tech.ttox.SoniXPro.desktop" "$(ICONDIR)/tech.ttox.SoniXPro.svg"

.PHONY: fixtures
fixtures:
	python3 tests/fixtures.py build/fixtures >/dev/null
	cd build/fixtures && sha256sum --quiet -c ../../tests/fixtures.sha256

.PHONY: check
build/sonix-render: tests/render.cpp native/processor.cpp
	mkdir -p build
	$(CXX) -std=c++17 -O2 -Wall tests/render.cpp native/processor.cpp -o $@ $(shell pkg-config --cflags lv2)

check: all build/sonix-render
	python3 -m unittest discover -s tests -p 'test_*.py'
	$(CXX) -std=c++17 -O2 -Wall tests/processor_test.cpp native/processor.cpp -o build/processor-test $(shell pkg-config --cflags lv2)
	build/processor-test
	bash tests/console-session.sh
	bash tests/install-check.sh
	bash tests/routing-session.sh
	bash tests/studio-session.sh

VERSION = $(shell sed -n 's/^pkgver=//p' packaging/arch/PKGBUILD)
.PHONY: dist arch
dist:
	mkdir -p build
	git archive --format=tar.gz --prefix=sonix-pro-$(VERSION)/ -o build/sonix-pro-$(VERSION).tar.gz HEAD
arch: dist
	cp build/sonix-pro-$(VERSION).tar.gz packaging/arch/
	cd packaging/arch && makepkg -f
