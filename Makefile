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
