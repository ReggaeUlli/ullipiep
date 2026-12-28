# make            Firmware bauen (gcc-avr, avr-libc)
# make test       Firmware im Simulator prüfen (libsimavr-dev, libelf-dev)
# make flash PORT=/dev/ttyACM0   mit einem Arduino Uno als Programmer aufspielen
PORT ?= /dev/ttyACM0
CFLAGS = -mmcu=attiny85 -DF_CPU=8000000UL -Os -std=gnu11 -Wall -Wextra -ffunction-sections -Wl,--gc-sections

ullipiep-v2.hex: ullipiep-v2.elf
	avr-objcopy -O ihex -R .eeprom $< $@
	avr-size $<

ullipiep-v2.elf: src/main.c src/config.h
	avr-gcc $(CFLAGS) $< -o $@

test/sim: test/sim.c
	gcc -O2 -Wall $< -o $@ -lsimavr -lelf -lm

test: ullipiep-v2.hex test/sim
	./test/sim ullipiep-v2.elf

flash: ullipiep-v2.hex
	avrdude -c stk500v1 -b 19200 -P $(PORT) -p t85 -U flash:w:$<

clean:
	rm -f *.elf *.hex test/sim
.PHONY: test flash clean
