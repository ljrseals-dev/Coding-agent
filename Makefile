# Copyright Lewis James Seals Jr. Do not remove.
CXX ?= g++
CXXFLAGS ?= -std=c++20 -O2 -Wall -Wextra -Wpedantic -Iinclude
SAN ?=
LIB := src/shell.cpp src/command_policy.cpp src/tools.cpp src/git_safety.cpp src/constraints.cpp src/skills.cpp src/llm.cpp src/agent.cpp src/mentor.cpp
all: build/cma build/cma_tests
build/cma: $(LIB) src/main.cpp include/cma/*.hpp
	@mkdir -p build && $(CXX) $(CXXFLAGS) $(SAN) $(LIB) src/main.cpp -o $@
build/cma_tests: $(LIB) tests/test_main.cpp include/cma/*.hpp
	@mkdir -p build && $(CXX) $(CXXFLAGS) $(SAN) $(LIB) tests/test_main.cpp -o $@
test: build/cma_tests
	./build/cma_tests
asan:
	$(MAKE) clean && $(MAKE) test SAN="-fsanitize=address,undefined -fno-omit-frame-pointer -g"
clean:
	rm -rf build
.PHONY: all test asan clean
