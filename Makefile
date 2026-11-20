CXX ?= c++
CC ?= cc
BUNDLE = build/lv2/sonix.lv2
.PHONY: all
all: $(BUNDLE)/stereo.so $(BUNDLE)/manifest.ttl $(BUNDLE)/stereo.ttl
$(BUNDLE)/stereo.so: native/processor.cpp
	mkdir -p $(BUNDLE)
	$(CXX) -std=c++17 -O2 -Wall -fPIC -shared $< -o $@ $(shell pkg-config --cflags lv2)
$(BUNDLE)/manifest.ttl $(BUNDLE)/stereo.ttl &: native/metadata.py sonix/profiles.py
	mkdir -p $(BUNDLE)
	PYTHONPATH=. python3 native/metadata.py $(BUNDLE)
