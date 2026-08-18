// LM3S6965 UART0
// Base address: 0x4000_C000

const SYSCTL_BASE: usize = 0x400F_E000;
const RCGC1: *mut u32 = (SYSCTL_BASE + 0x104) as *mut u32;

const UART0_BASE: usize = 0x4000_C000;

const UARTDR:   *mut u32 = (UART0_BASE + 0x000) as *mut u32;
const UARTFR:   *mut u32 = (UART0_BASE + 0x018) as *mut u32;
const UARTIBRD: *mut u32 = (UART0_BASE + 0x024) as *mut u32;
const UARTFBRD: *mut u32 = (UART0_BASE + 0x028) as *mut u32;
const UARTLCRH: *mut u32 = (UART0_BASE + 0x02C) as *mut u32;
const UARTCTL:  *mut u32 = (UART0_BASE + 0x030) as *mut u32;

const UARTFR_TXFF: u32 = 1 << 5; // transmit FIFO full
const UARTFR_RXFE: u32 = 1 << 4; // receive FIFO empty

pub fn init() {
    unsafe {
        // Enable UART0 peripheral clock.
        let rcgc1 = core::ptr::read_volatile(RCGC1);
        core::ptr::write_volatile(RCGC1, rcgc1 | 1);

        // Allow clock to propagate.
        cortex_m::asm::nop();
        cortex_m::asm::nop();
        cortex_m::asm::nop();

        // Disable UART while configuring.
        core::ptr::write_volatile(UARTCTL, 0);

        // 20 MHz UART clock, 115200 baud:
        // BRD = 20_000_000 / (16 * 115200) = 10.8507
        // IBRD = 10
        // FBRD = round(0.8507 * 64) = 54
        core::ptr::write_volatile(UARTIBRD, 10);
        core::ptr::write_volatile(UARTFBRD, 54);

        // 8 data bits, 1 stop bit, no parity.
        // WLEN = 0b11 at bits 6:5.
        // FIFO deliberately disabled for the first demo.
        core::ptr::write_volatile(UARTLCRH, 0x60);

        // RXE bit 9
        // TXE bit 8
        // UARTEN bit 0
        core::ptr::write_volatile(UARTCTL, 0x301);
    }
}

pub fn send_byte(byte: u8) {
    unsafe {
        while core::ptr::read_volatile(UARTFR) & UARTFR_TXFF != 0 {}

        core::ptr::write_volatile(UARTDR, byte as u32);
    }
}

pub fn send(data: &[u8]) {
    for &byte in data {
        send_byte(byte);
    }
}

pub fn receive_byte() -> Option<u8> {
    unsafe {
        // RXFE = 1 means nothing available.
        if core::ptr::read_volatile(UARTFR) & UARTFR_RXFE != 0 {
            return None;
        }

        Some((core::ptr::read_volatile(UARTDR) & 0xFF) as u8)
    }
}